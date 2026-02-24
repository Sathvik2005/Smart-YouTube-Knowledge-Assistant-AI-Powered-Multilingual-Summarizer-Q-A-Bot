@echo off
REM Quick Start Script for EYWA Bot (Windows)

echo ==================================
echo EYWA Bot - Quick Start Setup
echo ==================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.11+
    pause
    exit /b 1
)

echo Python found!
python --version
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo    copy .env.example .env
echo.
echo 2. Edit .env with your credentials
echo    notepad .env
echo.
echo 3. Activate virtual environment
echo    venv\Scripts\activate.bat
echo.
echo 4. Run the bot
echo    python main.py
echo.
pause
