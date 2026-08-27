from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

from app.ui.workers.camera_worker import CameraWorker


class CameraView(QWidget):
    """Janela flutuante que mostra a câmera com detecção de mãos em tempo real."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Jarvis — Visão")
        self.setFixedSize(640, 560)

        self.camera_worker = None

        # Controle de debounce: evita que o Jarvis fale o gesto a cada frame
        self._last_spoken_gesture = None
        self._stable_count = 0

        # Layout principal
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Área de vídeo
        self.video_label = QLabel()
        self.video_label.setFixedSize(640, 480)
        self.video_label.setStyleSheet("background-color: black;")
        layout.addWidget(self.video_label)

        # Texto com o gesto detectado
        self.gesture_label = QLabel("Aguardando detecção...")
        self.gesture_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gesture_label.setStyleSheet("""
            color: white;
            font-size: 18px;
            padding: 10px;
            background-color: rgba(0, 0, 0, 0.6);
        """)
        layout.addWidget(self.gesture_label)

        # Botão de fechar
        self.close_button = QPushButton("Fechar câmera")
        self.close_button.clicked.connect(self.close)
        layout.addWidget(self.close_button)

    # Inicia a captura de câmera
    def start(self):
        self.camera_worker = CameraWorker()
        self.camera_worker.frame_ready.connect(self._update_frame)
        self.camera_worker.gesture_detected.connect(self._update_gesture)
        self.camera_worker.error.connect(self._show_error)
        self.camera_worker.start()

    # Atualiza a imagem exibida a cada novo frame
    def _update_frame(self, qt_image):
        pixmap = QPixmap.fromImage(qt_image)
        self.video_label.setPixmap(pixmap)

    # Atualiza o texto do gesto detectado e comenta por voz quando estável
    def _update_gesture(self, finger_count: int, gesture: str):
        self.gesture_label.setText(f"{gesture}  •  {finger_count} dedo(s)")

        if gesture == self._last_spoken_gesture:
            self._stable_count += 1
        else:
            self._stable_count = 0
            self._last_spoken_gesture = gesture

        # Só comenta quando o gesto se mantém estável por ~1.5s (30 frames)
        if self._stable_count == 30:
            main_window = self.parent()
            if main_window and hasattr(main_window, "_speak_response"):
                main_window._speak_response(f"Detectei: {gesture}, senhor.")

    def _show_error(self, message: str):
        self.gesture_label.setText(f"Erro: {message}")

    # Para a câmera ao fechar a janela
    def closeEvent(self, event):
        if self.camera_worker:
            self.camera_worker.stop()
        super().closeEvent(event)