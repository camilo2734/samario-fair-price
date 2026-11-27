"""
Samario Fair Price - Aplicación web (Flask) para verificar precios turísticos en Santa Marta.

Ejecutar:  python app.py   ->   http://127.0.0.1:5000
"""
import os
import secrets
import time
from datetime import date, timedelta
from functools import wraps
from io import BytesIO

from flask import (Flask, abort, flash, g, jsonify, redirect, render_template,
                   request, send_file, session, url_for)
from werkzeug.security import check_password_hash

import database
from manual import build_pdf, get_manual
from seed_data import CATEGORIES
from translations import translate

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
PHOTO_DIR = os.path.join(BASE_DIR, "static", "img", "zonas")
PHOTO_EXTS = (".jpg", ".jpeg", ".png", ".webp")

MAX_AMOUNT = 50_000_000
ABUSE_MARGIN = 0.30          # más de 30 % sobre el máximo = cobro abusivo
REPORT_LIMIT = 5             # reportes permitidos por sesión...
REPORT_WINDOW = 10 * 60      # ...cada 10 minutos
LOGIN_MAX_FAILS = 5
LOGIN_LOCK_SECONDS = 5 * 60
LANGS = ("es", "en")


def _load_secret_key():
    """Usa SECRET_KEY del entorno o crea una clave aleatoria persistente en instance/."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    path = os.path.join(INSTANCE_DIR, "secret_key.txt")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(secrets.token_hex(32))
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip()


app = Flask(__name__)
app.config.update(
    SECRET_KEY=_load_secret_key(),
    DATABASE=os.path.join(INSTANCE_DIR, "samario.db"),
    MAX_CONTENT_LENGTH=256 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
app.teardown_appcontext(database.close_db)
database.init_db(app)


# ------------------------------------------------------------- utilidades --

def current_lang():
    return getattr(g, "lang", "es")


def t(key):
    return translate(key, current_lang())


def loc(row, field):
    """Devuelve el campo en el idioma activo, p. ej. loc(zona, 'name') -> name_es / name_en."""
    return row[f"{field}_{current_lang()}"]


def cop(value):
    """Formato de pesos colombianos: 35000 -> $35.000"""
    return "$" + f"{int(value):,}".replace(",", ".")


def parse_amount(raw):
    digits = "".join(ch for ch in (raw or "") if ch.isdigit())
    if not digits or len(digits) > 9:
        return None
    value = int(digits)
    return value if 1 <= value <= MAX_AMOUNT else None


def classify(amount, pmin, pmax):
    """Lógica del semáforo de precios."""
    if amount < pmin:
        return "low"
    if amount <= pmax:
        return "fair"
    if amount <= pmax * (1 + ABUSE_MARGIN):
        return "high"
    return "abusive"


def photo_url(slug):
    for ext in PHOTO_EXTS:
        if os.path.exists(os.path.join(PHOTO_DIR, slug + ext)):
            return url_for("static", filename=f"img/zonas/{slug}{ext}")
    return None


def zone_level(n_reports, n_bad):
    if n_reports == 0:
        return "nodata"
    rate = n_bad / n_reports
    if rate < 0.25:
        return "ok"
    if rate < 0.5:
        return "warn"
    return "alert"


def get_zones():
    db = database.get_db()
    rows = db.execute(
        """
        SELECT z.*,
          (SELECT COUNT(*) FROM items i WHERE i.zone_id = z.id) AS n_items,
          (SELECT COUNT(*) FROM reports r JOIN items i ON r.item_id = i.id
             WHERE i.zone_id = z.id AND r.status = 'approved') AS n_reports,
          (SELECT COUNT(*) FROM reports r JOIN items i ON r.item_id = i.id
             WHERE i.zone_id = z.id AND r.status = 'approved'
               AND r.verdict IN ('high', 'abusive')) AS n_bad
        FROM zones z ORDER BY z.id
        """
    ).fetchall()
    zones = []
    for row in rows:
        z = dict(row)
        z["name"] = loc(z, "name")
        z["desc"] = loc(z, "desc")
        z["photo"] = photo_url(z["slug"])
        z["level"] = zone_level(z["n_reports"], z["n_bad"])
        z["bad_pct"] = round(100 * z["n_bad"] / z["n_reports"]) if z["n_reports"] else 0
        zones.append(z)
    return zones


def get_items():
    db = database.get_db()
    rows = db.execute(
        """
        SELECT i.*, z.slug AS zone_slug, z.name_es AS zone_name_es, z.name_en AS zone_name_en
        FROM items i JOIN zones z ON z.id = i.zone_id
        ORDER BY z.id, i.category, i.id
        """
    ).fetchall()
    items = []
    for row in rows:
        it = dict(row)
        it["name"] = loc(it, "name")
        it["detail"] = loc(it, "detail")
        it["zone_name"] = loc(it, "zone_name")
        items.append(it)
    return items


def get_item(item_id):
    for it in get_items():
        if it["id"] == item_id:
            return it
    return None


def items_for_js(items):
    return [
        {"id": it["id"], "zone": it["zone_slug"], "name": it["name"],
         "min": it["price_min"], "max": it["price_max"]}
        for it in items
    ]


def safe_next(target):
    """Evita redirecciones a sitios externos."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("index")


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapper


