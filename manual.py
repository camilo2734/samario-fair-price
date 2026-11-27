"""
Contenido del manual de usuario (español e inglés) y generación del PDF.

El mismo contenido se usa en la ventana de ayuda de la página y en el PDF,
para que nunca se contradigan.
"""
from datetime import date

from fpdf import FPDF
from fpdf.enums import XPos, YPos

MANUAL = {
    "es": {
        "title": "Manual de usuario",
        "subtitle": "Guía para turistas y administradores",
        "intro": (
            "Samario Fair Price es una aplicación web que ayuda a los turistas en Santa Marta (Colombia) "
            "a evitar cobros abusivos. Permite consultar precios de referencia de servicios turísticos, "
            "verificar si un cobro es justo con un semáforo de colores y reportar cobros abusivos para "
            "construir un mapa colaborativo de la ciudad."
        ),
        "requirements_title": "Requisitos",
        "requirements": [
            "Un navegador web actualizado (Chrome, Edge, Firefox o Safari) en computador, tableta o celular.",
            "Conexión a internet solo para cargar las calles del mapa; el resto funciona sin conexión externa.",
            "No necesitas crear una cuenta: los reportes son anónimos.",
        ],
        "use_title": "Guía de uso",
        "use": [
            {
                "title": "Consultar precios de referencia",
                "steps": [
                    "En el menú superior, haz clic en «Precios».",
                    "Filtra por zona (por ejemplo, El Rodadero) o por categoría: Transporte, Playa, Comida o Tours.",
                    "Escribe en el buscador una palabra clave, como «lancha» o «almuerzo».",
                    "Cada tarjeta muestra el rango estimado (mínimo y máximo) en pesos colombianos.",
                ],
            },
            {
                "title": "Verificar si te cobraron justo",
                "steps": [
                    "Entra a «¿Me cobraron justo?» o pulsa «Verificar este precio» en cualquier tarjeta.",
                    "Selecciona la zona y luego el servicio.",
                    "Escribe el valor que te cobraron (solo números; los puntos se agregan solos).",
                    "Pulsa «Verificar» y lee el semáforo: verde, ámbar o rojo.",
                ],
            },
            {
                "title": "Reportar un cobro abusivo",
                "steps": [
                    "Desde el resultado, pulsa «Reportar este cobro», o entra a «Reportar» en el menú.",
                    "Completa zona, servicio, valor y fecha. El comentario es opcional (máximo 300 caracteres).",
                    "Marca la casilla que confirma que la información es real y pulsa «Enviar reporte».",
                    "El reporte queda pendiente hasta que un administrador lo revise.",
                ],
            },
            {
                "title": "Ver el mapa colaborativo",
                "steps": [
                    "Entra a «Mapa». Cada zona aparece con un círculo de color.",
                    "Haz clic en un círculo para ver cuántos reportes verificados tiene y qué porcentaje son altos o abusivos.",
                    "Gris significa que todavía no hay reportes verificados en esa zona.",
                ],
            },
            {
                "title": "Cambiar el idioma y abrir la ayuda",
                "steps": [
                    "Usa el botón «EN / ES» del menú superior para cambiar entre español e inglés.",
                    "El botón «?» (abajo a la derecha) o «Ayuda» en el menú abre esta guía desde cualquier página.",
                    "En la pestaña «Manual PDF» puedes ver o descargar este manual.",
                ],
            },
        ],
        "verdict_title": "El semáforo de precios",
        "verdict_intro": "La app compara el valor cobrado con el rango de referencia del servicio:",
        "verdicts": [
            ("Azul", "Por debajo de la referencia", "Menor que el mínimo. Confirma que el servicio incluya lo acordado."),
            ("Verde", "Precio justo", "Entre el mínimo y el máximo de referencia."),
            ("Ámbar", "Precio alto", "Hasta 30 % por encima del máximo. Puedes negociar."),
            ("Rojo", "Cobro abusivo", "Más de 30 % por encima del máximo. Se recomienda reportarlo."),
        ],
        "how_title": "Cómo funciona el software",
        "how": [
            ("Arquitectura",
             "Es una aplicación web cliente-servidor. El servidor está escrito en Python con el framework "
             "Flask; las páginas se generan con plantillas HTML (Jinja2) y se presentan con CSS y JavaScript."),
            ("Base de datos",
             "La información se guarda en SQLite, en cuatro tablas: zonas, servicios con su precio de "
             "referencia, reportes de usuarios y administradores."),
            ("Cálculo del semáforo",
             "Python compara el valor ingresado con el mínimo y el máximo del servicio. Si supera el máximo "
             "en más de 30 %, el cobro se clasifica como abusivo."),
            ("Mapa colaborativo",
             "Para cada zona se calcula el porcentaje de reportes aprobados que fueron altos o abusivos. "
             "El mapa se dibuja con la librería Leaflet y calles de OpenStreetMap."),
            ("Seguridad",
             "Los formularios se validan en el servidor y tienen protección contra envíos falsificados "
             "(token CSRF). Las contraseñas se guardan cifradas (hash) y el panel de administración exige "
             "inicio de sesión."),
            ("Manual en PDF",
             "Este documento lo genera la propia aplicación con la librería fpdf2, a partir del mismo texto "
             "que se muestra en la ventana de ayuda."),
        ],
        "admin_title": "Guía del administrador",
        "admin": [
            "Entra a «Admin» en el pie de página (o a la dirección /admin) e inicia sesión con las credenciales entregadas por el responsable del sistema.",
            "En «Reportes pendientes» revisa cada reporte y pulsa «Aprobar» (aparecerá en el mapa), «Rechazar» o «Eliminar».",
            "En «Precios de referencia» actualiza el mínimo y el máximo de cada servicio y pulsa «Guardar».",
            "Al terminar, pulsa «Cerrar sesión».",
        ],
        "faq_title": "Preguntas frecuentes",
        "faq": [
            ("¿Los precios son oficiales?",
             "No. Son referencias estimadas para orientar al turista. Pueden variar por temporada, horario y calidad del servicio."),
            ("¿Necesito registrarme?",
             "No. Consultar, verificar y reportar es libre y anónimo. Solo el administrador inicia sesión."),
            ("¿Por qué mi reporte no aparece en el mapa?",
             "Porque primero debe aprobarlo un administrador. Así se evitan reportes falsos."),
            ("¿Qué hago si recibo un cobro abusivo?",
             "Negocia con calma mostrando el rango de referencia. Si es necesario, acude a un Punto de Información Turística o a la Policía de Turismo."),
            ("¿Funciona en el celular?",
             "Sí. El diseño se adapta a celulares, tabletas y computadores."),
        ],
        "notice": (
            "Aviso: Samario Fair Price es un proyecto académico. Los precios mostrados son estimaciones "
            "orientativas y no constituyen tarifas oficiales."
        ),
        "page": "Página",
        "generated": "Generado el",
        "academic": "Proyecto académico - Lenguaje de Programación",
    },
    "en": {
        "title": "User manual",
        "subtitle": "Guide for travelers and administrators",
        "intro": (
            "Samario Fair Price is a web application that helps travelers in Santa Marta (Colombia) avoid "
            "overcharges. It lets you look up reference prices for tourist services, check whether a price "
            "is fair with a traffic-light system and report overcharges to build a collaborative map of the city."
        ),
        "requirements_title": "Requirements",
        "requirements": [
            "An up-to-date web browser (Chrome, Edge, Firefox or Safari) on a computer, tablet or phone.",
            "An internet connection only to load the map streets; everything else works without external services.",
            "No account needed: reports are anonymous.",
        ],
        "use_title": "How to use",
        "use": [
            {
                "title": "Look up reference prices",
                "steps": [
                    "In the top menu, click \"Prices\".",
                    "Filter by area (e.g. El Rodadero) or by category: Transport, Beach, Food or Tours.",
                    "Type a keyword in the search box, such as \"boat\" or \"lunch\".",
                    "Each card shows the estimated range (minimum and maximum) in Colombian pesos.",
                ],
            },
            {
                "title": "Check whether you were charged fairly",
                "steps": [
                    "Open \"Fair price check\" or press \"Check this price\" on any card.",
                    "Select the area and then the service.",
                    "Enter the amount you were charged (numbers only; separators are added automatically).",
                    "Press \"Check\" and read the traffic light: green, amber or red.",
                ],
            },
            {
                "title": "Report an overcharge",
                "steps": [
                    "From the result, press \"Report this charge\", or open \"Report\" in the menu.",
                    "Fill in area, service, amount and date. The comment is optional (300 characters max).",
                    "Tick the box confirming the information is true and press \"Send report\".",
                    "The report stays pending until an administrator reviews it.",
                ],
            },
            {
                "title": "View the collaborative map",
                "steps": [
                    "Open \"Map\". Each area appears as a colored circle.",
                    "Click a circle to see how many verified reports it has and what share were high or overcharged.",
                    "Gray means there are no verified reports for that area yet.",
                ],
            },
            {
                "title": "Change language and open help",
                "steps": [
                    "Use the \"EN / ES\" button in the top menu to switch between Spanish and English.",
                    "The \"?\" button (bottom right) or \"Help\" in the menu opens this guide from any page.",
                    "In the \"PDF manual\" tab you can view or download this manual.",
                ],
            },
        ],
        "verdict_title": "The price traffic light",
        "verdict_intro": "The app compares the amount charged with the service's reference range:",
        "verdicts": [
            ("Blue", "Below the reference", "Lower than the minimum. Make sure the service includes what was agreed."),
            ("Green", "Fair price", "Between the reference minimum and maximum."),
            ("Amber", "High price", "Up to 30% above the maximum. You can negotiate."),
            ("Red", "Overcharge", "More than 30% above the maximum. Reporting it is recommended."),
        ],
        "how_title": "How the software works",
        "how": [
            ("Architecture",
             "It is a client-server web application. The server is written in Python with the Flask "
             "framework; pages are built with HTML templates (Jinja2) and styled with CSS and JavaScript."),
            ("Database",
             "Data is stored in SQLite across four tables: areas, services with their reference price, "
             "user reports and administrators."),
            ("Traffic-light logic",
             "Python compares the amount entered with the service's minimum and maximum. If it exceeds the "
             "maximum by more than 30%, the charge is classified as an overcharge."),
            ("Collaborative map",
             "For each area the app computes the share of approved reports that were high or overcharged. "
             "The map is drawn with the Leaflet library and OpenStreetMap streets."),
            ("Security",
             "Forms are validated on the server and protected against forged submissions (CSRF token). "
             "Passwords are stored hashed and the admin panel requires signing in."),
            ("PDF manual",
             "This document is generated by the application itself with the fpdf2 library, from the same "
             "text shown in the help window."),
        ],
        "admin_title": "Administrator guide",
        "admin": [
            "Open \"Admin\" in the footer (or go to /admin) and sign in with the credentials provided by the system owner.",
            "In \"Pending reports\" review each report and press \"Approve\" (it will appear on the map), \"Reject\" or \"Delete\".",
            "In \"Reference prices\" update each service's minimum and maximum and press \"Save\".",
            "When you're done, press \"Sign out\".",
        ],
        "faq_title": "Frequently asked questions",
        "faq": [
            ("Are the prices official?",
             "No. They are estimated references to guide travelers. They may vary by season, time of day and quality of service."),
            ("Do I need to sign up?",
             "No. Looking up, checking and reporting are free and anonymous. Only the administrator signs in."),
            ("Why doesn't my report appear on the map?",
             "Because an administrator must approve it first. This prevents fake reports."),
            ("What should I do if I'm overcharged?",
             "Negotiate calmly by showing the reference range. If needed, go to a Tourist Information Point or the Tourism Police."),
            ("Does it work on my phone?",
             "Yes. The design adapts to phones, tablets and computers."),
        ],
        "notice": (
            "Notice: Samario Fair Price is an academic project. The prices shown are guideline estimates "
            "and are not official rates."
        ),
        "page": "Page",
        "generated": "Generated on",
        "academic": "Academic project - Programming Languages",
    },
}


