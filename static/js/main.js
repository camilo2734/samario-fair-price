/* Samario Fair Price - interacción del lado del navegador */
(function () {
  "use strict";

  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));
  const fmt = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ".");

  /* ---------- Menú móvil ---------- */
  const toggle = $(".nav-toggle");
  const nav = $("#main-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("open", !open);
    });
  }

  /* ---------- Mensajes emergentes (toasts) ---------- */
  $$(".toast").forEach((toast) => {
    const close = () => { toast.classList.add("leaving"); setTimeout(() => toast.remove(), 350); };
    $(".toast-close", toast).addEventListener("click", close);
    setTimeout(close, 6000);
  });

  /* ---------- Ventana de ayuda ---------- */
  const modal = $("#help-modal");
  let lastFocus = null;
  const tabs = modal ? $$('[role="tab"]', modal) : [];

  function selectTab(tab) {
    tabs.forEach((t) => {
      const active = t === tab;
      t.setAttribute("aria-selected", String(active));
      t.tabIndex = active ? 0 : -1;
      $("#" + t.getAttribute("aria-controls")).hidden = !active;
    });
  }
  function openHelp(tabId) {
    if (!modal) return;
    lastFocus = document.activeElement;
    modal.hidden = false;
    document.body.classList.add("modal-open");
    if (tabId) selectTab($("#" + tabId));
    $(".modal-panel", modal).focus();
    if (nav && nav.classList.contains("open")) toggle.click();
  }
  function closeHelp() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove("modal-open");
    if (lastFocus) lastFocus.focus();
    if (location.hash === "#ayuda") history.replaceState(null, "", location.pathname + location.search);
  }
  $$("[data-open-help]").forEach((b) => b.addEventListener("click", () => openHelp()));
  $$("[data-close-help]").forEach((b) => b.addEventListener("click", closeHelp));
  tabs.forEach((tab, i) => {
    tab.addEventListener("click", () => selectTab(tab));
    tab.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      const next = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      selectTab(next);
      next.focus();
    });
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeHelp();
    if (e.key === "Tab" && modal && !modal.hidden) {      // mantiene el foco dentro de la ventana
      const f = $$("a[href], button:not([disabled]), summary, [tabindex='0']", modal).filter((el) => el.offsetParent !== null);
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  if (location.hash === "#ayuda") openHelp();

  /* ---------- Filtros de precios ---------- */
  const grid = $("#price-grid");
  if (grid) {
    const form = $("#price-filters");
    const search = $("#price-search");
    const zoneSel = $("#zone-filter");
    const chips = $$(".chip", form);
    const cards = $$(".price-card", grid);
    const empty = $("#price-empty");
    const count = $("#count-num");
    let cat = (chips.find((c) => c.getAttribute("aria-pressed") === "true") || chips[0]).dataset.cat;

    const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();

    function apply() {
      const q = norm(search.value);
      const zone = zoneSel.value;
      let visible = 0;
      cards.forEach((card) => {
        const show = (!zone || card.dataset.zone === zone) && (!cat || card.dataset.cat === cat) &&
          (!q || norm(card.dataset.search).includes(q));
        card.classList.toggle("is-hidden", !show);
        if (show) visible++;
      });
      count.textContent = visible;
      empty.hidden = visible > 0;
      const params = new URLSearchParams();
      if (zone) params.set("zona", zone);
      if (cat) params.set("cat", cat);
      history.replaceState(null, "", location.pathname + (params.toString() ? "?" + params : ""));
    }

    form.addEventListener("submit", (e) => e.preventDefault());
    chips.forEach((chip) => chip.addEventListener("click", (e) => {
      e.preventDefault();
      cat = chip.dataset.cat;
      chips.forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
      apply();
    }));
    search.addEventListener("input", apply);
    zoneSel.addEventListener("change", apply);
    $("#clear-filters").addEventListener("click", () => {
      search.value = ""; zoneSel.value = ""; cat = "";
      chips.forEach((c) => c.setAttribute("aria-pressed", String(c.dataset.cat === "")));
      apply();
    });
    apply();
  }

  /* ---------- Selects dependientes zona -> servicio ---------- */
  $$("[data-service-form]").forEach((form) => {
    const dataEl = $("#items-data", form);
    const zoneSel = $("[data-zone-select]", form);
    const itemSel = $("[data-item-select]", form);
    const hint = $("[data-range-hint]", form);
    if (!dataEl || !zoneSel || !itemSel) return;
    const items = JSON.parse(dataEl.textContent);

    function fillItems(keep) {
      const zone = zoneSel.value;
      const current = keep ? itemSel.value || itemSel.dataset.selected : "";
      itemSel.innerHTML = "";
      const ph = document.createElement("option");
      ph.value = "";
      ph.textContent = zone ? itemSel.dataset.phService : itemSel.dataset.phZone;
      itemSel.appendChild(ph);
      items.filter((it) => it.zone === zone).forEach((it) => {
        const o = document.createElement("option");
        o.value = it.id; o.textContent = it.name;
        if (String(it.id) === String(current)) o.selected = true;
        itemSel.appendChild(o);
      });
      itemSel.disabled = !zone;
      showRange();
    }
    function showRange() {
      if (!hint) return;
      const it = items.find((x) => String(x.id) === itemSel.value);
      hint.hidden = !it;
      if (it) { hint.textContent = "≈ $" + fmt(it.min) + " – $" + fmt(it.max); hint.classList.add("range-ok"); }
    }
    zoneSel.addEventListener("change", () => fillItems(false));
    itemSel.addEventListener("change", showRange);
    fillItems(true);
  });

  /* ---------- Formato de dinero mientras se escribe ---------- */
  $$("[data-money]").forEach((input) => {
    const format = () => {
      const digits = input.value.replace(/\D/g, "").replace(/^0+/, "").slice(0, 9);
      input.value = digits ? fmt(digits) : "";
    };
    input.addEventListener("input", format);
    format();
  });

  /* ---------- Contador de caracteres ---------- */
  $$("[data-counter]").forEach((ta) => {
    const out = document.getElementById(ta.dataset.counter);
    const update = () => { out.textContent = ta.value.length; };
    ta.addEventListener("input", update);
    update();
  });

  /* ---------- Confirmación antes de eliminar ---------- */
  $$("form[data-confirm]").forEach((f) => f.addEventListener("submit", (e) => {
    if (!window.confirm(f.dataset.confirm)) e.preventDefault();
  }));

  /* ---------- Mapa colaborativo ---------- */
  const mapEl = $("#map");
  if (mapEl) {
    window.addEventListener("load", () => {
      if (typeof L === "undefined") { $("#map-offline").hidden = false; return; }
      const colors = { nodata: "#9aa8b4", ok: "#16a34a", warn: "#d98c06", alert: "#dc2626" };
      const map = L.map(mapEl, { scrollWheelZoom: false }).setView([11.215, -74.16], 11);
      let tileErrors = 0;
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 18, attribution: "&copy; OpenStreetMap contributors",
      }).on("tileerror", () => { if (++tileErrors === 3) $("#map-offline").hidden = false; }).addTo(map);

      const d = mapEl.dataset;
      const markers = {};
      const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

      fetch(d.api).then((r) => r.json()).then((zones) => {
        const bounds = [];
        zones.forEach((z) => {
          const radius = 12 + Math.min(z.reports, 30) * 0.6;
          const m = L.circleMarker([z.lat, z.lng], {
            radius, color: "#fff", weight: 3, fillColor: colors[z.level], fillOpacity: 0.9,
          }).addTo(map);
          const stats = z.reports
            ? `${z.reports} ${esc(d.lReports)} · ${z.bad_pct}% ${esc(d.lBad)}`
            : esc(d.lNodata);
          m.bindPopup(
            `<div class="popup"><h4>${esc(z.name)}</h4><p>${stats}<br>${z.items} ${esc(d.lServices)}</p>` +
            `<a href="${d.pricesUrl}?zona=${encodeURIComponent(z.slug)}">${esc(d.lSee)} →</a></div>`
          );
          markers[z.slug] = m;
          bounds.push([z.lat, z.lng]);
        });
        if (bounds.length) map.fitBounds(bounds, { padding: [40, 40] });
      }).catch(() => { $("#map-offline").hidden = false; });

      $$("[data-focus-zone]").forEach((btn) => btn.addEventListener("click", () => {
        const m = markers[btn.dataset.focusZone];
        if (!m) return;
        map.flyTo(m.getLatLng(), 13, { duration: 0.8 });
        m.openPopup();
        mapEl.scrollIntoView({ behavior: "smooth", block: "center" });
      }));
    });
  }
})();
