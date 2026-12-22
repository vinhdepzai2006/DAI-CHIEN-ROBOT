"""Nhận diện CỬ CHỈ TAY từ 21 điểm khớp bàn tay của MediaPipe Hands.

File này chỉ chứa logic thuần (không cần camera) nên dễ chỉnh và dễ test.
Toạ độ đầu vào là pixel (x, y) của khung hình ĐÃ LẬT GƯƠNG.

Bảng cử chỉ:
  attack     Ảnh 1  Ngón cái giơ lên, 4 ngón còn lại nắm   -> bắn / đấm thường
  move_right Nắm tay, chỉ duỗi ngón trỏ                     -> đi phải
  move_left  Nắm tay, chỉ duỗi ngón trỏ và giữa              -> đi trái
  right      Ảnh 2  Giơ thêm ngón cái khi đi phải            -> vừa đánh vừa đi phải
  left       Ảnh 3  Giơ ngón cái và ngón giữa                -> vừa đánh vừa đi trái
  Hai tay: trỏ vào nhau (chiêu 1), hai chữ V đối diện (chiêu 2),
  vòng tròn (chiêu 3), tam giác (đổi dạng), hai ngón cái (nhảy đánh),
  hai tay chụm cái và trỏ (hồi máu). Khép một tay để bật khiên độc lập.

Muốn đổi độ nhạy: sửa các hằng số ngay bên dưới.
"""
import math

# ---- ngưỡng (đã đo trên 7 ảnh mẫu) ----
# Tỉ lệ  |cổ tay -> đầu ngón| / |cổ tay -> khớp giữa ngón|
CURLED_MAX = 0.90        # < ngưỡng này: ngón co lại (nắm)
STRAIGHT_MIN = 1.28      # >= ngưỡng này: ngón duỗi thẳng; ở giữa = cong nhẹ
THUMB_OUT_MIN = 1.25     # |đầu ngón cái -> gốc ngón út| / cỡ bàn tay: ngón cái dang ra
PINCH_MAX = 0.40         # |đầu ngón cái -> đầu ngón trỏ| / cỡ bàn tay: chụm lại
C_SHAPE = (0.50, 1.10)   # khoảng cách ngón cái - ngón trỏ cho chữ "C"
TRIANGLE_MAX = 0.90      # 2 tay: khoảng cách đầu ngón (so với cỡ bàn tay) để tính là ghép tam giác

GESTURE_LABELS = {
    "attack": "Tấn công",
    "move_right": "Đi phải",
    "move_left": "Đi trái",
    "right": "Đánh + đi phải",
    "left": "Đánh + đi trái",
    "form_skill1": "Chiêu 1",
    "form_skill2": "Chiêu 2",
    "form_skill3": "Chiêu 3",
    "shield": "Bật khiên",
    "heal": "Hồi máu",
    "transform": "Đổi dạng",
    "jump": "Nhảy + đánh",
}

# (tên ngón, khớp giữa PIP, đầu ngón TIP)
_FINGERS = (("index", 6, 8), ("middle", 10, 12), ("ring", 14, 16), ("pinky", 18, 20))


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def hand_size(p):
    """Cỡ bàn tay = khoảng cách cổ tay -> gốc ngón giữa (dùng để chuẩn hoá khoảng cách)."""
    return max(_dist(p[0], p[9]), 1.0)


def finger_states(p):
    """Trả về {'index': 'curled'|'bent'|'straight', ...}."""
    out = {}
    for name, pip, tip in _FINGERS:
        ratio = _dist(p[0], p[tip]) / max(_dist(p[0], p[pip]), 1.0)
        out[name] = "curled" if ratio < CURLED_MAX else ("straight" if ratio >= STRAIGHT_MIN else "bent")
    return out


def classify_hand(p):
    """Phân loại 1 bàn tay (21 điểm) -> tên cử chỉ hoặc None."""
    size = hand_size(p)
    f = finger_states(p)
    thumb_index = _dist(p[4], p[8]) / size
    thumb_out = _dist(p[4], p[17]) / size >= THUMB_OUT_MIN
    straight = [k for k, v in f.items() if v == "straight"]

    if not thumb_out and all(v == "curled" for v in f.values()):
        return "shield"
    if len(straight) == 4 and _finger_tip_spread(p) <= 0.26:
        return "shield"
    if thumb_index < PINCH_MAX:
        return "heal"
    if all(v == "bent" for v in f.values()) and C_SHAPE[0] <= thumb_index <= C_SHAPE[1]:
        return "jump"
    if thumb_out and all(v == "curled" for v in f.values()):
        return "attack"
    if f["ring"] == f["pinky"] == "curled":
        if f["index"] == "straight" and f["middle"] == "curled":
            return "right" if thumb_out else "move_right"
        if f["middle"] == "straight":
            if thumb_out:
                return "left"
            if f["index"] == "straight":
                return "move_left"
    return None


