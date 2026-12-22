"""Nhận diện khung xương toàn thân bằng MediaPipe Pose.
Trả về dict {tên_khớp: (x_px, y_px, độ_tin_cậy)}, ĐÃ lật gương trục X
(người chơi giơ tay phải -> robot giơ tay bên phải màn hình)."""

LANDMARKS = {
    "nose": 0, "l_shoulder": 11, "r_shoulder": 12, "l_elbow": 13, "r_elbow": 14,
    "l_wrist": 15, "r_wrist": 16, "l_hip": 23, "r_hip": 24,
    "l_knee": 25, "r_knee": 26, "l_ankle": 27, "r_ankle": 28,
}


class PoseDetector:
    def __init__(self, model_complexity=1):
        import cv2
        import mediapipe as mp
        self._cv2 = cv2
        if not hasattr(mp, "solutions"):
            raise RuntimeError("mediapipe quá mới. Chạy: pip uninstall -y mediapipe  rồi  pip install mediapipe==0.10.21")
        self._pose = mp.solutions.pose.Pose(
            model_complexity=model_complexity,
            min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def detect(self, frame_bgr):
        h, w = frame_bgr.shape[:2]
        result = self._pose.process(self._cv2.cvtColor(frame_bgr, self._cv2.COLOR_BGR2RGB))
        if not result.pose_landmarks:
            return None
        pts = result.pose_landmarks.landmark
        return {name: (w - pts[i].x * w, pts[i].y * h, pts[i].visibility)
                for name, i in LANDMARKS.items()}

    def close(self):
        self._pose.close()
