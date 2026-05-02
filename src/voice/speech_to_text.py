"""
Speech-to-text module (robust version)
"""

import speech_recognition as sr
from loguru import logger
from typing import Optional


class SpeechToText:
    def __init__(self, engine: str = "google"):
        self.engine = engine
        self.recognizer = sr.Recognizer()

    def transcribe_from_mic(self, timeout: int = 5) -> Optional[str]:
        """
        Capture and transcribe speech from microphone
        """

        try:
            # Check microphone access safely
            mic = sr.Microphone()

        except Exception as e:
            logger.error("🎤 Microphone not found or not accessible")
            logger.error(str(e))
            return None

        try:
            with mic as source:
                logger.info("🎤 Listening... speak now")

                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=10
                )

            logger.info("📝 Processing speech...")

            # -----------------------------
            # ENGINE SELECTION
            # -----------------------------
            if self.engine == "google":
                text = self.recognizer.recognize_google(audio)

            elif self.engine == "sphinx":
                # offline mode (lower accuracy)
                text = self.recognizer.recognize_sphinx(audio)

            else:
                text = self.recognizer.recognize_google(audio)

            logger.info(f"✅ Transcribed: {text}")
            return text

        # -----------------------------
        # ERROR HANDLING
        # -----------------------------
        except sr.WaitTimeoutError:
            logger.warning("⏱ No speech detected")
            return None

        except sr.UnknownValueError:
            logger.warning("❌ Could not understand audio")
            return None

        except sr.RequestError:
            logger.error("🌐 Network error (Google API issue)")
            return None

        except Exception as e:
            logger.error(f"💥 Speech error: {e}")
            return None