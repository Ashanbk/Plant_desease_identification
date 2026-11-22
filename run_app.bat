@echo off
title AgriShield AI - Plant Disease Identification
echo ======================================================================
echo  Starting AgriShield AI (Plant Disease Identification & Treatment)
echo ======================================================================
echo.

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" run_app.py
) else (
    python run_app.py
)

pause
