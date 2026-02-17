"""
Unified TTS Backend - FastAPI server supporting Piper and XTTS v2
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from pathlib import Path
import logging
import tempfile

# Import engine modules
from engines.piper_engine import PiperEngine
from engines.xtts_engine import XTTSEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# App initialization
app = FastAPI(
    title="Unified TTS Backend",
    version="2.0.0",
    description="Speech synthesis with Piper (Fast) and XTTS v2 (Human-like)"
)

# CORS configuration - allow local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
PIPER_EXE = r"C:\piper\piper.exe"
VOICES_DIR = r"C:\piper\voices"
OUTPUT_DIR = r"C:\piper\output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "speech.wav")
REFERENCE_AUDIO_DIR = os.path.join(OUTPUT_DIR, "reference_audio")

# Ensure output directories exist
Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
Path(REFERENCE_AUDIO_DIR).mkdir(parents=True, exist_ok=True)

# Initialize engines
piper_engine = PiperEngine(PIPER_EXE, VOICES_DIR, OUTPUT_DIR)

try:
    xtts_engine = XTTSEngine(OUTPUT_DIR, device="cpu")
    xtts_available = True
except Exception as e:
    xtts_engine = None
    xtts_available = False
    logger.warning(f"XTTS not available: {str(e)}")


# Request/Response Models
class GenerateRequest(BaseModel):
    text: str
    engine: str = "piper"  # "piper" or "xtts"
    voice: str = ""
    language: str = "en"  # For XTTS


class EngineInfo(BaseModel):
    name: str
    available: bool
    description: str


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "Unified TTS Backend",
        "engines": {
            "piper": True,
            "xtts": xtts_available
        }
    }


@app.get("/engines")
async def get_engines():
    """Get available speech engines"""
    engines = [
        {
            "name": "piper",
            "available": True,
            "description": "Fast, lightweight speech synthesis",
            "characteristics": "⚡ Fast | 🎤 Local | 📦 Small models",
            "generation_time": "~1-3 seconds"
        },
        {
            "name": "xtts",
            "available": xtts_available,
            "description": "High-quality, human-like multilingual speech",
            "characteristics": "🎭 Human-like | 🌍 Multilingual | 💎 High quality",
            "generation_time": "~5-10 seconds" if xtts_available else "Not available"
        }
    ]
    return {"engines": engines, "default": "piper"}


@app.get("/voices")
async def get_voices(engine: str = "piper"):
    """Get list of available voice models for specified engine"""
    try:
        if engine == "piper":
            voices = piper_engine.get_available_voices()
            if not voices:
                raise HTTPException(
                    status_code=500,
                    detail="No Piper voice models found"
                )
        elif engine == "xtts":
            if not xtts_available:
                raise HTTPException(
                    status_code=400,
                    detail="XTTS engine not available. Install with: pip install TTS"
                )
            voices = xtts_engine.get_available_voices()
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown engine: {engine}"
            )

        logger.info(f"Found {len(voices)} voices for engine: {engine}")
        return {
            "engine": engine,
            "voices": voices,
            "count": len(voices)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing {engine} voices: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate")
async def generate_speech(request: GenerateRequest):
    """Generate speech using specified engine"""
    try:
        # Validate inputs
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")

        if not request.engine in ["piper", "xtts"]:
            raise HTTPException(status_code=400, detail="Invalid engine")

        if request.engine == "piper":
            if not request.voice:
                raise HTTPException(status_code=400, detail="Voice required for Piper")
            
            logger.info(f"Generating speech with Piper - voice: {request.voice}")
            result = piper_engine.generate_speech(
                text=request.text.strip(),
                voice=request.voice,
                piper_dir=r"C:\piper"
            )

        elif request.engine == "xtts":
            if not xtts_available:
                raise HTTPException(
                    status_code=400,
                    detail="XTTS not available. Install with: pip install TTS"
                )

            logger.info(f"Generating speech with XTTS - voice: {request.voice}")
            result = xtts_engine.generate_speech(
                text=request.text.strip(),
                voice=request.voice or "en-female",
                language=request.language
            )

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating speech: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload-reference")
async def upload_reference_audio(file: UploadFile = File(...)):
    """Upload reference audio for XTTS voice cloning"""
    try:
        if not xtts_available:
            raise HTTPException(
                status_code=400,
                detail="XTTS not available"
            )

        # Validate file
        if not file.filename.endswith(".wav"):
            raise HTTPException(
                status_code=400,
                detail="Only WAV files supported"
            )

        # Save uploaded file
        file_path = os.path.join(REFERENCE_AUDIO_DIR, "custom_speaker.wav")
        content = await file.read()

        with open(file_path, "wb") as f:
            f.write(content)

        logger.info(f"Reference audio uploaded: {file_path}")
        return {
            "status": "success",
            "message": "Reference audio uploaded successfully",
            "file_path": "custom_speaker.wav"
        }

    except Exception as e:
        logger.error(f"Error uploading reference audio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/audio")
async def get_audio():
    """Return the generated audio file"""
    try:
        if not os.path.exists(OUTPUT_FILE):
            raise HTTPException(
                status_code=404,
                detail="Audio file not found. Generate speech first."
            )

        return FileResponse(
            OUTPUT_FILE,
            media_type="audio/wav",
            filename="speech.wav"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving audio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    """API documentation"""
    return {
        "message": "Unified TTS Backend",
        "version": "2.0.0",
        "endpoints": {
            "GET /health": "Health check",
            "GET /engines": "List available engines",
            "GET /voices?engine=piper": "List voices for engine",
            "POST /generate": "Generate speech",
            "POST /upload-reference": "Upload reference audio for voice cloning",
            "GET /audio": "Download generated audio",
            "GET /docs": "Interactive API documentation (Swagger UI)"
        }
    }


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Unified TTS Backend")
    logger.info(f"Piper enabled: True")
    logger.info(f"XTTS enabled: {xtts_available}")
    logger.info(f"Output directory: {OUTPUT_DIR}")
    uvicorn.run(app, host="127.0.0.1", port=8000)
