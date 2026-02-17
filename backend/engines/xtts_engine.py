"""
Coqui XTTS v2 Engine - High-quality, human-like speech synthesis
"""

import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# XTTS will be imported dynamically to handle optional dependency
try:
    from TTS.api import TTS
    XTTS_AVAILABLE = True
except (ImportError, RuntimeError):
    XTTS_AVAILABLE = False
    logger.warning("XTTS not available (requires Python 3.9-3.11. Current: 3.13+). Install compatible Python version first.")


class XTTSEngine:
    """Coqui XTTS v2 engine for high-quality speech synthesis"""

    def __init__(self, output_dir: str, device: str = "cpu"):
        """
        Initialize XTTS engine
        
        Args:
            output_dir: Directory for output audio files
            device: "cuda" or "cpu"
        """
        if not XTTS_AVAILABLE:
            raise RuntimeError("XTTS not installed. Run: pip install TTS")

        self.output_dir = output_dir
        self.output_file = os.path.join(output_dir, "speech.wav")
        self.device = device
        self.model = None

        # XTTS language support
        self.supported_languages = {
            "en": "English",
            "es": "Spanish",
            "fr": "French",
            "de": "German",
            "it": "Italian",
            "pt": "Portuguese",
            "pl": "Polish",
            "tr": "Turkish",
            "ru": "Russian",
            "nl": "Dutch",
            "cs": "Czech",
            "ar": "Arabic",
            "zh-cn": "Chinese (Simplified)",
            "ja": "Japanese",
            "hu": "Hungarian",
            "ko": "Korean",
        }

    def _load_model(self):
        """Load XTTS model (lazy loading to save memory)"""
        if self.model is None:
            logger.info(f"Loading XTTS v2 model on {self.device}...")
            try:
                self.model = TTS(
                    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
                    gpu=(self.device == "cuda"),
                    progress_bar=False,
                    split_sentences=True
                )
                logger.info("XTTS model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load XTTS model: {str(e)}")
                raise

    def get_available_voices(self) -> list:
        """Get list of XTTS voice options"""
        # XTTS supports multiple languages and can use any speaker audio
        voices = []

        # Add preset voice options
        preset_voices = [
            {"name": "en-female", "displayName": "English - Female", "language": "en"},
            {"name": "en-male", "displayName": "English - Male", "language": "en"},
            {"name": "es-female", "displayName": "Spanish - Female", "language": "es"},
            {"name": "fr-female", "displayName": "French - Female", "language": "fr"},
            {"name": "de-male", "displayName": "German - Male", "language": "de"},
            {"name": "it-female", "displayName": "Italian - Female", "language": "it"},
            {"name": "pt-female", "displayName": "Portuguese - Female", "language": "pt"},
            {"name": "ja-female", "displayName": "Japanese - Female", "language": "ja"},
        ]

        for voice in preset_voices:
            voices.append({
                "name": voice["name"],
                "displayName": voice["displayName"],
                "engine": "xtts",
                "language": voice["language"]
            })

        logger.info(f"XTTS available voices: {len(voices)}")
        return voices

    def generate_speech(
        self,
        text: str,
        voice: str,
        language: str = "en",
        reference_audio: str = None
    ) -> dict:
        """
        Generate speech using XTTS v2
        
        Args:
            text: Text to synthesize
            voice: Voice name/preset
            language: Language code (en, es, fr, etc.)
            reference_audio: Optional path to reference WAV file for voice cloning
        """
        try:
            # Validate inputs
            if not text or not text.strip():
                raise ValueError("Text cannot be empty")

            if language not in self.supported_languages:
                raise ValueError(f"Language not supported: {language}")

            # Load model if not already loaded
            if self.model is None:
                self._load_model()

            logger.info(f"Generating XTTS speech: voice={voice}, language={language}, text_len={len(text)}")

            # Prepare speaker audio
            speaker_audio = reference_audio if reference_audio else None

            # Generate speech
            self.model.tts_to_file(
                text=text,
                speaker_wav=speaker_audio,
                language=language,
                file_path=self.output_file,
                split_sentences=True,
                progress_bar=False
            )

            if not os.path.exists(self.output_file):
                logger.error("XTTS output file was not created")
                raise RuntimeError("Audio file not created")

            file_size = os.path.getsize(self.output_file)
            logger.info(f"XTTS speech generated successfully: {self.output_file} ({file_size} bytes)")

            return {
                "status": "success",
                "engine": "xtts",
                "message": "Speech generated with XTTS v2 (High Quality)",
                "audio_url": "/audio",
                "file_size": file_size
            }

        except Exception as e:
            logger.error(f"XTTS engine error: {str(e)}")
            raise

    def is_available(self) -> bool:
        """Check if XTTS is available"""
        return XTTS_AVAILABLE
