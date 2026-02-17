# Piper TTS Desktop Application

A clean, modern web-based frontend for **Piper TTS** running locally on Windows. Generate natural speech from text using various voice models without any external cloud services.

## Features

- 🎯 **Clean, Modern UI** - Intuitive interface designed for productivity
- 🎤 **Multiple Voice Models** - Auto-loads available voice models from local storage
- 📝 **Rich Text Input** - Large, readable text area with keyboard shortcuts
- 🔊 **Built-in Audio Player** - Play generated audio directly in the app
- ⚡ **Local Processing** - Everything runs locally on your machine
- 🛡️ **Secure** - No data sent to external services
- 📊 **Live Status Updates** - See real-time generation status

## Project Structure

```
piper/
├── frontend/                 # React web application
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   │   ├── VoiceSelector.jsx
│   │   │   ├── TextInput.jsx
│   │   │   ├── AudioPlayer.jsx
│   │   │   └── StatusIndicator.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.jsx
│   │   └── index.css
│   ├── package.json
│   ├── .env
│   └── .gitignore
├── backend/                  # Python FastAPI server
│   ├── main.py
│   ├── requirements.txt
│   └── .gitignore
└── README.md

System Directories (required):
├── C:\piper\
│   ├── piper.exe           # Piper executable
│   ├── voices\             # Voice models (.onnx files)
│   └── output\             # Generated audio (created automatically)
```

## System Requirements

- **Windows 10/11**
- **Python 3.8+**
- **Node.js 14+** and **npm**
- **Piper TTS** installed at `C:\piper\`
- Voice models at `C:\piper\voices\` (`.onnx` files)

## Installation

### 1. Piper Setup

Skip this if Piper is already installed. If not, follow [Piper TTS Installation](https://github.com/rhasspy/piper).

Verify installation:
```powershell
C:\piper\piper.exe --help
```

### 2. Backend Setup

Install Python dependencies:

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Frontend Setup

Install Node dependencies:

```powershell
cd frontend
npm install
```

## Running the Application

### Terminal 1: Start Backend

```powershell
cd backend
venv\Scripts\activate
python main.py
```

Expected output:
```
INFO:     Started server process
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Terminal 2: Start Frontend

```powershell
cd frontend
npm start
```

Expected output:
```
Compiled successfully!
On Your Network: http://your-ip:3000
Local: http://localhost:3000
```

Open **http://localhost:3000** in your browser.

## Usage

1. **Select Voice** - Choose from available voice models in the dropdown
2. **Enter Text** - Type or paste text in the input area
3. **Generate** - Click "Generate Speech" or press `Ctrl+Enter`
4. **Listen** - Audio plays automatically in the player below
5. **Download** - Audio is saved to `C:\piper\output\speech.wav`

## Architecture

### Frontend (React)

- **App.jsx** - Main component, state management, API communication
- **VoiceSelector.jsx** - Voice model dropdown
- **TextInput.jsx** - Text area for user input
- **AudioPlayer.jsx** - HTML5 audio player
- **StatusIndicator.jsx** - Real-time generation status
- **App.css** - Modern, responsive styling

### Backend (FastAPI)

- **GET /health** - Health check endpoint
- **GET /voices** - List available voice models
  ```json
  {
    "voices": [
      {"name": "en_GB-alan-medium.onnx", "displayName": "En Gb Alan Medium"},
      ...
    ],
    "count": 3
  }
  ```

- **POST /generate** - Generate speech
  ```json
  Request:
  {
    "text": "Hello, world!",
    "voice": "en_GB-alan-medium.onnx"
  }
  
  Response:
  {
    "status": "success",
    "message": "Speech generated successfully",
    "audio_url": "/audio"
  }
  ```

- **GET /audio** - Retrieve generated WAV file

## API Configuration

The frontend connects to the backend at `http://127.0.0.1:8000` by default.

To change this, edit `frontend/.env`:
```env
REACT_APP_API_URL=http://127.0.0.1:8000
```

## Error Handling

### Backend Errors

