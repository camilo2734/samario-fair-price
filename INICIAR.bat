@echo off
title Samario Fair Price
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo Preparando el proyecto por primera vez, espera un momento...
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo No se encontro Python. Instalalo desde python.org marcando "Add python.exe to PATH".
        pause
        exit /b
    )
    "venv\Scripts\python.exe" -m pip install -r requirements.txt
)

echo.
echo  Iniciando Samario Fair Price...
echo  Si el navegador no se abre solo, entra a: http://127.0.0.1:5000
echo  NO cierres esta ventana mientras uses la pagina.
echo.
start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 3; try { Start-Process chrome 'http://127.0.0.1:5000' -ErrorAction Stop } catch { Start-Process msedge 'http://127.0.0.1:5000' }"
"venv\Scripts\python.exe" app.py
pause
