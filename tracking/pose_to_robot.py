"""Ánh xạ khung xương người -> bộ khớp robot + nhận diện hành động.

Hành động (có thể chỉnh ngưỡng ở đầu file):
  - Bước sang trái/phải khỏi tâm khung hình  -> robot di chuyển
  - Nhảy lên (hông cao hơn mức đứng)          -> robot nhảy
  - Dang thẳng tay ra ngang                    -> tấn công
  - Hai tay giơ cao quá đầu                    -> kỹ năng 1
  - Hai tay chụm trước ngực                    -> kỹ năng 2
"""
import math

MOVE_DEADZONE = 0.07     # độ lệch (tỉ lệ bề rộng khung hình) trước khi bắt đầu đi
MOVE_FULL = 0.20         # độ lệch để đi hết tốc độ
JUMP_THRESHOLD = 0.06    # hông phải nhích lên bao nhiêu (tỉ lệ chiều cao khung) để tính là nhảy
ATTACK_REACH = 1.15      # tay duỗi ngang / chiều dài thân
VIS_MIN = 0.4

JOINT_MAP = {
    "head": "nose",
    "l_elbow": "l_elbow", "l_hand": "l_wrist",
    "r_elbow": "r_elbow", "r_hand": "r_wrist",
    "l_knee": "l_knee", "l_foot": "l_ankle",
    "r_knee": "r_knee", "r_foot": "r_ankle",
}


class PoseToRobot:
    def __init__(self, default_pose, robot_torso=72):
        self.default = default_pose
        self.torso = robot_torso
        self.base_x = None
        self.base_y = None

    def recalibrate(self):
        """Lấy vị trí đứng hiện tại làm gốc (tâm di chuyển và độ cao khi đứng)."""
        self.base_x = None
        self.base_y = None

    def map(self, lm, w, h):
        def mid(a, b):
            return ((lm[a][0] + lm[b][0]) / 2, (lm[a][1] + lm[b][1]) / 2)

        hip = mid("l_hip", "r_hip")
        sh = mid("l_shoulder", "r_shoulder")
        torso = max(math.hypot(sh[0] - hip[0], sh[1] - hip[1]), 1.0)
        k = self.torso / torso

        def rel(p):
            return ((p[0] - hip[0]) * k, (p[1] - hip[1]) * k)

        joints = {"neck": rel(sh)}
        for robot_name, mp_name in JOINT_MAP.items():
            x, y, vis = lm[mp_name]
            joints[robot_name] = rel((x, y)) if vis >= VIS_MIN else self.default[robot_name]

        # --- hành động ---
        hx = hip[0] / w
        if self.base_x is None:
            self.base_x = hx
        dx = hx - self.base_x
        move_x = 0.0
        if abs(dx) > MOVE_DEADZONE:
            move_x = min(1.0, (abs(dx) - MOVE_DEADZONE) / (MOVE_FULL - MOVE_DEADZONE))
            move_x *= 1 if dx > 0 else -1

        hy = hip[1] / h
        if self.base_y is None:
            self.base_y = hy
        jump = hy < self.base_y - JUMP_THRESHOLD
        if not jump:
            self.base_y += (hy - self.base_y) * 0.03

        def reach(wr, shd):
            if lm[wr][2] < 0.5 or lm[shd][2] < 0.5:
                return 0.0
            return abs(lm[wr][0] - lm[shd][0]) / torso

        attack = max(reach("l_wrist", "l_shoulder"), reach("r_wrist", "r_shoulder")) > ATTACK_REACH

        both_vis = lm["l_wrist"][2] > 0.5 and lm["r_wrist"][2] > 0.5
        nose_y = lm["nose"][1]
        skill1 = both_vis and lm["l_wrist"][1] < nose_y and lm["r_wrist"][1] < nose_y
        wrist_gap = math.hypot(lm["l_wrist"][0] - lm["r_wrist"][0], lm["l_wrist"][1] - lm["r_wrist"][1]) / torso
        chest_zone = sh[1] < lm["l_wrist"][1] < hip[1] and sh[1] < lm["r_wrist"][1] < hip[1]
        skill2 = both_vis and wrist_gap < 0.4 and chest_zone

        return {"joints": joints, "move_x": move_x, "jump": jump,
                "attack": attack, "skill1": skill1, "skill2": skill2}
