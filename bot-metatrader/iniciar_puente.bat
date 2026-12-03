@echo off
REM Arranca el puente DOL. Pon tu clave (la misma del indicador) en clave.txt, en esta carpeta.
cd /d "%~dp0"
if not exist clave.txt (echo Crea clave.txt con tu clave larga ^(minimo 16 caracteres^). & pause & exit /b)
set /p DOL_BOT_KEY=<clave.txt
python puente_dol.py
pause
