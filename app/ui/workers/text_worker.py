from PySide6.QtCore import QThread, Signal


class TextWorker(QThread):
    """Processa uma mensagem de texto em uma thread separada, sem travar a UI."""

    finished = Signal(str, str)  # texto_usuario, texto_resposta
    error = Signal(str)

    def __init__(self, text: str, input_handler, jarvis):
        super().__init__()
        self.text = text
        self.input_handler = input_handler
        self.jarvis = jarvis

    def run(self):
        try:
            processed = self.input_handler.process(self.text)
            response = self.jarvis.process(processed)
            self.finished.emit(processed, response)
        except Exception as e:
            self.error.emit(str(e))