# ------------------------------------------------------ ciclo de petición --

@app.before_request
def before():
    lang = session.get("lang")
    g.lang = lang if lang in LANGS else "es"
    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        if not token or not secrets.compare_digest(token, session.get("csrf", "")):
            abort(400)


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "same-origin"
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data: https://*.tile.openstreetmap.org; "
        "style-src 'self' 'unsafe-inline'; script-src 'self'; frame-ancestors 'none'; "
        "frame-src 'self'; object-src 'self'"
    )
    return resp


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


@app.context_processor
def inject_globals():
    return {
        "t": t, "loc": loc, "lang": current_lang(), "csrf_token": csrf_token,
        "help": get_manual(current_lang()), "categories": CATEGORIES,
        "year": date.today().year, "is_admin": bool(session.get("admin")),
    }


app.jinja_env.filters["cop"] = cop


# ---------------------------------------------------------------- rutas ----

@app.route("/")
def index():
    zones = get_zones()
    stats = {
        "items": sum(z["n_items"] for z in zones),
        "zones": len(zones),
        "reports": sum(z["n_reports"] for z in zones),
    }
    return render_template("index.html", zones=zones, stats=stats, page="home")


@app.route("/idioma/<code>")
def set_language(code):
    if code in LANGS:
        session["lang"] = code
    return redirect(safe_next(request.args.get("next")))


@app.route("/precios")
def prices():
    zones = get_zones()
    zone = request.args.get("zona", "")
    cat = request.args.get("cat", "")
    return render_template(
        "precios.html", zones=zones, items=get_items(), page="prices",
        sel_zone=zone if zone in {z["slug"] for z in zones} else "",
        sel_cat=cat if cat in CATEGORIES else "",
    )


@app.route("/calculadora", methods=["GET", "POST"])
def calculator():
    items = get_items()
    zones = get_zones()
    form = {"zone": "", "item": "", "amount": ""}
    errors, result = {}, None

    if request.method == "GET" and request.args.get("item", "").isdigit():
        it = get_item(int(request.args["item"]))
        if it:
            form.update(zone=it["zone_slug"], item=str(it["id"]))

    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in ("zone", "item", "amount")}
        item = get_item(int(form["item"])) if form["item"].isdigit() else None
        if not form["zone"]:
            errors["zone"] = t("err_zone")
        if not item or item["zone_slug"] != form["zone"]:
            errors["item"] = t("err_service")
        amount = parse_amount(form["amount"])
        if amount is None:
            errors["amount"] = t("err_amount")
        if not errors:
            verdict = classify(amount, item["price_min"], item["price_max"])
            diff = 0
            if verdict in ("high", "abusive"):
                diff = round(100 * (amount - item["price_max"]) / item["price_max"])
            elif verdict == "low":
                diff = round(100 * (item["price_min"] - amount) / item["price_min"])
            # Posiciones (en %) para dibujar la barra del semáforo
            pmin, pmax = item["price_min"], item["price_max"]
            domain = max(pmax * 1.6, amount * 1.08)
            pct = lambda v: round(min(v / domain, 1) * 100, 2)  # noqa: E731
            gauge = {"a": pct(pmin), "b": pct(pmax), "c": pct(pmax * (1 + ABUSE_MARGIN)),
                     "m": pct(amount)}
            result = {"item": item, "amount": amount, "verdict": verdict, "diff": diff,
                      "gauge": gauge}
            form["amount"] = cop(amount)[1:]

    return render_template(
        "calculadora.html", zones=zones, items_js=items_for_js(items), form=form,
        errors=errors, result=result, page="check",
    )


