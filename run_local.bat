@echo off
title SmartFund AI Runner
echo ===================================================
echo   🚀 Starting SmartFund AI Local Server Setup
echo ===================================================
echo.

:: Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH!
    echo Please install Python 3.10+ and try again.
    pause
    exit /b 1
)

:: Check if virtual environment exists
if not exist venv (
    echo 📦 Creating Python Virtual Environment (venv)...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ❌ Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo ✅ Virtual Environment created successfully.
) else (
    echo 🔄 Virtual Environment (venv) already exists.
)

:: Activate Virtual Environment
echo 🔑 Activating virtual environment...
call venv\Scripts\activate.bat

:: Install/Upgrade dependencies
echo 📥 Installing/updating required dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Failed to install dependencies!
    pause
    exit /b 1
)
echo ✅ All dependencies are installed and up to date.

echo.
echo ===================================================
echo   🎉 SmartFund AI is starting!
echo   👉 Open your browser at: http://127.0.0.1:8000
echo   ⌨️ Press Ctrl+C in this terminal to stop the server
echo ===================================================
echo.

:: Run FastAPI server
python -m uvicorn app.main:app --reload --port 8000

pause
