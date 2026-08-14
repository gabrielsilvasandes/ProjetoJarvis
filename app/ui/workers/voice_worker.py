from PySide6.QtCore import QThread, Signal

from app.voice.speech_to_text import SpeechToText
from app.voice.text_to_speech import TextToSpeech


class VoiceWorker(QThread):
    """Processa: áudio gravado -> transcrição -> resposta da IA -> síntese de voz."""

    finished = Signal(str, str, str)  # texto_usuario, texto_resposta, caminho_audio_resposta
    error = Signal(str)

    def __init__(self, audio_path: str, input_handler, jarvis):
        super().__init__()
        self.audio_path = audio_path
        self.input_handler = input_handler
        self.jarvis = jarvis
        self.stt = SpeechToText()
        self.tts = TextToSpeech()

    def run(self):
        try:
            user_text = self.stt.transcribe(self.audio_path)

            if not user_text:
                self.error.emit("Não entendi o que você disse.")
                return

            processed = self.input_handler.process(user_text)
            response_text = self.jarvis.process(processed)

            audio_response_path = self.tts.synthesize(response_text)

            self.finished.emit(user_text, response_text, audio_response_path)

        except Exception as e:
            self.error.emit(str(e))