def get_manual(lang):
    return MANUAL.get(lang, MANUAL["es"])


# ---------------------------------------------------------------- PDF ------

_REPLACEMENTS = {
    "—": "-", "–": "-", "“": '"', "”": '"', "‘": "'", "’": "'",
    "…": "...", "→": "->", "⇄": "<->", "•": "-", "≥": ">=", "≤": "<=",
}


def _s(text):
    """Las fuentes base del PDF usan Latin-1: se reemplazan los caracteres que no caben."""
    for bad, good in _REPLACEMENTS.items():
        text = text.replace(bad, good)
    return text.encode("latin-1", "replace").decode("latin-1")


NAVY = (11, 79, 108)
TEAL = (31, 162, 166)
CORAL = (255, 107, 74)
SAND = (244, 227, 193)
INK = (29, 41, 53)
MUTED = (100, 112, 125)
VERDICT_COLORS = [(59, 130, 246), (22, 163, 74), (217, 140, 6), (220, 38, 38)]


class _ManualPDF(FPDF):
    def __init__(self, m):
        super().__init__(format="A4")
        self.m = m
        self.set_margins(20, 22, 20)
        self.set_auto_page_break(True, margin=20)
        self.set_title(_s("Samario Fair Price - " + m["title"]))
        self.set_author("Samario Fair Price")

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*NAVY)
        self.set_xy(20, 10)
        self.cell(0, 6, _s("Samario Fair Price  |  " + self.m["title"]))
        self.set_draw_color(*TEAL)
        self.set_line_width(0.6)
        self.line(20, 17, 190, 17)
        self.set_y(24)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, _s(f"{self.m['page']} {self.page_no()} / {{nb}}"), align="C")

    # --- bloques ---
    def h1(self, number, text):
        if self.get_y() > 240:
            self.add_page()
        self.ln(4)
        self.set_fill_color(*TEAL)
        self.rect(20, self.get_y() + 1, 2.2, 8, style="F")
        self.set_x(26)
        self.set_font("Helvetica", "B", 15)
        self.set_text_color(*NAVY)
        self.cell(0, 10, _s(f"{number}. {text}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)

    def h2(self, text):
        if self.get_y() > 250:
            self.add_page()
        self.set_font("Helvetica", "B", 11.5)
        self.set_text_color(*INK)
        self.cell(0, 7, _s(text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def para(self, text):
        self.set_font("Helvetica", "", 10.5)
        self.set_text_color(*INK)
        self.multi_cell(0, 5.6, _s(text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)

    def bullets(self, items, numbered=False):
        self.set_font("Helvetica", "", 10.5)
        for i, item in enumerate(items, 1):
            self.set_text_color(*TEAL)
            self.set_font("Helvetica", "B", 10.5)
            self.cell(8, 5.6, f"{i}." if numbered else "-")
            self.set_text_color(*INK)
            self.set_font("Helvetica", "", 10.5)
            self.multi_cell(0, 5.6, _s(item), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.ln(0.8)
        self.ln(2)


def build_pdf(lang):
    """Genera el manual en PDF y devuelve sus bytes."""
    m = get_manual(lang)
    pdf = _ManualPDF(m)
    pdf.alias_nb_pages()

    # Portada
    pdf.add_page()
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 120, style="F")
    pdf.set_fill_color(*TEAL)
    pdf.rect(0, 112, 210, 8, style="F")
    pdf.set_fill_color(*CORAL)
    pdf.ellipse(150, 28, 36, 36, style="F")
    pdf.set_fill_color(*SAND)
    pdf.rect(0, 120, 210, 4, style="F")

    pdf.set_xy(20, 40)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 30)
    pdf.cell(0, 14, "Samario Fair Price", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 18)
    pdf.cell(0, 10, _s(m["title"]), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(*SAND)
    pdf.cell(0, 8, _s(m["subtitle"]), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_xy(20, 88)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 6, "Santa Marta - Colombia", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_y(138)
    pdf.para(m["intro"])
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9.5)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(0, 5, _s(m["notice"]), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_y(262)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, _s(m["academic"]), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 5, _s(f"{m['generated']} {date.today().isoformat()}"))

    # Contenido
    pdf.add_page()
    pdf.h1(1, m["requirements_title"])
    pdf.bullets(m["requirements"])

    pdf.h1(2, m["use_title"])
    for i, section in enumerate(m["use"], 1):
        pdf.h2(f"2.{i}  {section['title']}")
        pdf.bullets(section["steps"], numbered=True)

    pdf.h1(3, m["verdict_title"])
    pdf.para(m["verdict_intro"])
    for (color_name, label, desc), rgb in zip(m["verdicts"], VERDICT_COLORS):
        y = pdf.get_y()
        pdf.set_fill_color(*rgb)
        pdf.ellipse(21, y + 1.2, 4.5, 4.5, style="F")
        pdf.set_x(29)
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(*INK)
        pdf.cell(0, 7, _s(f"{color_name}: {label}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_x(29)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(*MUTED)
        pdf.multi_cell(0, 5.4, _s(desc), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(1.5)
    pdf.ln(3)

    pdf.h1(4, m["how_title"])
    for title, text in m["how"]:
        pdf.h2(title)
        pdf.para(text)

    pdf.h1(5, m["admin_title"])
    pdf.bullets(m["admin"], numbered=True)

    pdf.h1(6, m["faq_title"])
    for q, a in m["faq"]:
        pdf.h2(q)
        pdf.para(a)

    return bytes(pdf.output())
