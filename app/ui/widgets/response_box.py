from PySide6.QtWidgets import QTextEdit


class ResponseBox(QTextEdit):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setReadOnly(True)

        self.setStyleSheet("""
            QTextEdit {
                color: white;
                background-color: rgba(0, 0, 0, 150);
                border: none;
                border-radius: 12px;
                padding: 15px;
                font-size: 16px;
            }
        """)

    def add_message(self, user_message: str, jarvis_response: str):
        self.append(
            f"<b>Você</b><br>"
            f"{user_message}<br><br>"
            f"<b>Jarvis</b><br>"
            f"{jarvis_response}<br><br>"
        )

        self.verticalScrollBar().setValue(
            self.verticalScrollBar().maximum()
        )
