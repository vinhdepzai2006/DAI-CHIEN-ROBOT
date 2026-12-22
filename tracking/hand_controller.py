"""Điều khiển game bằng CỬ CHỈ TAY qua webcam.

Chạy camera + nhận diện ở luồng nền (thread) để game không bị giật.
Giao diện giống PoseController cũ: start(), stop(), get_state(), get_preview(), status.
get_state() trả về dict:
  gesture      tên cử chỉ đang giữ hoặc None
  move_x       -1 / 0 / +1
  attack       đang bắn / đấm
  jump, skill1, skill2, form_skill1/2/3, joints  (giữ để tương thích với code cũ)
"""
import math
import threading
import time
import traceback

from tracking.hand_gestures import GESTURE_LABELS, GestureFilter, classify_controls, hand_size

PREVIEW_W, PREVIEW_H = 320, 240
COLOR_BONE = (80, 255, 120)       # RGB: thanh xương bình thường
COLOR_JOINT = (255, 160, 40)
COLOR_ACTIVE = (255, 230, 60)     # khi cử chỉ đã được nhận


def gesture_to_state(gesture, hands=0, shield=False):
    return {
        "gesture": gesture,
        "shield": shield or gesture == "shield",
        "move_x": {"move_right": 1.0, "move_left": -1.0, "right": 1.0, "left": -1.0}.get(gesture, 0.0),
        "attack": gesture in ("attack", "right", "left", "jump"),
        "jump": gesture == "jump",
        "skill1": False, "skill2": False,
        "form_skill1": gesture == "form_skill1",
        "form_skill2": gesture == "form_skill2",
        "form_skill3": gesture == "form_skill3",
        "joints": None,
        "hands": hands,
    }


class HandController:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.status = "Chưa khởi động"
        self.frames = 0
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._state = None
        self._preview = None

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
        """Điều khiển bằng tay không cần căn vị trí; giữ hàm này cho tương thích."""

    def get_state(self):
        with self._lock:
            return self._state

    def get_preview(self):
        """(bytes_RGB, (rộng, cao)) của ảnh camera đã vẽ khung xương bàn tay, hoặc None."""
        with self._lock:
            return self._preview

    @property
    def available(self):
        return self.status == "Đang theo dõi"

    def _run(self):
        cam = detector = None
        try:
            self.status = "Đang tải thư viện (lần đầu có thể mất vài giây)..."
            try:
                import cv2
                from tracking.camera import Camera
                from tracking.hand_detector import HAND_BONES, HandDetector
            except ImportError:
                raise RuntimeError("Chưa cài opencv-python / mediapipe. Chạy: pip install -r requirements-tracking.txt")

            self.status = "Đang mở camera..."
            cam = Camera(self.camera_index)
            self.status = "Đang tải mô hình nhận diện tay..."
            detector = HandDetector()
            gfilter = GestureFilter(confirm=3, release=5)
            shield_filter = GestureFilter(confirm=3, release=5)
            two_hands = False
            self.status = "Chờ hình đầu tiên..."

            while not self._stop.is_set():
                frame = cam.read()
                if frame is None:
                    self.status = "Không đọc được hình từ camera"
                    time.sleep(0.05)
                    continue
                self.frames += 1
                frame = cv2.flip(frame, 1)                 # lật gương
                hands = detector.detect(frame)
                primary, closed = classify_controls(hands)
                paired = len(hands) >= 2 and not closed
                if hands and paired != two_hands:
                    two_hands = paired
                    gfilter.reset()
                gesture = gfilter.update(primary)
                shield = shield_filter.update("shield" if closed else None) is not None
                self.status = "Đang theo dõi" if hands else "Chưa thấy tay - đưa tay vào khung hình, cần đủ sáng"

                h, w = frame.shape[:2]
                pointer = None
                if len(hands) == 1:
                    hand = hands[0]
                    x, y = hand[8]
                    gap = math.dist(hand[4], hand[8]) / hand_size(hand)
                    pointer = (x / w, y / h, gap, time.monotonic())
                small = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
                sx, sy = PREVIEW_W / w, PREVIEW_H / h
                bone = COLOR_ACTIVE if gesture or shield else COLOR_BONE
                for p in hands:
                    pts = [(int(x * sx), int(y * sy)) for x, y in p]
                    for a, b in HAND_BONES:
                        cv2.line(small, pts[a], pts[b], bone[::-1], 3)       # BGR
                    for q in pts:
                        cv2.circle(small, q, 4, COLOR_JOINT[::-1], -1)
                rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                with self._lock:
                    self._state = gesture_to_state(gesture, len(hands), shield)
                    self._state["pointer"] = pointer
                    self._preview = (rgb.tobytes(), (PREVIEW_W, PREVIEW_H))
        except Exception as e:
            traceback.print_exc()
            self.status = f"Lỗi: {str(e) or e.__class__.__name__}"
        finally:
            if cam is not None:
                cam.release()
            if detector is not None:
                detector.close()


def gesture_label(gesture):
    return GESTURE_LABELS.get(gesture, "-")
