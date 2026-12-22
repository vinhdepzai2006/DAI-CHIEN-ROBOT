"""Giao diện khi đang chơi: máu, kỹ năng, đợt địch, trùm."""
import pygame

import config
from tracking.hand_gestures import GESTURE_LABELS
from ui.draw_utils import draw_bar, draw_coin, draw_panel, draw_text, draw_wrapped

SKILL_KEYS = ("K", "L")
FORM_SKILL_KEYS = ("U", "I", "O")


def draw_player_hud(surface, player, weapon_name, level_name, wave_text, coins_earned, pose_status=None):
    draw_panel(surface, (16, 14, 360, 100))
    draw_text(surface, player.char.name, 22, config.WHITE, (30, 20), bold=True)
    draw_bar(surface, (30, 52, 330, 20), player.hp / player.max_hp, config.RED)
    draw_text(surface, f"{int(player.hp)}/{player.max_hp}", 15, config.WHITE, (195, 62), "center")
    draw_text(surface, f"Vũ khí: {weapon_name}", 16, config.GRAY, (30, 82))

    skill_top = 126
    if player.char.id == "ax07":
        for i, skill in enumerate(player.form_skills):
            if not skill:
                continue
            r = pygame.Rect(16 + i * 142, skill_top, 136, 34)
            active = player.special_attack_animation == skill["animation"]
            draw_panel(surface, r, border=config.ORANGE if active else config.CYAN)
            draw_text(surface, f"[{FORM_SKILL_KEYS[i]}] {skill['name']}", 15,
                      config.WHITE, r.center, "center")
        skill_top += 42

    for i, skill in enumerate(player.char.skills):
        r = pygame.Rect(16 + i * 142, skill_top, 136, 34)
        draw_panel(surface, r, border=skill.color)
        draw_text(surface, f"[{SKILL_KEYS[i]}] {skill.name}", 16, config.WHITE, r.center, "center")
    draw_text(surface, f"{level_name}", 24, config.WHITE, (config.WIDTH // 2, 18), "midtop", True)
    draw_text(surface, wave_text, 20, config.CYAN, (config.WIDTH // 2, 50), "midtop")
    draw_coin(surface, (config.WIDTH - 130, 30), 11)
    draw_text(surface, f"+{coins_earned}", 24, config.WHITE, (config.WIDTH - 110, 30), "midleft", True)


def draw_boss_bar(surface, boss):
    rect = pygame.Rect(config.WIDTH // 2 - 300, 84, 600, 18)
    draw_bar(surface, rect, boss.hp / boss.max_hp, (230, 50, 70))
    draw_text(surface, boss.name, 16, config.WHITE, (rect.centerx, rect.bottom + 2), "midtop", True)


# Bảng cử chỉ hiển thị trong khung camera: (tên cử chỉ, mô tả)
GESTURE_HELP = (
    ("attack", "Giơ ngón cái: tấn công"),
    ("move_right", "Chỉ ngón trỏ: đi phải"),
    ("move_left", "Trỏ + giữa: đi trái"),
    ("form_skill1", "Hai ngón trỏ đối nhau: chiêu 1"),
    ("form_skill2", "Hai chữ V đối nhau: chiêu 2"),
    ("form_skill3", "Hai tay tạo vòng tròn: chiêu 3"),
    ("shield", "Khép một tay: bật khiên"),
    ("heal", "Hai tay chụm cái và trỏ: hồi máu"),
    ("transform", "Hai tay ghép tam giác: đổi dạng"),
    ("jump", "Giơ hai ngón cái: nhảy + đánh"),
)


def pose_panel_height(width, legend=True):
    ph = int(width * 3 / 4)
    return 30 + ph + 34 + 24 + (len(GESTURE_HELP) * 16 + 30 if legend else 0)


def draw_shop_camera(surface, pose, mode):
    """Giữ khung camera ngoài các nút mua và thông tin sản phẩm."""
    muted = (164, 190, 213)
    if mode == 0:
        draw_text(surface, "[C]  Hiện camera", 15, muted, (715, 43), "center")
        return

    status = pose.status
    color = (80, 220, 255)
    if status.startswith(("Lỗi", "Không đọc")):
        label, color = "Camera không khả dụng", (255, 157, 120)
    elif status.startswith("Chưa thấy tay"):
        label = "Camera · Chưa thấy tay"
    elif status == "Đang theo dõi":
        label = "Camera · Đang theo dõi"
    else:
        label = "Đang kết nối camera"

    small = mode == 1
    rect = pygame.Rect(564, 10, 88, 66) if small else pygame.Rect(16, 105, 148, 111)
    preview = pose.get_preview()
    if preview:
        image = pygame.image.frombuffer(*preview, "RGB")
        surface.blit(pygame.transform.smoothscale(image, rect.size), rect)
    else:
        pygame.draw.rect(surface, (10, 23, 39), rect)
        draw_text(surface, "CAM", 14, muted, rect.center, "center", True)
    pygame.draw.rect(surface, color, rect, 1)
    x = 668 if small else 620
    draw_text(surface, label, 17, color, (x, 30), "midleft", True)
    hint = "[C]  Phóng to" if small else "[C]  Ẩn camera"
    draw_text(surface, hint, 15, muted, (x, 55), "midleft")


def draw_pose_panel(surface, pose, width=256, right=None, top=70, legend=True):
    """Khung camera: ảnh có vẽ khung xương bàn tay, trạng thái/lỗi, cử chỉ đang nhận diện.
    width = None -> chỉ hiện 1 dòng trạng thái."""
    right = right if right is not None else config.WIDTH - 16
    status = pose.status
    ok = status == "Đang theo dõi"
    color = config.GREEN if ok else (config.RED if status.startswith("Lỗi") else config.ORANGE)
    if width is None:
        if legend or not ok:
            draw_text(surface, status[:70], 15, color, (right, top), "topright")
        return
    pw, ph = width, int(width * 3 / 4)
    x = right - pw
    show_legend = legend and width >= 256
    panel = pygame.Rect(x - 8, top, pw + 16, pose_panel_height(width, show_legend))
    draw_panel(surface, panel, border=color)
    draw_text(surface, "CAMERA - CỬ CHỈ TAY", 16, config.WHITE, (x, top + 6), bold=True)
    img_pos = (x, top + 30)
    preview = pose.get_preview()
    if preview:
        data, size = preview
        img = pygame.image.frombuffer(data, size, "RGB")
        if size != (pw, ph):
            img = pygame.transform.smoothscale(img, (pw, ph))
        surface.blit(img, img_pos)
    else:
        pygame.draw.rect(surface, (10, 16, 30), (*img_pos, pw, ph))
        draw_text(surface, "Chưa có hình", 18, config.GRAY, (img_pos[0] + pw // 2, img_pos[1] + ph // 2), "center")
    pygame.draw.rect(surface, color, (*img_pos, pw, ph), 2)
    y = draw_wrapped(surface, status, 15, color, (x, img_pos[1] + ph + 6), pw)
    state = pose.get_state()
    active = state.get("gesture") if state else None
    labels = dict(GESTURE_LABELS)
    shield = state and state.get("shield")
    label = labels.get(active, "")
    if shield and active != "shield":
        label = f"{label} + khiên" if label else "Bật khiên"
    draw_text(surface, f"Cử chỉ: {label or '-'}", 17, config.ORANGE if label else config.GRAY,
              (x, img_pos[1] + ph + 40), bold=True)
    if show_legend:
        ly = img_pos[1] + ph + 64
        for name, text in GESTURE_HELP:
            highlighted = name == active or (name == "shield" and shield)
            draw_text(surface, text, 13, config.ORANGE if highlighted else config.GRAY, (x, ly))
            ly += 16
        draw_text(surface, "C: đổi cỡ khung camera", 13, config.GRAY, (x, panel.bottom - 20))
