from PySide6.QtCore import QThread, Signal

from app.voice.text_to_speech import TextToSpeech


class TTSWorker(QThread):
    """Gera o áudio de uma resposta em uma thread separada."""

    finished = Signal(str)  # caminho_audio_resposta
    error = Signal(str)

    def __init__(self, text: str):
        super().__init__()
        self.text = text
        self.tts = TextToSpeech()

    def run(self):
        try:
            audio_path = self.tts.synthesize(self.text)
            self.finished.emit(audio_path)
        except Exception as e:
            self.error.emit(str(e))