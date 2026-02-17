# Configuration & Customization Guide

## Backend Configuration

### File: `backend/main.py`

#### Core Paths
```python
# Location of Piper executable
PIPER_EXE = r"C:\piper\piper.exe"

# Location of voice models
VOICES_DIR = r"C:\piper\voices"

# Location to save generated audio
OUTPUT_DIR = r"C:\piper\output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "speech.wav")
```

#### CORS Settings
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000", 
        "http://localhost:5173"  # For Vite dev server
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### Server Settings
```python
# Change host and port
uvicorn.run(app, host="127.0.0.1", port=8000)

# For network access (not recommended for local-only):
# uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Advanced Options

#### Logging
```python
import logging

logging.basicConfig(level=logging.DEBUG)  # More verbose logging
logger = logging.getLogger(__name__)
```

#### Piper Command Customization
In the `generate_speech()` function:
```python
cmd = [
    PIPER_EXE,
    "--model", voice_relative,
    "--output_file", output_relative,
    "--quiet",           # Remove for verbose output
    "--length-scale", "1.0",  # Adjust speech speed (0.5-2.0)
    "--noise-scale", "0.667", # Adjust voice quality
]
```

#### Timeout Settings
```python
process = subprocess.run(
    cmd,
    input=request.text.encode("utf-8"),
    capture_output=True,
    timeout=120,  # Increase for longer texts
    cwd=piper_dir
)
```

## Frontend Configuration

### File: `frontend/.env`

```env
# Backend API URL
REACT_APP_API_URL=http://127.0.0.1:8000

# Optional: Add more custom variables
REACT_APP_APP_NAME=Piper TTS
REACT_APP_VERSION=1.0.0
```

### File: `frontend/package.json`

#### Proxy Configuration (Alternative to .env)
```json
{
  "proxy": "http://127.0.0.1:8000"
}
```

#### Custom Scripts
```json
{
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "dev": "react-scripts start --port 3001",
    "analyze": "source-map-explorer 'build/static/js/*.js'"
  }
}
```

### File: `frontend/src/App.css`

#### Color Scheme
```css
:root {
  --primary-bg: #ffffff;
  --secondary-bg: #f7f7f7;
  --text-primary: #1a1a1a;
  --accent-blue: #0066cc;
  --error-red: #dc2626;
}
```

#### Typography
```css
body {
  font-family: 'Your Font Here', system-ui, sans-serif;
  font-size: 14px;
}
```

#### Button Customization
```css
.generate-button {
  background-color: var(--accent-blue);
  padding: 14px 20px;
  border-radius: 6px;
}
```

## Customization Examples

### 1. Change Primary Color
**frontend/src/App.css:**
```css
:root {
  --accent-blue: #1f7a1f;  /* Green instead of blue */
  --accent-blue-hover: #15591f;
}
```

### 2. Add Custom Voice Filtering
**backend/main.py:**
```python
@app.get("/voices")
async def get_voices():
    voices = []
    for file in os.listdir(VOICES_DIR):
        if file.endswith(".onnx"):
            # Only include English voices
            if "en_" in file:
                voices.append({
                    "name": file,
                    "displayName": file.replace(".onnx", "").title()
                })
    return {"voices": sorted(voices, key=lambda x: x["name"])}
```

### 3. Adjust Speech Speed
**backend/main.py** - Modify subprocess call:
```python
cmd = [
    PIPER_EXE,
    "--model", voice_relative,
    "--output_file", output_relative,
    "--length-scale", "0.8",  # Speed up (0.5-2.0)
    "--quiet"
]
```

### 4. Increase Text Input Size
**frontend/src/App.css:**
```css
.text-input {
  min-height: 400px;  /* Increased from 200px */
}
```

### 5. Add Dark Mode
**frontend/src/App.css:**
```css
@media (prefers-color-scheme: dark) {
  :root {
    --primary-bg: #1a1a1a;
    --secondary-bg: #2d2d2d;
    --text-primary: #ffffff;
  }
  
  .section {
    background-color: var(--primary-bg);
    border-color: #444;
  }
}
```

### 6. Custom Output Location
**backend/main.py:**
```python
# Use different output paths based on voice or timestamp
from datetime import datetime

timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, f"speech-{timestamp}.wav")
```

### 7. Add Multiple Audio Output Formats
**backend/main.py:**
```python
# After generating WAV, convert to MP3, OGG, etc.
import subprocess as sp

output_formats = [
    (".wav", []),
    (".mp3", ["-acodec", "libmp3lame", "-aq", "4"]),
]

for ext, args in output_formats:
    output = OUTPUT_FILE.replace(".wav", ext)
    convert_cmd = ["ffmpeg", "-i", OUTPUT_FILE] + args + [output, "-y"]
    sp.run(convert_cmd)
```

## Performance Optimization

### Backend

```python
# Increase worker processes for production
gunicorn -w 4 -b 0.0.0.0:8000 main:app

# Use uvloop for faster event loop
pip install uvloop
```

### Frontend

```json
{
  "scripts": {
    "build": "GENERATE_SOURCEMAP=false react-scripts build"
  }
}
```

## Security Hardening

### Backend Rate Limiting
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/generate")
@limiter.limit("5/minute")
async def generate_speech(request: GenerateRequest):
    # ...
```

### Input Validation
```python
from pydantic import BaseModel, Field

class GenerateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    voice: str = Field(..., regex=r"^[\w\-\.]+\.onnx$")
```

### CORS Whitelist
```python
# Restrict to specific domains only
allow_origins=[
    "http://127.0.0.1:3000",
    "http://localhost:3000",
]
```

## Deployment

### Windows Service (Backend)

Use NSSM (Non-Sucking Service Manager):
```powershell
nssm install PiperTTS C:\path\to\backend\venv\Scripts\python.exe C:\path\to\main.py
nssm start PiperTTS
```

### Docker (Advanced)

**Dockerfile:**
```dockerfile
FROM python:3.10-slim-windows

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/main.py .

CMD ["python", "main.py"]
```

## Environment-Specific Config

### Development
```python
# backend/main.py
DEBUG = True
LOG_LEVEL = "DEBUG"
```

### Production
```python
DEBUG = False
LOG_LEVEL = "INFO"
TIMEOUT = 30  # Shorter timeout
```

## Debugging

### Enable Debug Mode
**backend/main.py:**
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Or use:
app = FastAPI(debug=True)
```

### Frontend DevTools
```javascript
// frontend/src/App.jsx
if (process.env.NODE_ENV === 'development') {
    console.log('API URL:', process.env.REACT_APP_API_URL);
}
```

### Network Inspector
Monitor API calls in browser DevTools:
- F12 → Network tab
- Filter by "Fetch/XHR"
- Check request/response headers

## Testing Endpoints

### Using curl
```powershell
# Health check
curl http://127.0.0.1:8000/health

# List voices
curl http://127.0.0.1:8000/voices

# Generate speech
curl -X POST http://127.0.0.1:8000/generate `
  -H "Content-Type: application/json" `
  -d '{"text":"Hello","voice":"en_US-lessac-medium.onnx"}'

# Get audio
curl http://127.0.0.1:8000/audio
```

### Using Postman
1. Import endpoints manually
2. Set method to POST for /generate
3. Add JSON body with text and voice
4. Send request

---

For questions about individual settings, consult the API documentation in [README.md](README.md).
