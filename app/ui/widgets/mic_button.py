from PySide6.QtWidgets import QPushButton


class MicButton(QPushButton):
    """Botão de microfone com estado visual de gravando / parado."""

    def __init__(self, parent=None):
        super().__init__("🎤", parent)
        self.setFixedSize(48, 48)
        self._is_recording = False
        self._update_style()

    def set_recording(self, recording: bool):
        self._is_recording = recording
        self.setText("⏹" if recording else "🎤")
        self._update_style()

    def _update_style(self):
        color = "#e74c3c" if self._is_recording else "rgba(255, 255, 255, 0.95)"
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border-radius: 24px;
                font-size: 18px;
                border: 2px solid rgba(255, 255, 255, 0.6);
            }}
            QPushButton:hover {{
                border: 2px solid #4a90e2;
            }}
        """)