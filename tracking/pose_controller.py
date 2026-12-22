"""Chạy camera + nhận diện tư thế ở luồng nền (thread) để không làm giật game.
Game chỉ cần gọi start(), get_state(), get_preview(), recalibrate(), stop().
Mọi lỗi được lưu vào self.status (hiện trên màn hình) và in ra terminal."""
import threading
import time
import traceback

import config

PREVIEW_W, PREVIEW_H = 320, 240
BONES = [("l_shoulder", "r_shoulder"), ("l_shoulder", "l_elbow"), ("l_elbow", "l_wrist"),
         ("r_shoulder", "r_elbow"), ("r_elbow", "r_wrist"), ("l_shoulder", "l_hip"),
         ("r_shoulder", "r_hip"), ("l_hip", "r_hip"), ("l_hip", "l_knee"), ("l_knee", "l_ankle"),
         ("r_hip", "r_knee"), ("r_knee", "r_ankle")]


class PoseController:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.status = "Chưa khởi động"
        self.frames = 0
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._state = None
        self._preview = None
        self._recal = False

    def start(self):
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self.status = "Đang khởi động..."
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        self._thread = None

    def recalibrate(self):
        self._recal = True

    def get_state(self):
        with self._lock:
            return self._state

    def get_preview(self):
        """(bytes_RGB, (rộng, cao)) của ảnh camera đã vẽ khung xương, hoặc None."""
        with self._lock:
            return self._preview

    @property
    def available(self):
        return self.status == "Đang theo dõi"

    def _run(self):
        cam = detector = None
        try:
            self.status = "Đang tải thư viện (lần đầu có thể mất vài giây)..."
            import cv2
            from tracking.camera import Camera
            from tracking.pose_detector import PoseDetector
            from tracking.pose_smoother import PoseSmoother
            from tracking.pose_to_robot import PoseToRobot

            self.status = "Đang mở camera..."
            cam = Camera(self.camera_index)
            self.status = "Đang tải mô hình nhận diện..."
            detector = PoseDetector()
            smoother = PoseSmoother(0.5)
            mapper = PoseToRobot(config.IDLE_POSE, config.ROBOT_TORSO)
            self.status = "Chờ hình đầu tiên..."

            while not self._stop.is_set():
                frame = cam.read()
                if frame is None:
                    self.status = "Không đọc được hình từ camera"
                    time.sleep(0.05)
                    continue
                self.frames += 1
                h, w = frame.shape[:2]
                if self._recal:
                    mapper.recalibrate()
                    self._recal = False
                lm = detector.detect(frame)
                small = cv2.flip(cv2.resize(frame, (PREVIEW_W, PREVIEW_H)), 1)
                if lm is None:
                    self.status = "Không thấy người - lùi ra để camera thấy toàn thân, cần đủ sáng"
                    smoother.reset()
                    state = None
                else:
                    sm = smoother.update(lm)
                    state = mapper.map(sm, w, h)
                    self.status = "Đang theo dõi"
                    sx, sy = PREVIEW_W / w, PREVIEW_H / h
                    for a, b in BONES:
                        if sm[a][2] > 0.4 and sm[b][2] > 0.4:
                            cv2.line(small, (int(sm[a][0] * sx), int(sm[a][1] * sy)),
                                     (int(sm[b][0] * sx), int(sm[b][1] * sy)), (80, 255, 120), 2)
                    for name, (x, y, v) in sm.items():
                        if v > 0.4:
                            cv2.circle(small, (int(x * sx), int(y * sy)), 4, (40, 160, 255), -1)
                rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                with self._lock:
                    self._state = state
                    self._preview = (rgb.tobytes(), (PREVIEW_W, PREVIEW_H))
        except Exception as e:
            traceback.print_exc()
            msg = str(e) or e.__class__.__name__
            self.status = f"Lỗi: {msg}"
        finally:
            if cam is not None:
                cam.release()
            if detector is not None:
                detector.close()
