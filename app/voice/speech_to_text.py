from groq import Groq
from app.config.settings import GROQ_API_KEY  # ajuste o nome se for diferente


class SpeechToText:
    """Transcreve áudio para texto usando o Whisper (via Groq)."""

    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)

    def transcribe(self, audio_path: str) -> str:
        with open(audio_path, "rb") as audio_file:
            transcription = self.client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-large-v3",
                language="pt"
            )
        return transcription.text.strip()