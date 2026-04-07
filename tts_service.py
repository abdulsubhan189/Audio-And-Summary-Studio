import pyttsx3
import tempfile
import os
from gtts import gTTS

class TTSService:
    def __init__(self):
        self.engine = None  # will be created on demand

    def speak_gtts(self, text, lang='en', speed=1.0):
        """Generate speech using gTTS (online, better quality)"""
        tts = gTTS(text=text, lang=lang, slow=(speed < 1.0))
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as f:
            tts.save(f.name)
            return f.name

    def speak_pyttsx3(self, text, rate=150, volume=0.9):
        """Offline fallback (English only)"""
        engine = pyttsx3.init()
        engine.setProperty('rate', int(rate))
        engine.setProperty('volume', volume)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as f:
            engine.save_to_file(text, f.name)
            engine.runAndWait()
        engine.stop()
        return f.name

    def generate(self, text, model='standard', lang='en', speed=1.0, pitch=1.0):
        """
        model: 'standard' (gTTS) or 'neural' (still gTTS for now, can be upgraded)
        """
        if model == 'neural':
            # For demo, gTTS is already quite natural
            pass
        return self.speak_gtts(text, lang, speed)

tts_service = TTSService()