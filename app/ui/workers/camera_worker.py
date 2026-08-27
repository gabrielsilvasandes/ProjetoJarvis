import cv2
from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage

from app.vision.hand_tracker import HandTracker


class CameraWorker(QThread):
    """Captura a webcam continuamente, processa os frames e emite o resultado."""

    frame_ready = Signal(QImage)
    gesture_detected = Signal(int, str)  # quantidade de dedos, nome do gesto
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self._running = False
        self.hand_tracker = HandTracker()

    def run(self):
        capture = cv2.VideoCapture(0)

        if not capture.isOpened():
            self.error.emit("Não foi possível acessar a câmera.")
            return

        self._running = True

        while self._running:
            success, frame = capture.read()
            if not success:
                continue

            frame = cv2.flip(frame, 1)  # espelha, como um espelho real
            frame, finger_count, gesture = self.hand_tracker.process_frame(frame)

            if gesture:
                self.gesture_detected.emit(finger_count, gesture)

            # Converte de BGR (OpenCV) para RGB (Qt) e monta a QImage
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_frame.shape
            qt_image = QImage(rgb_frame.data, w, h, ch * w, QImage.Format.Format_RGB888)

            self.frame_ready.emit(qt_image.copy())

        capture.release()
        self.hand_tracker.close()

    def stop(self):
        self._running = False
        self.wait()