| Error | Cause | Solution |
|-------|-------|----------|
| "Voices directory not found" | Piper not installed properly | Install Piper to `C:\piper\` |
| "No voice models found" | No `.onnx` files in `C:\piper\voices\` | Download voices (see below) |
| "Voice model not found" | Selected voice doesn't exist | Refresh page, check model files |
| "Speech generation failed" | Piper execution error | Check text encoding, try simpler text |

### Frontend Errors

| Error | Cause | Solution |
|-------|-------|----------|
| "Failed to load voice models" | Backend not running | Start backend first (Terminal 1) |
| "Cannot read properties of undefined" | API URL incorrect | Check `.env` file |
| Audio doesn't play | Browser issue | Try different browser or check audio permissions |

## Getting Voice Models

### Option 1: Use Piper's Download Tool

```powershell
cd C:\piper
.\piper.exe --download en_GB-alan-medium
```

### Option 2: Manual Download

Download from [Piper Releases](https://github.com/rhasspy/piper/releases) and place `.onnx` files in `C:\piper\voices\`

### Recommended Models

- `en_US-lessac-medium.onnx` - Clear, natural English (US)
- `en_GB-alan-medium.onnx` - British English
- `es-es-carla-x-low.onnx` - Spanish
- `fr-fr-siwis-medium.onnx` - French

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Generate speech |
| `Tab` | Navigate between controls |

## Performance Tips

- Use "medium" voice models for balance between quality and speed
- Shorter text (< 500 characters) generates faster
- First generation may be slower as models are loaded
- Output audio is automatically overwritten (no storage needed)

## Troubleshooting

### Backend won't start
```powershell
# Check Python version
python --version  # Should be 3.8+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Run with verbose logging
$env:PYTHONUNBUFFERED=1; python main.py
```

### Frontend won't connect
```powershell
# Check backend is running
curl http://127.0.0.1:8000/health

# Clear browser cache
# Ctrl+Shift+Delete in Chrome/Firefox

# Check .env file has correct URL
type frontend\.env
```

### No voice models appear
```powershell
# List voices directory
dir C:\piper\voices\

# Download a model if missing
cd C:\piper
.\piper.exe --download en_US-lessac-medium
```

### Audio generation fails
```powershell
# Test Piper directly
echo "Hello world" | C:\piper\piper.exe --model C:\piper\voices\en_US-lessac-medium.onnx --output_file C:\piper\output\test.wav

# Check output directory exists
if (!(Test-Path C:\piper\output)) { mkdir C:\piper\output }
```

## Development

### Modify UI
Edit `frontend/src/App.css` for styling and `frontend/src/components/` for components.

### Add New Features
1. Extend API in `backend/main.py`
2. Update React components in `frontend/src/`
3. Test via `http://localhost:3000`

### Build for Production

**Frontend:**
```powershell
cd frontend
npm run build
# Output in frontend/build/
```

**Backend:**
Use `python main.py` or deploy with Gunicorn:
```powershell
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

## Security Considerations

- ✅ Input validation (no shell injection)
- ✅ Subprocess isolation (no shell=True)
- ✅ Model path verification (no directory traversal)
- ✅ CORS restricted to localhost
- ✅ No external API calls
- ✅ All data remains local

## Browser Compatibility

- ✅ Chrome/Chromium 90+
- ✅ Firefox 88+
- ✅ Edge 90+
- ✅ Safari 14+

## Limitations

- Local processing only (internet not required)
- Audio generation speed depends on text length
- Maximum recommended text: ~2000 characters
- Piper models limited to installed `.onnx` files
- Windows only (Piper Windows build)

## Ports Used

- **Backend**: `127.0.0.1:8000` (FastAPI)
- **Frontend**: `http://localhost:3000` (React dev server)

## License

This project uses Piper TTS, which is licensed under the MIT License.

## Support & Resources

- [Piper GitHub](https://github.com/rhasspy/piper)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)

## Changelog

### v1.0.0 (Initial Release)
- React frontend with modern UI
- FastAPI backend with voice synthesis
- Voice model discovery
- Local audio file serving
- Real-time status indicators
- Error handling and validation

---

**Built with ❤️ for local, offline speech synthesis.**
