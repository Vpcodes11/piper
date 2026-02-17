"""
Piper TTS Engine - Fast local speech synthesis
"""

import subprocess
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class PiperEngine:
    """Piper TTS engine for fast speech synthesis"""

    def __init__(self, piper_exe: str, voices_dir: str, output_dir: str):
        self.piper_exe = piper_exe
        self.voices_dir = voices_dir
        self.output_dir = output_dir
        self.output_file = os.path.join(output_dir, "speech.wav")

        # Voice characteristics - maps voice names to speech parameters
        self.voice_params = {
            "en_US-lessac-medium.onnx": {"length_scale": 1.0, "noise_scale": 0.667},
            "en_US-ryan-medium.onnx": {"length_scale": 0.85, "noise_scale": 0.667},
            "en_US-joe-medium.onnx": {"length_scale": 1.2, "noise_scale": 0.667},
            "en_US-kathleen-medium.onnx": {"length_scale": 1.0, "noise_scale": 0.5},
            "en_GB-semaine-medium.onnx": {"length_scale": 1.0, "noise_scale": 0.8},
            "fr_FR-siwis-medium.onnx": {"length_scale": 1.1, "noise_scale": 0.667},
            "de_DE-thorsten-medium.onnx": {"length_scale": 0.95, "noise_scale": 0.667},
        }

    def get_available_voices(self) -> list:
        """Get list of available voice models"""
        try:
            if not os.path.exists(self.voices_dir):
                logger.error(f"Voices directory not found: {self.voices_dir}")
                return []

            voices = []
            for file in os.listdir(self.voices_dir):
                if file.endswith(".onnx"):
                    voices.append({
                        "name": file,
                        "displayName": file.replace(".onnx", "").replace("_", " ").title(),
                        "engine": "piper"
                    })

            logger.info(f"Found {len(voices)} Piper voice models")
            return sorted(voices, key=lambda x: x["name"])

        except Exception as e:
            logger.error(f"Error listing Piper voices: {str(e)}")
            return []

    def generate_speech(self, text: str, voice: str, piper_dir: str = r"C:\piper") -> dict:
        """Generate speech using Piper"""
        try:
            # Validate inputs
            if not text or not text.strip():
                raise ValueError("Text cannot be empty")

            if not voice or not voice.endswith(".onnx"):
                raise ValueError("Invalid voice model")

            # Security: verify the voice file exists and is in the voices directory
            voice_path = os.path.join(self.voices_dir, voice)
            if not os.path.exists(voice_path):
                logger.error(f"Voice model not found: {voice_path}")
                raise FileNotFoundError(f"Voice model not found: {voice}")

            if not os.path.abspath(voice_path).startswith(os.path.abspath(self.voices_dir)):
                raise ValueError("Invalid voice path")

            logger.info(f"Generating Piper speech with voice: {voice}, text length: {len(text)}")

            # Build command - use relative paths for reliability
            voice_relative = os.path.join("voices", voice)
            output_relative = os.path.join("output", "speech.wav")

            # Get voice parameters for this voice variant
            voice_params = self.voice_params.get(voice, {"length_scale": 1.0, "noise_scale": 0.667})
            length_scale = str(voice_params["length_scale"])
            noise_scale = str(voice_params["noise_scale"])

            # Create command list for subprocess (safer than shell)
            cmd = [
                self.piper_exe,
                "--model", voice_relative,
                "--output_file", output_relative,
                "--length-scale", length_scale,
                "--noise-scale", noise_scale,
                "--quiet"
            ]

            logger.info(f"Executing Piper command: {' '.join(cmd)}")

            # Execute piper with text input via stdin
            process = subprocess.run(
                cmd,
                input=text.encode("utf-8"),
                capture_output=True,
                timeout=60,
                cwd=piper_dir
            )

            if process.returncode != 0:
                error_msg = process.stderr.decode("utf-8", errors="ignore")
                logger.error(f"Piper execution failed: {error_msg}")
                raise RuntimeError(f"Piper generation failed: {error_msg}")

            if not os.path.exists(self.output_file):
                logger.error("Piper output file was not created")
                raise RuntimeError("Audio file not created")

            file_size = os.path.getsize(self.output_file)
            logger.info(f"Piper speech generated successfully: {self.output_file} ({file_size} bytes)")

            return {
                "status": "success",
                "engine": "piper",
                "message": "Speech generated successfully with Piper",
                "audio_url": "/audio",
                "file_size": file_size
            }

        except Exception as e:
            logger.error(f"Piper engine error: {str(e)}")
            raise
