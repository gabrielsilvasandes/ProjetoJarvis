import tempfile
from fish_audio_sdk import Session, TTSRequest

from app.config.settings import FISH_API_KEY
from app.voice.text_normalizer import TextNormalizer


class TextToSpeech:
    """Converte texto em áudio usando o Fish Audio (voz Jarvis)."""

    def __init__(self):
        self.session = Session(FISH_API_KEY)
        self.reference_id = "a5b93aeddcc948c19ea04f0afe9d178c"
        self.model = "s2.1-pro-free"
        self.normalizer = TextNormalizer()

    def synthesize(self, text: str) -> str:
        normalized_text = self.normalizer.normalize(text)

        temp_file = tempfile.NamedTemporaryFile(
            suffix=".mp3", delete=False
        )

        request = TTSRequest(
            text=normalized_text,
            reference_id=self.reference_id,
            latency="balanced",   # prioriza velocidade (~300ms) em vez de qualidade máxima
            chunk_length=100      # chunks menores começam a tocar mais rápido
        )

        with open(temp_file.name, "wb") as f:
            for chunk in self.session.tts(request, backend=self.model):
                f.write(chunk)

        return temp_file.name