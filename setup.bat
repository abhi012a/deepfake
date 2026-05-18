@echo off
REM Setup script for Deepfake Detection Application
REM Runs on Windows

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  Deepfake Detection Application - Setup Script             ║
echo ║  Windows Version                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check Python version
echo 📌 Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python version: %PYTHON_VERSION%
echo.

REM Check FFmpeg
echo 📌 Checking FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo ❌ FFmpeg is not installed or not in PATH
    echo Please download FFmpeg from https://ffmpeg.org/download.html
    echo And add it to your system PATH
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('ffmpeg -version 2^>^&1 ^| findstr /R "ffmpeg"') do (
    set FFMPEG_VERSION=%%i
    goto :ffmpeg_found
)
:ffmpeg_found
echo ✅ FFmpeg installed: %FFMPEG_VERSION%
echo.

REM Create virtual environment
echo 📌 Creating Python virtual environment...
if not exist "venv" (
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✅ Virtual environment created
) else (
    echo ℹ️  Virtual environment already exists
)
echo.

REM Activate virtual environment
echo 📌 Activating virtual environment...
call venv\Scripts\activate.bat
echo ✅ Virtual environment activated
echo.

REM Install dependencies
echo 📌 Installing Python dependencies...
if exist "backend\requirements.txt" (
    pip install -r backend\requirements.txt
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
    echo ✅ Dependencies installed
) else (
    echo ❌ requirements.txt not found
    pause
    exit /b 1
)
echo.

REM Create necessary directories
echo 📌 Creating necessary directories...
if not exist "uploads" mkdir uploads
if not exist "uploads\temp" mkdir uploads\temp
echo ✅ Directories created
echo.

REM Display next steps
echo ╔════════════════════════════════════════════════════════════╗
echo ║  Setup Complete!                                           ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Next steps:
echo.
echo 1️⃣  Start the backend server:
echo    cd backend
echo    python main.py
echo.
echo 2️⃣  Open the frontend (in another terminal):
echo    cd frontend
echo    python -m http.server 8000
echo.
echo 3️⃣  Visit http://localhost:8000 in your browser
echo.
echo 📖 For more information, see README.md
echo.
pause
