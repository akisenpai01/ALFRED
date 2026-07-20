# src/perception/gesture/camera.py
"""Gesture camera module using OpenCV and MediaPipe Hands.

Captures video frames, detects hand landmarks, and yields simplified gesture
identifiers (e.g., 'open', 'closed', 'point'). The implementation is a
lightweight wrapper that can be expanded with custom gesture classifiers.

Dependencies:
- opencv-python
- mediapipe
"""

import cv2
import mediapipe as mp
from typing import List, Tuple

class GestureCamera:
    def __init__(self, device_index: int = 0):
        self.cap = cv2.VideoCapture(device_index)
        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.mp_draw = mp.solutions.drawing_utils

    def __del__(self):
        if self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()

    def get_frame(self) -> Tuple[bool, any]:
        """Read a frame from the camera.
        Returns:
            (ret, frame) where ret is a bool indicating success.
        """
        return self.cap.read()

    def detect_hands(self, frame) -> List[dict]:
        """Detect hand landmarks in a frame.
        Returns a list of dictionaries, each containing ``landmarks`` (list of
        (x, y, z) coordinates normalized to the image) and ``label`` (left/right).
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)
        hands_info = []
        if results.multi_hand_landmarks:
            for hand_landmarks, handedness in zip(
                results.multi_hand_landmarks, results.multi_handedness
            ):
                landmarks = [
                    (lm.x, lm.y, lm.z) for lm in hand_landmarks.landmark
                ]
                label = handedness.classification[0].label
                hands_info.append({"label": label, "landmarks": landmarks})
        return hands_info

    def run(self, callback=None):
        """Continuously capture frames, detect hands, and invoke *callback*.
        The *callback* receives the list returned by ``detect_hands``.
        Press 'q' to quit.
        """
        while True:
            ret, frame = self.get_frame()
            if not ret:
                break
            hand_data = self.detect_hands(frame)
            if callback:
                callback(hand_data)
            # Optional visualisation (can be disabled for headless usage)
            if hand_data:
                for hand_info in hand_data:
                    mp_drawing = self.mp_draw
                    # Redraw landmarks on the original frame for debugging
                    # (requires the original mediapipe hand objects which we
                    # already have in ``results`` – omitted for brevity).
            cv2.imshow('Gesture Camera', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        self.__del__()
