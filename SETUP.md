# Quick Setup Guide

## One-Line Setup (Recommended)

### Using Batch Script (CMD)
```powershell
start.bat
```

### Using PowerShell Script
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\start.ps1
```

## Manual Setup (Step-by-step)

### Prerequisites Check
- [ ] Windows 10/11 installed
- [ ] Python 3.8+ installed (`python --version`)
- [ ] Node.js 14+ installed (`node --version`)
- [ ] Piper TTS installed at `C:\piper\`
- [ ] Voice models in `C:\piper\voices\`

### 1. Backend Setup

```powershell
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start backend
python main.py
```

Backend will run at: `http://127.0.0.1:8000`

### 2. Frontend Setup (New Terminal)

```powershell
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will run at: `http://localhost:3000`

## Verify Installation

### Check Backend
```powershell
# In PowerShell, run:
curl http://127.0.0.1:8000/health

# Expected output:
{"status":"ok","service":"Piper TTS Backend"}
```

### Check Frontend
Open browser to: `http://localhost:3000`

## Verify Piper

```powershell
# Test Piper directly
C:\piper\piper.exe --help

# List available voices
dir C:\piper\voices\

# Test speech generation
echo "Hello world" | C:\piper\piper.exe --model C:\piper\voices\en_US-lessac-medium.onnx --output_file C:\piper\output\test.wav
```

## Environment Variables (Optional)

### Frontend (.env)
```env
REACT_APP_API_URL=http://127.0.0.1:8000
```

### Backend (main.py)
Edit these constants at the top of `backend/main.py`:
```python
PIPER_EXE = r"C:\piper\piper.exe"
VOICES_DIR = r"C:\piper\voices"
OUTPUT_DIR = r"C:\piper\output"
```

## First Run Checklist

- [ ] Backend running and accessible
- [ ] Voice models loaded in dropdown
- [ ] Can enter text in input area
- [ ] Generate button works
- [ ] Audio player appears after generation
- [ ] Audio file saved to `C:\piper\output\speech.wav`

## Troubleshooting Quick Links

| Issue | Solution |
|-------|----------|
| "ModuleNotFoundError: No module named 'fastapi'" | Run `pip install -r requirements.txt` in backend |
| "Cannot find module 'react'" | Run `npm install` in frontend |
| "CORS error in browser" | Make sure backend is running and .env is correct |
| "No voices found" | Check `C:\piper\voices\` has .onnx files |
| "Command not found: npm" | Node.js not installed or not in PATH |
| Port 3000 or 8000 already in use | Close other applications or change ports |

## Development Mode

### Auto-reload Backend
Install watchdog:
```powershell
pip install watchdog
python -m watchdog.auto_reload main.py
```

### Access from Network
Change backend URL in `.env`:
```env
REACT_APP_API_URL=http://192.168.1.XXX:8000
```

Change backend binding in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Next Steps

1. ✅ Start the application
2. 📝 Generate some speech
3. 🎤 Try different voices
4. 🐛 Report any issues
5. 🚀 Modify and extend as needed

For more details, see [README.md](README.md)
