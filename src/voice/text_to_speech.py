"""
Text-to-Speech module (improved & stable)
"""

import pyttsx3
from loguru import logger
from typing import Optional


class TextToSpeech:
    def __init__(self, engine: str = "pyttsx3"):
        self.engine_name = engine

        try:
            self.engine = pyttsx3.init()
            self._configure_engine()
        except Exception as e:
            logger.error(f"❌ Failed to initialize TTS engine: {e}")
            self.engine = None

    # -----------------------------
    # CONFIGURE VOICE
    # -----------------------------
    def _configure_engine(self):
        """Configure TTS settings"""

        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 0.9)

        try:
            voices = self.engine.getProperty('voices')

            if voices:
                # Prefer female / English voice if available
                for voice in voices:
                    name = voice.name.lower()

                    if "female" in name or "zira" in name or "english" in name:
                        self.engine.setProperty('voice', voice.id)
                        break

                logger.info(f"🔊 Voice set: {voices[0].name}")

        except Exception as e:
            logger.warning(f"⚠ Voice selection failed: {e}")

        logger.info("🔊 TTS engine ready")

    # -----------------------------
    # SPEAK FUNCTION
    # -----------------------------
    def speak(self, text: str, save_to_file: Optional[str] = None) -> bool:
        """
        Convert text to speech
        """

        if not self.engine:
            logger.error("❌ TTS engine not available")
            return False

        try:
            # Clean empty input
            if not text or not text.strip():
                logger.warning("⚠ Empty text provided")
                return False

            text = str(text)

            if save_to_file:
                self.engine.save_to_file(text, save_to_file)
                self.engine.runAndWait()
                logger.info(f"💾 Audio saved: {save_to_file}")
            else:
                self.engine.say(text)
                self.engine.runAndWait()

            return True

        except Exception as e:
            logger.error(f"💥 TTS error: {e}")
            return False