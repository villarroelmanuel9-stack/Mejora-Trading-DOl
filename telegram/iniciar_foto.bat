@echo off
cd /d "%~dp0"
python -c "import matplotlib" 2>nul || python -m pip install matplotlib
python foto_dol.py
pause
