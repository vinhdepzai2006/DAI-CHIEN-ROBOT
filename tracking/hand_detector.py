"""Nhận diện bàn tay bằng MediaPipe Hands (tối đa 2 tay).
Khung hình đưa vào phải là khung ĐÃ LẬT GƯƠNG (giơ tay phải -> tay xuất hiện bên phải màn hình)."""

# Các "thanh" nối giữa 21 khớp bàn tay (để vẽ khung xương lên hình camera)
HAND_BONES = (
    (0, 1), (1, 2), (2, 3), (3, 4),            # ngón cái
    (0, 5), (5, 6), (6, 7), (7, 8),            # ngón trỏ
    (5, 9), (9, 10), (10, 11), (11, 12),       # ngón giữa
    (9, 13), (13, 14), (14, 15), (15, 16),     # ngón áp út
    (13, 17), (17, 18), (18, 19), (19, 20),    # ngón út
    (0, 17),                                   # mép bàn tay
)


class HandDetector:
    def __init__(self, model_complexity=1, max_hands=2):
        import cv2
        import mediapipe as mp
        self._cv2 = cv2
        if not hasattr(mp, "solutions"):
            raise RuntimeError("mediapipe quá mới. Chạy: pip uninstall -y mediapipe  rồi  pip install mediapipe==0.10.21")
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False, max_num_hands=max_hands,
            model_complexity=model_complexity,
            min_detection_confidence=0.6, min_tracking_confidence=0.5)

    def detect(self, frame_bgr):
        """Trả về list các bàn tay; mỗi bàn tay là list 21 điểm (x_px, y_px)."""
        h, w = frame_bgr.shape[:2]
        result = self._hands.process(self._cv2.cvtColor(frame_bgr, self._cv2.COLOR_BGR2RGB))
        if not result.multi_hand_landmarks:
            return []
        return [[(p.x * w, p.y * h) for p in hand.landmark] for hand in result.multi_hand_landmarks]

    def close(self):
        self._hands.close()
