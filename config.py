"""Hằng số toàn game. Muốn đổi kích thước cửa sổ, FPS, trọng lực... sửa ở đây."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"
SAVE_DIR = DATA_DIR / "saves"
SAVE_PATH = SAVE_DIR / "save.json"

TITLE = "Đại Chiến Robot - Bảo Vệ Trái Đất"
WIDTH, HEIGHT = 1280, 720
FPS = 60
GROUND_Y = HEIGHT - 110          # tọa độ mặt đất

# --- vật lý / nhân vật ---
GRAVITY = 2400
JUMP_SPEED = 900

# --- camera / pose tracking ---
CAMERA_INDEX = 0

# --- màu ---
CYAN = (0, 200, 255)
ORANGE = (255, 150, 30)
WHITE = (240, 245, 255)
GRAY = (110, 120, 140)
RED = (230, 60, 60)
GREEN = (60, 220, 120)
DARK = (8, 16, 36)

# --- bộ xương robot (đơn vị pixel, gốc tại hông, +x = sang phải, +y = xuống) ---
ROBOT_TORSO = 72                 # chiều dài thân: hông -> cổ
IDLE_POSE = {
    "neck": (0, -72), "head": (0, -105),
    "l_elbow": (-32, -48), "l_hand": (-38, -22),
    "r_elbow": (32, -48), "r_hand": (38, -22),
    "l_knee": (-16, 35), "l_foot": (-18, 80),
    "r_knee": (16, 35), "r_foot": (18, 80),
}
