"""Acceso a la base de datos SQLite (creación, datos iniciales y conexión)."""
import os
import sqlite3
from datetime import datetime

from flask import current_app, g
from werkzeug.security import generate_password_hash

from seed_data import ITEMS, ZONES

SCHEMA = """
CREATE TABLE IF NOT EXISTS zones (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    slug     TEXT UNIQUE NOT NULL,
    kind     TEXT NOT NULL,
    name_es  TEXT NOT NULL,
    name_en  TEXT NOT NULL,
    desc_es  TEXT NOT NULL,
    desc_en  TEXT NOT NULL,
    lat      REAL NOT NULL,
    lng      REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS items (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id    INTEGER NOT NULL REFERENCES zones(id) ON DELETE CASCADE,
    category   TEXT NOT NULL,
    name_es    TEXT NOT NULL,
    name_en    TEXT NOT NULL,
    detail_es  TEXT NOT NULL,
    detail_en  TEXT NOT NULL,
    price_min  INTEGER NOT NULL CHECK (price_min > 0),
    price_max  INTEGER NOT NULL CHECK (price_max >= price_min),
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reports (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id    INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    amount     INTEGER NOT NULL CHECK (amount > 0),
    paid_on    TEXT NOT NULL,
    comment    TEXT,
    verdict    TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS admins (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
"""

DEFAULT_ADMIN_USER = "admin"
DEFAULT_ADMIN_PASSWORD = "Samario2026*"


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def get_db():
    """Devuelve la conexión de la petición actual (una por petición)."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """Crea las tablas y carga los datos iniciales si la base está vacía."""
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)

        if db.execute("SELECT COUNT(*) FROM zones").fetchone()[0] == 0:
            slug_to_id = {}
            for z in ZONES:
                cur = db.execute(
                    "INSERT INTO zones (slug, kind, name_es, name_en, desc_es, desc_en, lat, lng)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (z["slug"], z["kind"], z["name_es"], z["name_en"],
                     z["desc_es"], z["desc_en"], z["lat"], z["lng"]),
                )
                slug_to_id[z["slug"]] = cur.lastrowid
            for (slug, cat, n_es, n_en, d_es, d_en, pmin, pmax) in ITEMS:
                db.execute(
                    "INSERT INTO items (zone_id, category, name_es, name_en, detail_es, detail_en,"
                    " price_min, price_max, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (slug_to_id[slug], cat, n_es, n_en, d_es, d_en, pmin, pmax, now_iso()),
                )

        if db.execute("SELECT COUNT(*) FROM admins").fetchone()[0] == 0:
            user = os.environ.get("ADMIN_USER", DEFAULT_ADMIN_USER)
            password = os.environ.get("ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)
            db.execute(
                "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
                (user, generate_password_hash(password)),
            )
        db.commit()
        close_db()
