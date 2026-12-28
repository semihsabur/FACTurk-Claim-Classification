@echo off
cd /d "%~dp0"
if exist "..\..\.python\python.exe" (
 "..\..\.python\python.exe" -X utf8 uygulama.py
) else (
 python -X utf8 uygulama.py
)
pause
