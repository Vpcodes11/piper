@echo off
REM Piper TTS Startup Script for Windows
REM This script starts both the backend and frontend

echo.
echo ========================================
echo   Piper TTS - Desktop Application
echo ========================================
echo.

REM Check if backend directory exists
if not exist "backend" (
    echo Error: backend directory not found!
    echo Please run this script from the project root directory.
    pause
    exit /b 1
)

REM Check if frontend directory exists
if not exist "frontend" (
    echo Error: frontend directory not found!
    echo Please run this script from the project root directory.
    pause
    exit /b 1
)

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check Node.js installation
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo [1/4] Checking Piper installation...
if not exist "C:\piper\piper.exe" (
    echo Error: Piper is not installed at C:\piper\piper.exe
    echo Please install Piper TTS from https://github.com/rhasspy/piper
    pause
    exit /b 1
)

echo [2/4] Setting up backend...
if not exist "backend\venv" (
    echo Creating Python virtual environment...
    cd backend
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    cd ..
) else (
    echo Virtual environment already exists
)

echo [3/4] Setting up frontend...
if not exist "frontend\node_modules" (
    echo Installing Node dependencies...
    cd frontend
    call npm install
    cd ..
) else (
    echo Node modules already exists
)

echo [4/4] Starting services...
echo.
echo ========================================
echo Backend will start in a new window...
echo Frontend will start in another window...
echo ========================================
echo.

REM Start backend
start "Piper Backend" cmd /k "cd backend && venv\Scripts\activate.bat && python main.py"

REM Wait a bit for backend to start
timeout /t 3 /nobreak

REM Start frontend
start "Piper Frontend" cmd /k "cd frontend && npm start"

echo.
echo Application starting...
echo Frontend: http://localhost:3000
echo Backend: http://localhost:8000
echo.
pause