@app.route("/reportar", methods=["GET", "POST"])
def report():
    items = get_items()
    zones = get_zones()
    today = date.today()
    form = {"zone": "", "item": "", "amount": "", "paid_on": today.isoformat(),
            "comment": "", "confirm": ""}
    errors = {}

    if request.method == "GET":
        if request.args.get("item", "").isdigit():
            it = get_item(int(request.args["item"]))
            if it:
                form.update(zone=it["zone_slug"], item=str(it["id"]))
        amount = parse_amount(request.args.get("monto", ""))
        if amount:
            form["amount"] = cop(amount)[1:]

    if request.method == "POST":
        form = {k: request.form.get(k, "").strip()
                for k in ("zone", "item", "amount", "paid_on", "comment", "confirm")}
        item = get_item(int(form["item"])) if form["item"].isdigit() else None
        if not form["zone"]:
            errors["zone"] = t("err_zone")
        if not item or item["zone_slug"] != form["zone"]:
            errors["item"] = t("err_service")
        amount = parse_amount(form["amount"])
        if amount is None:
            errors["amount"] = t("err_amount")
        try:
            paid_on = date.fromisoformat(form["paid_on"])
            if paid_on > today or paid_on < today - timedelta(days=365):
                raise ValueError
        except ValueError:
            errors["paid_on"] = t("err_date")
        if len(form["comment"]) > 300:
            errors["comment"] = t("err_comment")
        if form["confirm"] != "1":
            errors["confirm"] = t("err_confirm")

        recent = [ts for ts in session.get("reports_ts", []) if time.time() - ts < REPORT_WINDOW]
        if not errors and len(recent) >= REPORT_LIMIT:
            flash(t("err_rate"), "error")
        elif not errors:
            verdict = classify(amount, item["price_min"], item["price_max"])
            db = database.get_db()
            db.execute(
                "INSERT INTO reports (item_id, amount, paid_on, comment, verdict, status, created_at)"
                " VALUES (?, ?, ?, ?, ?, 'pending', ?)",
                (item["id"], amount, paid_on.isoformat(), form["comment"] or None,
                 verdict, database.now_iso()),
            )
            db.commit()
            session["reports_ts"] = recent + [time.time()]
            session["last_report"] = {"verdict": verdict, "item": item["id"], "amount": amount}
            return redirect(url_for("report_done"))
        else:
            flash(t("err_form"), "error")

    return render_template(
        "reportar.html", zones=zones, items_js=items_for_js(items), form=form,
        errors=errors, today=today.isoformat(),
        min_date=(today - timedelta(days=365)).isoformat(), page="report",
    )


@app.route("/reportar/gracias")
def report_done():
    last = session.get("last_report")
    if not last:
        return redirect(url_for("report"))
    item = get_item(last["item"])
    return render_template("reporte_ok.html", last=last, item=item, page="report")


@app.route("/mapa")
def map_view():
    return render_template("mapa.html", zones=get_zones(), page="map")


@app.route("/api/zonas")
def api_zones():
    return jsonify([
        {"slug": z["slug"], "name": z["name"], "lat": z["lat"], "lng": z["lng"],
         "level": z["level"], "reports": z["n_reports"], "bad_pct": z["bad_pct"],
         "items": z["n_items"]}
        for z in get_zones()
    ])


@app.route("/manual.pdf")
def manual_pdf():
    lang = request.args.get("lang", g.lang)
    lang = lang if lang in LANGS else "es"
    data = build_pdf(lang)
    name = "Manual_Samario_Fair_Price_" + ("ES" if lang == "es" else "EN") + ".pdf"
    return send_file(BytesIO(data), mimetype="application/pdf",
                     as_attachment=request.args.get("descargar") == "1", download_name=name)


