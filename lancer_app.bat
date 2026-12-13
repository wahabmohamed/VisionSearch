@echo off
REM Lance l'application web de la Seance 1 (s'ouvre dans le navigateur)
cd /d "%~dp0"
python -m streamlit run app.py
pause
