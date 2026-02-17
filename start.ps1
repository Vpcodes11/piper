# Piper TTS Startup Script for Windows (PowerShell)
# This script starts both the backend and frontend

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Piper TTS - Desktop Application" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if directories exist
if (-not (Test-Path "backend")) {
    Write-Host "Error: backend directory not found!" -ForegroundColor Red
    Write-Host "Please run this script from the project root directory." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

if (-not (Test-Path "frontend")) {
    Write-Host "Error: frontend directory not found!" -ForegroundColor Red
    Write-Host "Please run this script from the project root directory." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Python
Write-Host "[1/4] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from https://www.python.org/" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Node.js
Write-Host "[2/4] Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "Error: Node.js is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Node.js from https://nodejs.org/" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Piper
Write-Host "[3/4] Checking Piper installation..." -ForegroundColor Yellow
if (-not (Test-Path "C:\piper\piper.exe")) {
    Write-Host "Error: Piper is not installed at C:\piper\piper.exe" -ForegroundColor Red
    Write-Host "Please install Piper TTS from https://github.com/rhasspy/piper" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "✓ Piper found at C:\piper\piper.exe" -ForegroundColor Green

# Setup backend
Write-Host "[4/4] Setting up backend..." -ForegroundColor Yellow
if (-not (Test-Path "backend\venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    Push-Location backend
    python -m venv venv
    & ".\venv\Scripts\Activate.ps1"
    pip install -r requirements.txt
    Pop-Location
    Write-Host "✓ Backend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}

# Setup frontend
if (-not (Test-Path "frontend\node_modules")) {
    Write-Host "Installing Node dependencies..." -ForegroundColor Cyan
    Push-Location frontend
    npm install
    Pop-Location
    Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✓ Node modules already exist" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Starting services..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# No direct way to suppress windows with PowerShell, so we'll use Start-Process
Write-Host "Starting backend..." -ForegroundColor Cyan
$backendProcess = Start-Process PowerShell -ArgumentList "-NoExit", "-Command", "cd '$pwd\backend'; .\venv\Scripts\Activate.ps1; python main.py"

# Wait for backend to start
Start-Sleep -Seconds 2

Write-Host "Starting frontend..." -ForegroundColor Cyan
$frontendProcess = Start-Process PowerShell -ArgumentList "-NoExit", "-Command", "cd '$pwd\frontend'; npm start"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Application started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "Backend:  http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend PID: $($backendProcess.Id)" -ForegroundColor Gray
Write-Host "Frontend PID: $($frontendProcess.Id)" -ForegroundColor Gray
Write-Host ""

Read-Host "Press Enter to exit this launcher (services will keep running)"