# ------------------------------------------------------- administración ----

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin"):
        return redirect(url_for("admin"))
    error = None
    if request.method == "POST":
        locked_until = session.get("login_locked_until", 0)
        if time.time() < locked_until:
            error = t("err_login_locked")
        else:
            user = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            row = database.get_db().execute(
                "SELECT * FROM admins WHERE username = ?", (user,)).fetchone()
            if row and check_password_hash(row["password_hash"], password):
                lang = g.lang
                session.clear()
                session.update(admin=row["username"], lang=lang)
                flash(translate("login_ok", lang), "success")
                return redirect(url_for("admin"))
            fails = session.get("login_fails", 0) + 1
            session["login_fails"] = fails
            if fails >= LOGIN_MAX_FAILS:
                session["login_locked_until"] = time.time() + LOGIN_LOCK_SECONDS
                session["login_fails"] = 0
                error = t("err_login_locked")
            else:
                error = t("err_login")
    return render_template("admin_login.html", error=error, page="admin")


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    lang = g.lang
    session.clear()
    session["lang"] = lang
    flash(translate("logout_ok", lang), "success")
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin():
    db = database.get_db()
    base = """
        SELECT r.*, i.name_es, i.name_en, i.price_min, i.price_max,
               z.name_es AS zone_name_es, z.name_en AS zone_name_en
        FROM reports r JOIN items i ON i.id = r.item_id JOIN zones z ON z.id = i.zone_id
    """
    pending = db.execute(base + " WHERE r.status = 'pending' ORDER BY r.created_at DESC").fetchall()
    recent = db.execute(base + " WHERE r.status != 'pending' ORDER BY r.id DESC LIMIT 20").fetchall()
    kpi = db.execute(
        """SELECT COUNT(*) AS total,
                  SUM(status = 'pending') AS pending,
                  SUM(status = 'approved') AS approved,
                  SUM(status = 'approved' AND verdict = 'abusive') AS abusive
           FROM reports"""
    ).fetchone()
    return render_template(
        "admin.html", pending=pending, recent=recent, kpi=kpi, items=get_items(),
        zones=get_zones(), page="admin",
    )


@app.route("/admin/reporte/<int:report_id>", methods=["POST"])
@admin_required
def admin_report_action(report_id):
    action = request.form.get("action")
    db = database.get_db()
    if action in ("approved", "rejected"):
        db.execute("UPDATE reports SET status = ? WHERE id = ?", (action, report_id))
        flash(t("report_updated"), "success")
    elif action == "delete":
        db.execute("DELETE FROM reports WHERE id = ?", (report_id,))
        flash(t("report_deleted"), "success")
    else:
        abort(400)
    db.commit()
    return redirect(url_for("admin") + "#pendientes")


@app.route("/admin/precio/<int:item_id>", methods=["POST"])
@admin_required
def admin_price(item_id):
    pmin = parse_amount(request.form.get("price_min", ""))
    pmax = parse_amount(request.form.get("price_max", ""))
    if pmin is None or pmax is None or pmax < pmin or not get_item(item_id):
        flash(t("err_price"), "error")
    else:
        db = database.get_db()
        db.execute("UPDATE items SET price_min = ?, price_max = ?, updated_at = ? WHERE id = ?",
                   (pmin, pmax, database.now_iso(), item_id))
        db.commit()
        flash(t("price_saved"), "success")
    return redirect(url_for("admin") + f"#item-{item_id}")


# ---------------------------------------------------------------- errores --

@app.errorhandler(400)
def bad_request(_e):
    return render_template("error.html", code=400, title=t("e400_title"), msg=t("e400")), 400


@app.errorhandler(404)
def not_found(_e):
    return render_template("error.html", code=404, title=t("e404_title"), msg=t("e404")), 404


@app.errorhandler(500)
def server_error(_e):
    return render_template("error.html", code=500, title=t("e500_title"), msg=t("e500")), 500


if __name__ == "__main__":
    print("\n  Samario Fair Price en marcha:  http://127.0.0.1:5000\n")
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5000)))
