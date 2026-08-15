from PySide6.QtWidgets import QPushButton


class StopSpeechButton(QPushButton):
    """Botão para interromper a fala do Jarvis a qualquer momento."""

    def __init__(self, parent=None):
        super().__init__("⏹", parent)
        self.setFixedSize(48, 48)
        self.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 24px;
                font-size: 16px;
                border: 2px solid rgba(255, 255, 255, 0.6);
            }
            QPushButton:hover {
                border: 2px solid #e74c3c;
            }
        """)