@echo off
title AgriShield AI - Streamlit Web Application
echo ======================================================================
echo  Launching AgriShield AI in Streamlit
echo ======================================================================
echo.

if exist ".venv\Scripts\streamlit.exe" (
    ".venv\Scripts\streamlit.exe" run streamlit_app.py --server.port 8501 --server.headless false
) else (
    streamlit run streamlit_app.py --server.port 8501 --server.headless false
)

pause
