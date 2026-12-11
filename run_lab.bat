@echo off
title Rankine Lab Launcher
color 0A

echo ==================================================
echo      RANKINE LAB - SETUP WIZARD
echo ==================================================

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not added to PATH.
    pause
    exit /b
)

if not exist "venv" (
    echo [INFO] Creating Virtual Environment...
    python -m venv venv
) else (
    echo [INFO] Virtual Environment found.
)

echo [INFO] Activating Environment...
call venv\Scripts\activate.bat

echo [INFO] Installing Dependencies (CoolProp, Streamlit, Plotly)...
pip install -r requirements.txt

echo.
echo [SUCCESS] Launching Visual Flex...
echo ==================================================
streamlit run app.py

pause