"""Chẩn đoán camera + MediaPipe. Chạy:  python -m tools.camera_check
Gửi toàn bộ nội dung in ra cho người hỗ trợ nếu camera trong game vẫn không chạy."""
import sys
import time

import config

print("Python:", sys.version.split()[0])
try:
    import numpy
    print("numpy:", numpy.__version__)
    import cv2
    print("OpenCV:", cv2.__version__)
except Exception as e:
    print("THIẾU/LỖI opencv hoặc numpy:", e)
    print("-> pip install -r requirements-tracking.txt")
    sys.exit(1)
try:
    import mediapipe as mp
    print("mediapipe:", getattr(mp, "__version__", "?"), "| có mp.solutions:", hasattr(mp, "solutions"))
    if not hasattr(mp, "solutions"):
        print("-> Bản mediapipe quá mới. Chạy lần lượt:")
        print("   pip uninstall -y mediapipe")
        print("   pip install mediapipe==0.10.21 \"numpy<2\"")
        sys.exit(1)
except Exception as e:
    print("THIẾU/LỖI mediapipe:", e)
    sys.exit(1)

from tracking.camera import Camera
from tracking.pose_detector import PoseDetector

try:
    cam = Camera(config.CAMERA_INDEX)
except Exception as e:
    print("KHÔNG MỞ ĐƯỢC CAMERA:", e)
    sys.exit(1)
print("Mở camera OK:", cam.info)
frame = cam.read()
print("Khung hình:", None if frame is None else frame.shape)
det = PoseDetector()
found, total = 0, 40
t0 = time.time()
print(f"Đang thử nhận diện {total} khung hình - hãy đứng trước camera, thấy toàn thân...")
for _ in range(total):
    f = cam.read()
    if f is not None and det.detect(f) is not None:
        found += 1
print(f"Nhận diện được người: {found}/{total} khung hình  ({total / (time.time() - t0):.1f} fps)")
if found == 0:
    print("-> Không thấy người: lùi ra xa 2-3 m, bật đèn sáng, đảm bảo camera không bị che.")
elif found < total * 0.6:
    print("-> Nhận diện chưa ổn định: thêm ánh sáng, mặc đồ khác màu nền, đứng thấy rõ từ đầu đến chân.")
else:
    print("-> Mọi thứ ổn. Vào game: Cài đặt -> Điều khiển bằng camera -> BẬT.")
cam.release()
det.close()
