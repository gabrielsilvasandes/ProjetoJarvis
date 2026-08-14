import tempfile
from fish_audio_sdk import Session, TTSRequest

from app.config.settings import FISH_API_KEY


class TextToSpeech:
    """Converte texto em áudio usando o Fish Audio (voz Jarvis)."""

    def __init__(self):
        self.session = Session(FISH_API_KEY)
        self.reference_id = "a5b93aeddcc948c19ea04f0afe9d178c"  # voz "Jarvis (UCM)"
        self.model = "s2.1-pro-free"

    def synthesize(self, text: str) -> str:
        temp_file = tempfile.NamedTemporaryFile(
            suffix=".mp3", delete=False
        )

        request = TTSRequest(
            text=text,
            reference_id=self.reference_id
        )

        with open(temp_file.name, "wb") as f:
            for chunk in self.session.tts(request, backend=self.model):
                f.write(chunk)

        return temp_file.name