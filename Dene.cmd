@echo off
cd /d "%~dp0"
chcp 65001 >nul
set "PY=python"
if exist "..\.python\python.exe" set "PY=..\.python\python.exe"
"%PY%" -X utf8 haber.py --dene
pause
