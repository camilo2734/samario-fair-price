"""
Archivo WSGI usado para publicar la app en PythonAnywhere.
Copia de /var/www/samariofairprice_pythonanywhere_com_wsgi.py
"""
import sys

path = '/home/samariofairprice/samario-fair-price'
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application  # noqa: E402,F401
