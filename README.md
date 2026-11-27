# Samario Fair Price

**Aplicación web para que los turistas en Santa Marta verifiquen si un cobro es justo y reporten cobros abusivos.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-mapa-199900?logo=leaflet&logoColor=white)
![PythonAnywhere](https://img.shields.io/badge/PythonAnywhere-publicada-1D9FD7)

🔗 **Aplicación:** [samariofairprice.pythonanywhere.com](https://samariofairprice.pythonanywhere.com)

<p align="center">
  <img src="docs/capturas/inicio.jpg" width="80%" alt="Página de inicio de Samario Fair Price">
</p>

---

## Problema

Un turista que llega a Santa Marta no conoce los precios locales de taxis, lanchas, carpas o comida, y no tiene cómo saber si le están cobrando de más. Samario Fair Price le da un **rango de precios de referencia** por zona y servicio, un **semáforo** que dice si un cobro es razonable y un **mapa colaborativo** con los reportes de otros turistas.

## Funcionalidades

| Módulo | Qué hace |
|---|---|
| **Precios de referencia** | 26 servicios en 7 zonas turísticas, con búsqueda y filtros por zona y categoría (transporte, playa, comida, tours) |
| **¿Me cobraron justo?** | El turista elige zona y servicio, escribe el valor cobrado y recibe un resultado del semáforo |
| **Reportar un cobro** | Formulario para reportar un cobro abusivo, con validaciones (fecha, valor y servicio coherentes) |
| **Mapa colaborativo** | Cada zona se colorea según la proporción de reportes verificados de cobros altos o abusivos |
| **Panel de administrador** | Revisión de reportes (aprobar, rechazar, eliminar) y actualización de los rangos de precios |
| **Bilingüe** | Interfaz completa en español e inglés |
| **Ayuda** | Ventana de ayuda y manual de usuario en PDF generado con Python |

### Lógica del semáforo

| Color | Condición |
|---|---|
| 🔵 Azul | Valor menor que el mínimo de referencia |
| 🟢 Verde | Entre el mínimo y el máximo |
| 🟠 Ámbar | Hasta 30 % por encima del máximo |
| 🔴 Rojo | Más de 30 % por encima del máximo: cobro abusivo |

<p align="center">
  <img src="docs/capturas/precios.jpg" width="48%" alt="Precios de referencia">
  <img src="docs/capturas/calculadora.jpg" width="48%" alt="Verificación de un cobro">
</p>

## Tecnologías

- **Backend:** Python 3 y Flask (rutas, plantillas Jinja2, sesiones)
- **Base de datos:** SQLite
- **PDF:** fpdf2 para generar el manual de usuario
- **Seguridad:** contraseñas con hash (Werkzeug), protección CSRF y validación de formularios
- **Interfaz:** HTML, CSS y JavaScript; mapa con Leaflet y OpenStreetMap
- **Publicación:** PythonAnywhere (WSGI)

## Ejecución local

Requisitos: Python 3.10 o superior.

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python app.py
```

Abrir **http://127.0.0.1:5000**. En Windows también se puede usar `INICIAR.bat`, que crea el entorno, instala las dependencias y abre el navegador.

### Acceso de administrador

- Dirección: `/admin` (en local, http://127.0.0.1:5000/admin)
- Usuario: `admin` · Contraseña: `Samario2026*`
- Para usar otras credenciales, define las variables de entorno `ADMIN_USER` y `ADMIN_PASSWORD` antes del primer arranque, o borra `instance/samario.db` para recrear la base.

La base de datos y la clave secreta se crean automáticamente en `instance/`, que no se sube al repositorio.

## Estructura del proyecto

```
app.py                   rutas, validaciones, lógica del semáforo y seguridad
database.py              esquema SQLite y carga inicial
seed_data.py             zonas y precios de referencia
translations.py          textos en español e inglés
manual.py                contenido y generación del manual en PDF
templates/               vistas HTML (Jinja2)
static/                  CSS, JavaScript, fuentes, Leaflet e imágenes
pythonanywhere_wsgi.py   configuración WSGI para PythonAnywhere
INICIAR.bat              lanzador para Windows
docs/capturas/           capturas de pantalla
```

## Aviso

Los precios son **estimaciones de referencia, no tarifas oficiales**. Se pueden actualizar desde el panel de administrador.

## Autoría

Proyecto personal de **Camilo Andrés Henríquez Noguera**, estudiante de Ingeniería Industrial de la Universidad del Magdalena.
