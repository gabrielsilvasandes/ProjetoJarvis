from PySide6.QtWidgets import QLineEdit, QGraphicsDropShadowEffect
from PySide6.QtGui import QColor
from PySide6.QtCore import Signal

class InputBox(QLineEdit):

    text_submitted = Signal(str)

    def __init__(self, parent = None):
        super().__init__(parent)
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        self.setPlaceholderText("Digite algo aqui...")
        self.setFixedSize(300, 40)
        self.setStyleSheet("""
            QLineEdit {
                background-color: black;
                border-radius: 15px;
                padding: 0 15px;
                border: 1px solid #cccccc;
                font-size: 14px;
            }
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

    def _connect_signals(self):
        self.returnPressed.connect(self._on_return_pressed)

    def _on_return_pressed(self):
        text = self.text().strip()
        if text:
            self.text_submitted.emit(text)
            self.clear()
