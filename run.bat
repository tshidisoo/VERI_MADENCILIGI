@echo off
set PYTHONIOENCODING=utf-8

echo Film Oneri Sistemi baslatiliyor...
echo Adres: http://localhost:5000
echo Durdurmak icin CTRL+C tuslarina basin.
echo.

"%~dp0python312b\python.exe" "%~dp0backend\app.py"
pause
