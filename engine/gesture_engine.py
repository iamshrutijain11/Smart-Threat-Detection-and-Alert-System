from backend.detection.hand_gesture_detector import HandGestureDetector

class GestureEngine:
    def __init__(self):
        self.detector = HandGestureDetector()

    def process(self, frame):
        frame, gestures = self.detector.process_frame(frame)
        frame = self.detector.draw_gestures(frame, gestures)
        return frame, {
            "mode": "gesture",
            "gestures": gestures
        }
