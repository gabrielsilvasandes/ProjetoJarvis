import os
import time
import math
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
    RunningMode
)

MODEL_PATH = "app/vision/models/hand_landmarker.task"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)

# Conexões entre os 21 pontos da mão (esqueleto), fixas — não dependem de mp.solutions
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


class HandTracker:
    """Detecta mãos, conta dedos levantados e reconhece gestos usando MediaPipe (API de Tasks)."""

    def __init__(self):
        self._ensure_model_downloaded()

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )

        self.landmarker = HandLandmarker.create_from_options(options)
        self._start_time = time.time()

    # Baixa o modelo uma única vez, na primeira execução
    def _ensure_model_downloaded(self):
        if not os.path.exists(MODEL_PATH):
            os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
            print("Baixando modelo de detecção de mãos (uma única vez)...")
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
            print("Modelo baixado com sucesso.")

    def _distance(self, point_a, point_b) -> float:
        return math.hypot(point_a.x - point_b.x, point_a.y - point_b.y)

    # Determina quais dedos estão levantados, de forma robusta à rotação da mão.
    # Retorna [polegar, indicador, médio, anelar, mínimo]
    def _get_fingers_up(self, landmarks, handedness: str) -> list[bool]:
        fingers = []

        # Polegar: compara a distância da ponta (4) e da base (2) até a base do
        # mindinho (17). Se a ponta estiver mais longe que a base, está esticado.
        # Funciona mesmo com o polegar dobrado sobre a palma, diferente da
        # comparação simples de eixo X.
        thumb_tip_distance = self._distance(landmarks[4], landmarks[17])
        thumb_base_distance = self._distance(landmarks[2], landmarks[17])
        fingers.append(thumb_tip_distance > thumb_base_distance * 1.1)

        # Demais dedos: compara a distância da ponta até o pulso (0) com a
        # distância da articulação intermediária (PIP) até o pulso. Robusto
        # a rotação da mão, diferente de só comparar o eixo Y.
        finger_joints = [(8, 6), (12, 10), (16, 14), (20, 18)]  # (ponta, PIP)

        for tip_id, pip_id in finger_joints:
            tip_distance = self._distance(landmarks[tip_id], landmarks[0])
            pip_distance = self._distance(landmarks[pip_id], landmarks[0])
            fingers.append(tip_distance > pip_distance * 1.05)

        return fingers

    def _recognize_gesture(self, fingers: list[bool]) -> str:
        count = sum(fingers)

        # fingers = [polegar, indicador, médio, anelar, mínimo]

        if count == 0:
            return "punho fechado"
        if count == 5:
            return "mão aberta (Pare)"
        if fingers == [True, True, False, False, True]:
            return "eu te amo"
        if fingers == [False, True, True, False, False]:
            return "sinal de paz"
        if fingers == [True, False, False, False, False]:
            return "joinha"
        if fingers == [False, True, False, False, False]:
            return "apontando"
        if fingers == [True, False, False, False, True]:
            return "rock"
        if fingers == [True, True, False, False, False]:
            return "positivo (OK)"

        return f"{count} dedos levantados"

    # Desenha manualmente o esqueleto da mão (sem depender de mp.solutions.drawing_utils)
    def _draw_landmarks(self, frame_bgr, landmarks):
        h, w, _ = frame_bgr.shape
        points = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]

        for start_idx, end_idx in HAND_CONNECTIONS:
            cv2.line(frame_bgr, points[start_idx], points[end_idx], (0, 255, 0), 2)

        for point in points:
            cv2.circle(frame_bgr, point, 4, (0, 0, 255), -1)

    def process_frame(self, frame_bgr):
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)

        timestamp_ms = int((time.time() - self._start_time) * 1000)
        result = self.landmarker.detect_for_video(mp_image, timestamp_ms)

        finger_count = 0
        gesture = None

        if result.hand_landmarks and result.handedness:
            for hand_landmarks, handedness_info in zip(
                result.hand_landmarks, result.handedness
            ):
                self._draw_landmarks(frame_bgr, hand_landmarks)

                handedness = handedness_info[0].category_name
                fingers = self._get_fingers_up(hand_landmarks, handedness)

                finger_count = sum(fingers)
                gesture = self._recognize_gesture(fingers)

        return frame_bgr, finger_count, gesture

    def close(self):
        self.landmarker.close()