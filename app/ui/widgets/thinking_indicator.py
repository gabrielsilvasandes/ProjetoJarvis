from PySide6.QtWidgets import QLabel
from PySide6.QtCore import QTimer


class ThinkingIndicator(QLabel):
    """Indicador animado de 'processando', com reticências pulsando."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._dots = 0
        self.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.75);
                font-size: 14px;
                font-style: italic;
            }
        """)
        self.hide()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate)

    def _animate(self):
        self._dots = (self._dots + 1) % 4
        self.setText("Processando" + "." * self._dots)

    # Mostra o indicador e inicia a animação
    def start(self):
        self._dots = 0
        self.setText("Processando")
        self.show()
        self._timer.start(400)

    # Esconde o indicador e para a animação
    def stop(self):
        self._timer.stop()
        self.hide()