def _is_open(p):
    return len([v for v in finger_states(p).values() if v == "straight"]) >= 3


def _finger_tip_spread(p):
    tips = [p[index] for index in (8, 12, 16, 20)]
    return sum(_dist(tips[index], tips[index + 1]) for index in range(3)) / (
        3 * hand_size(p)
    )


def is_triangle(a, b):
    """Hai bàn tay mở, đầu ngón trỏ chạm nhau ở đỉnh và đầu ngón cái chạm nhau ở đáy."""
    if not (_is_open(a) and _is_open(b)):
        return False
    size = (hand_size(a) + hand_size(b)) / 2
    center_distance = _dist(_palm_center(a), _palm_center(b)) / size
    return (center_distance >= 1.0
            and _dist(a[8], b[8]) / size < TRIANGLE_MAX
            and _dist(a[4], b[4]) / size < TRIANGLE_MAX)


def _palm_center(hand):
    return tuple(
        sum(hand[index][axis] for index in (0, 5, 9, 13, 17)) / 5
        for axis in (0, 1)
    )


def _inward_fingers(hand, direction):
    """Đếm ngón duỗi về phía tay đối diện, không tính ngón cái."""
    size = hand_size(hand)
    states = finger_states(hand)
    if states["ring"] == "straight" or states["pinky"] == "straight":
        return 0

    def points_in(tip):
        base = hand[tip - 3]
        dx = direction * (hand[tip][0] - base[0])
        return dx > 0.48 * size and dx > 0.7 * abs(hand[tip][1] - base[1])

    if not points_in(8):
        return 0
    if points_in(12):
        return 2
    return 1 if states["middle"] != "straight" else 0


def _classify_pair(a, b):
    left, right = sorted((a, b), key=lambda p: _palm_center(p)[0])
    size = (hand_size(left) + hand_size(right)) / 2
    index_gap = _dist(left[8], right[8]) / size
    thumb_gap = _dist(left[4], right[4]) / size

    # A round arch has nearly horizontal fingers at the top. A triangle
    # has straight fingers sloping upwards toward the meeting point.
    if index_gap < 0.65 and thumb_gap < 0.65 and all(
        (p[4][1] - p[8][1]) > 0.45 * size for p in (left, right)
    ):
        if all(abs(p[8][1] - p[6][1]) < 0.32 * hand_size(p) for p in (left, right)):
            return "form_skill3"
    if is_triangle(left, right):
        return "transform"

    thumbs_up = all(p[4][1] < p[2][1] - 0.15 * hand_size(p) for p in (left, right))
    if thumbs_up and index_gap < 1.6 and thumb_gap > 0.9:
        count = _inward_fingers(left, 1)
        if count and count == _inward_fingers(right, -1):
            return f"form_skill{count}"

    poses = {classify_hand(left), classify_hand(right)}
    if poses == {"attack"} or poses == {"attack", "jump"}:
        return "jump"
    if poses == {"heal"}:
        return "heal"
    return None


def classify_controls(hands):
    """Trả về lệnh chính và trạng thái khiên độc lập, không phụ thuộc thứ tự tay."""
    if len(hands) >= 2:
        pair = _classify_pair(*hands[:2])
        if pair:
            return pair, False
    poses = [classify_hand(hand) for hand in hands]
    shield = "shield" in poses
    if len(poses) == 1 or shield:
        for pose in poses:
            if pose in ("attack", "move_left", "move_right", "left", "right"):
                return pose, shield
    return None, shield


def classify(hands):
    gesture, shield = classify_controls(hands)
    return gesture or ("shield" if shield else None)


class GestureFilter:
    """Chống nhiễu: một cử chỉ phải ổn định `confirm` khung liên tiếp mới được tính,
    và phải mất hẳn `release` khung liên tiếp mới được coi là đã bỏ tay xuống."""

    def __init__(self, confirm=3, release=5):
        self.confirm, self.release = confirm, release
        self.current = None
        self._cand, self._cand_n = None, 0

    def reset(self):
        self.current = None
        self._cand, self._cand_n = None, 0

    def update(self, raw):
        if raw == self.current:
            self._cand, self._cand_n = None, 0
            return self.current
        if raw == self._cand:
            self._cand_n += 1
        else:
            self._cand, self._cand_n = raw, 1
        need = self.release if raw is None else self.confirm
        if self._cand_n >= need:
            self.current = raw
            self._cand, self._cand_n = None, 0
        return self.current
