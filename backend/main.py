"""
Piper TTS Backend - FastAPI server for local speech synthesis
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import os
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# App initialization
app = FastAPI(title="Piper TTS Backend", version="1.0.0")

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

# Ensure output directory exists
Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)


class GenerateRequest(BaseModel):
    text: str
    voice: str


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "Piper TTS Backend"}


@app.get("/voices")
async def get_voices():
    """Get list of available voice models"""
    try:
        if not os.path.exists(VOICES_DIR):
            logger.error(f"Voices directory not found: {VOICES_DIR}")
            raise HTTPException(
                status_code=500,
                detail=f"Voices directory not found at {VOICES_DIR}"
            )

        voices = []
        for file in os.listdir(VOICES_DIR):
            if file.endswith(".onnx"):
                voices.append({
                    "name": file,
                    "displayName": file.replace(".onnx", "").replace("_", " ").title()
                })

        if not voices:
            logger.warning("No voice models found")
            raise HTTPException(
                status_code=500,
                detail="No voice models found in voices directory"
            )

        logger.info(f"Found {len(voices)} voice models")
        return {
            "voices": sorted(voices, key=lambda x: x["name"]),
            "count": len(voices)
        }

    except Exception as e:
        logger.error(f"Error listing voices: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate")
async def generate_speech(request: GenerateRequest):
    """Generate speech using Piper"""
    try:
        # Validate inputs
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")

        if not request.voice or not request.voice.endswith(".onnx"):
            raise HTTPException(status_code=400, detail="Invalid voice model")

        # Security: verify the voice file exists and is in the voices directory
        voice_path = os.path.join(VOICES_DIR, request.voice)
        if not os.path.exists(voice_path):
            logger.error(f"Voice model not found: {voice_path}")
            raise HTTPException(status_code=400, detail="Voice model not found")

        if not os.path.abspath(voice_path).startswith(os.path.abspath(VOICES_DIR)):
            raise HTTPException(status_code=400, detail="Invalid voice path")

        logger.info(f"Generating speech with voice: {request.voice}, text length: {len(request.text)}")

        # Build command - use absolute paths for reliability
        voice_relative = os.path.join("voices", request.voice)
        output_relative = os.path.join("output", "speech.wav")

        # Change to piper directory for relative paths to work
        piper_dir = r"C:\piper"

        # Create command list for subprocess (safer than shell)
        cmd = [
            PIPER_EXE,
            "--model", voice_relative,
            "--output_file", output_relative,
            "--quiet"
        ]

        logger.info(f"Executing command: {' '.join(cmd)}")

        # Execute piper with text input via stdin
        try:
            process = subprocess.run(
                cmd,
                input=request.text.encode("utf-8"),
                capture_output=True,
                timeout=60,
                cwd=piper_dir
            )

            if process.returncode != 0:
                error_msg = process.stderr.decode("utf-8", errors="ignore")
                logger.error(f"Piper execution failed: {error_msg}")
                raise HTTPException(
                    status_code=500,
                    detail=f"Speech generation failed: {error_msg}"
                )

            if not os.path.exists(OUTPUT_FILE):
                logger.error("Output file was not created")
                raise HTTPException(
                    status_code=500,
                    detail="Speech generation completed but output file not created"
                )

            logger.info(f"Speech generated successfully: {OUTPUT_FILE}")

            return {
                "status": "success",
                "message": "Speech generated successfully",
                "audio_url": "/audio"
            }

        except subprocess.TimeoutExpired:
            logger.error("Piper execution timed out")
            raise HTTPException(
                status_code=500,
                detail="Speech generation timed out"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during speech generation: {str(e)}")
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


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Piper TTS Backend")
    logger.info(f"Voices directory: {VOICES_DIR}")
    logger.info(f"Output directory: {OUTPUT_DIR}")
    uvicorn.run(app, host="127.0.0.1", port=8000)
