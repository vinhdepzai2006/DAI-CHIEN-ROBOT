"""Vẽ robot từ bộ khớp (joints). Dùng chung cho người chơi, kẻ địch, menu và pose tracking."""
import json
import math
from functools import lru_cache

import pygame

import config

AX07_GATLING_ANCHOR = (308, 596)
AX07_SWORD_ANIMATIONS = {
    "run": 0,
    "jump": 1,
}
AX07_SLASH_FRAMES = tuple(f"AX07_BaoKiem/BaoKiem/robot/{i}.png" for i in range(1, 6))
AX07_SPECIAL_ANIMATIONS = {
    "bao_kiem": ("AX07_BaoKiem", "BaoKiem"),
    "thien_quang": ("AX07_Thien_Quang", "AX07"),
    "loi_kiem": ("AX07_LoiKiem", "LoiKiem"),
    "rong_uon_luon": ("AX07_Rong_Uon_Luon", "UonLuong"),
    "cau_plasma": ("AX07_CauPlasma", "CauPlasma"),
}
AX07_SPECIAL_FRAME_SIZE = (1680, 608)
AX07_DRAGON_LAUNCH_FRAME = 6
AX07_DRAGON_IMPACT_FRAME = 31


def _ax07_special_root(animation):
    folder_name, animation_name = AX07_SPECIAL_ANIMATIONS[animation]
    return config.ASSETS_DIR / "images" / "robots" / "ax07" / folder_name / animation_name


@lru_cache(maxsize=5)
def _load_ax07_special_metadata(animation):
    with open(_ax07_special_root(animation) / "animation.json", encoding="utf-8") as file:
        return json.load(file)


def ax07_special_animation_duration(animation):
    metadata = _load_ax07_special_metadata(animation)
    if "frames" in metadata:
        return sum(frame["ms"] for frame in metadata["frames"]) / 1000
    return sum(metadata["frame_ms"]) / 1000


def ax07_special_animation_frame(animation, elapsed):
    metadata = _load_ax07_special_metadata(animation)
    frame_ms = (
        [frame["ms"] for frame in metadata["frames"]]
        if "frames" in metadata
        else metadata["frame_ms"]
    )
    elapsed_ms = max(0.0, elapsed * 1000)
    for frame_index, duration_ms in enumerate(frame_ms):
        if elapsed_ms < duration_ms:
            return frame_index
        elapsed_ms -= duration_ms
    return len(frame_ms) - 1


def ax07_special_animation_effect_frame(animation):
    metadata = _load_ax07_special_metadata(animation)
    if "frames" in metadata:
        for index, frame in enumerate(metadata["frames"]):
            if any(
                layer["file"].startswith(("rong/", "sang/", "qua_cau/"))
                for layer in frame.get("layers", ())
            ):
                return index
        return 0
    for key in ("song", "tia"):
        frames = metadata.get(key, ())
        if frames:
            return next(
                (index for index, frame in enumerate(frames) if frame >= 0),
                len(frames),
            )
    set_frames = metadata.get("set", ())
    if set_frames:
        return next(
            (
                index for index, effects in enumerate(set_frames)
                if any(frame >= 0 for frame in effects)
            ),
            len(set_frames),
        )
    return 0


def ax07_special_animation_effect_delay(animation):
    metadata = _load_ax07_special_metadata(animation)
    frame_index = ax07_special_animation_effect_frame(animation)
    if "frames" in metadata:
        return sum(frame["ms"] for frame in metadata["frames"][:frame_index]) / 1000
    return sum(metadata["frame_ms"][:frame_index]) / 1000


@lru_cache(maxsize=80)
def _scaled_ax07_special_frame(animation, frame_index, height, facing):
    metadata = _load_ax07_special_metadata(animation)
    path = _ax07_special_root(animation) / "full" / f"{frame_index:02d}.png"
    frame = pygame.image.load(str(path)).convert_alpha()
    return _scale_ax07_authored_frame(frame, metadata["anchor"], height, facing)


def _scale_ax07_authored_frame(frame, anchor, height, facing):
    width = max(1, round(frame.get_width() * height / frame.get_height()))
    sprite = pygame.transform.smoothscale(frame, (width, height))
    anchor_x = round(anchor[0] * width / frame.get_width())
    anchor_y = round(anchor[1] * height / frame.get_height())
    if facing < 0:
        sprite = pygame.transform.flip(sprite, True, False)
        anchor_x = width - anchor_x
    return sprite, anchor_x, anchor_y


@lru_cache(maxsize=96)
def _scaled_ax07_skill_layer(path, scale, facing, size=None, alpha=1):
    image = pygame.image.load(str(path)).convert_alpha()
    w, h = size or image.get_size()
    sprite = pygame.transform.smoothscale(
        image, (max(1, round(w * scale)), max(1, round(h * scale))),
    )
    if facing < 0:
        sprite = pygame.transform.flip(sprite, True, False)
    if alpha < 1:
        sprite.set_alpha(round(255 * alpha))
    return sprite


def _draw_ax07_ranged_sword(surface, animation, frame_index, bottom_center, height, facing, reach):
    data = _load_ax07_special_metadata(animation)
    root = _ax07_special_root(animation)
    anchor_x, anchor_y = data["anchor"]
    width, source_height = AX07_SPECIAL_FRAME_SIZE
    scale = height / source_height

    def blit(filename, x, y, size=None, alpha=1):
        sprite = _scaled_ax07_skill_layer(root / filename, scale, facing, size, alpha)
        left = round(bottom_center[0] + facing * (x - anchor_x) * scale)
        if facing < 0:
            left -= sprite.get_width()
        surface.blit(sprite, (left, round(bottom_center[1] + (y - anchor_y) * scale)))

    # Giữ nguyên kích thước robot và hiệu ứng, chỉ tăng quãng đường theo tầm chiêu.
    if animation == "loi_kiem":
        blit(f"robot/{data['robot'][frame_index]}.png", 0, 0)
        first, last = data["x"][0], data["x"][-1]
        offset = data["fx_anchor"][0]
        end = anchor_x + reach / scale - offset
        for x, effect in zip(data["x"], data["set"][frame_index]):
            if effect >= 0:
                center = first + (x - first) * (end - first) / (last - first)
                blit(f"set/{effect}.png", center - offset, 0)
        return

    frame = data["frames"][frame_index]
    blit(f"robot/{frame['robot']}.png", 0, 0)
    # Rồng bay từ lúc rời kiếm tới lúc lóe sáng. Giữ vụ nổ tại điểm cuối.
    progress = (frame_index - AX07_DRAGON_LAUNCH_FRAME) / (
        AX07_DRAGON_IMPACT_FRAME - AX07_DRAGON_LAUNCH_FRAME
    )
    shift = max(0, min(1, progress)) * (anchor_x + reach / scale - width)
    for layer in frame["layers"]:
        blit(layer["file"], layer["x"] + shift, layer["y"],
             (layer["w"], layer["h"]), layer["alpha"])


def draw_ax07_special_sprite(surface, animation, frame_index, bottom_center, height, facing=1, reach=None):
    """Draw a weapon-set frame aligned to its authored foot anchor."""
    height = max(1, round(height))
    if reach and animation in ("loi_kiem", "rong_uon_luon"):
        _draw_ax07_ranged_sword(
            surface, animation, frame_index, bottom_center, height, facing, reach,
        )
        return True
    sprite, anchor_x, anchor_y = _scaled_ax07_special_frame(
        animation, frame_index, height, -1 if facing < 0 else 1,
    )
    rect = sprite.get_rect(
        topleft=(round(bottom_center[0]) - anchor_x, round(bottom_center[1]) - anchor_y)
    )
    surface.blit(sprite, rect)
    return True


@lru_cache(maxsize=8)
def _load_character_sprite(character_id, filename):
    path = config.ASSETS_DIR / "images" / "robots" / character_id / filename
    if not path.is_file():
        return None
    return pygame.image.load(str(path)).convert_alpha()


@lru_cache(maxsize=32)
def _scaled_character_sprite(character_id, filename, height, facing):
    sprite = _load_character_sprite(character_id, filename)
    if sprite is None:
        return None
    mask_rects = pygame.mask.from_surface(sprite).get_bounding_rects()
    if mask_rects:
        left = min(rect.left for rect in mask_rects)
        top = min(rect.top for rect in mask_rects)
        right = max(rect.right for rect in mask_rects)
        bottom = max(rect.bottom for rect in mask_rects)
        content = sprite.subsurface(
            pygame.Rect(left, top, right - left, bottom - top)
        ).copy()
    else:
        content = sprite
    width = max(1, round(content.get_width() * height / content.get_height()))
    scaled = pygame.transform.smoothscale(content, (width, height))
    return pygame.transform.flip(scaled, True, False) if facing < 0 else scaled


def draw_character_sprite(surface, character_id, filename, bottom_center, height, facing=1):
    """Draw a cached transparent character sprite, preserving its aspect ratio."""
    height = max(1, round(height))
    sprite = _scaled_character_sprite(character_id, filename, height, -1 if facing < 0 else 1)
    if sprite is None:
        return False
    rect = sprite.get_rect(midbottom=(round(bottom_center[0]), round(bottom_center[1])))
    surface.blit(sprite, rect)
    return True


@lru_cache(maxsize=3)
def _load_ax07_sword_frames(action):
    if action == "attack":
        return tuple(_load_character_sprite("ax07", path) for path in AX07_SLASH_FRAMES)
    column = AX07_SWORD_ANIMATIONS[action]
    path = config.ASSETS_DIR / "images" / "robots" / "ax07" / "Chay_Nhay_Kiem.png"
    sheet = pygame.image.load(str(path)).convert_alpha()
    frame_width = sheet.get_width() // 3
    frame_height = sheet.get_height() // 4
    return tuple(
        sheet.subsurface(pygame.Rect(
            column * frame_width, row * frame_height, frame_width, frame_height,
        )).copy()
        for row in range(4)
    )


@lru_cache(maxsize=48)
def _scaled_ax07_sword_frame(action, frame_index, height, facing):
    frame = _load_ax07_sword_frames(action)[frame_index]
    if action == "attack":
        # Keep the shared canvas so the feet stay planted as the blade moves.
        sprite = pygame.transform.smoothscale_by(frame, height / 574)
        return pygame.transform.flip(sprite, True, False) if facing < 0 else sprite
    mask_rects = pygame.mask.from_surface(frame).get_bounding_rects()
    if mask_rects:
        left = min(rect.left for rect in mask_rects)
        top = min(rect.top for rect in mask_rects)
        right = max(rect.right for rect in mask_rects)
        bottom = max(rect.bottom for rect in mask_rects)
        frame = frame.subsurface(
            pygame.Rect(left, top, right - left, bottom - top)
        ).copy()
    width = max(1, round(frame.get_width() * height / frame.get_height()))
    sprite = pygame.transform.smoothscale(frame, (width, height))
    return pygame.transform.flip(sprite, True, False) if facing < 0 else sprite


def draw_ax07_sword_sprite(surface, action, frame_index, bottom_center, height, facing=1):
    """Draw a frame from the AX-07 sword-form movement and attack sheet."""
    height = max(1, round(height))
    sprite = _scaled_ax07_sword_frame(
        action, frame_index, height, -1 if facing < 0 else 1,
    )
    rect = sprite.get_rect(midbottom=(round(bottom_center[0]), round(bottom_center[1])))
    if action == "attack":
        # Idle body center and ground on the original 768 x 608 canvas.
        rect.x += facing * round((384 - 310) * height / 574)
        rect.y += round((608 - 598) * height / 574)
    surface.blit(sprite, rect)
    return True


@lru_cache(maxsize=4)
def _load_ax07_gatling_frames(action):
    root = config.ASSETS_DIR / "images" / "robots" / "ax07"
    if action == "fire":
        directory = root / "Robot_Gatling_8_frame" / "Robot_Gatling" / "frames"
        filenames = (f"fire_{index:02d}.png" for index in range(8))
    else:
        directory = root / "Gatling_20_PNG" / "Gatling" / action
        frame_count = 4 if action == "jump" else 8
        filenames = (f"{index:02d}.png" for index in range(frame_count))
    return tuple(
        pygame.image.load(str(directory / filename)).convert_alpha()
        for filename in filenames
    )


@lru_cache(maxsize=64)
def _scaled_ax07_gatling_frame(action, frame_index, height, facing):
    frames = _load_ax07_gatling_frames(action)
    frame = frames[frame_index % len(frames)]
    width = max(1, round(frame.get_width() * height / frame.get_height()))
    sprite = pygame.transform.smoothscale(frame, (width, height))
    anchor_x = round(AX07_GATLING_ANCHOR[0] * width / frame.get_width())
    anchor_y = round(AX07_GATLING_ANCHOR[1] * height / frame.get_height())
    if facing < 0:
        sprite = pygame.transform.flip(sprite, True, False)
        anchor_x = width - anchor_x
    return sprite, anchor_x, anchor_y


def draw_ax07_gatling_sprite(surface, action, frame_index, bottom_center, height, facing=1):
    """Draw a cached AX-07 Gatling action frame at its authored foot anchor."""
    height = max(1, round(height))
    sprite, anchor_x, anchor_y = _scaled_ax07_gatling_frame(
        action, frame_index, height, -1 if facing < 0 else 1,
    )
    rect = sprite.get_rect(
        topleft=(round(bottom_center[0]) - anchor_x, round(bottom_center[1]) - anchor_y)
    )
    surface.blit(sprite, rect)
    return True


def make_pose(t=0.0, moving=False, airborne=False, attack=False):
    """Tạo tư thế robot khi điều khiển bằng bàn phím (không dùng camera)."""
    j = {k: [v[0], v[1]] for k, v in config.IDLE_POSE.items()}
    if airborne:
        for k in ("l_knee", "r_knee"):
            j[k][1] -= 14
        for k in ("l_foot", "r_foot"):
            j[k][1] -= 26
        j["l_hand"][1] -= 20
        j["r_hand"][1] -= 20
    elif moving:
        s = math.sin(t * 12)
        for side, sign in (("l", 1), ("r", -1)):
            j[f"{side}_foot"][0] += sign * s * 24
            j[f"{side}_knee"][0] += sign * s * 12
            j[f"{side}_hand"][0] -= sign * s * 14
            j[f"{side}_elbow"][0] -= sign * s * 8
    else:
        j["head"][1] += math.sin(t * 3) * 2
        j["neck"][1] += math.sin(t * 3) * 1
    if attack:
        j["r_hand"] = [66, -70]
        j["r_elbow"] = [38, -62]
    return {k: (v[0], v[1]) for k, v in j.items()}


def draw_robot(surface, hip, joints, color, scale=1.0, facing=1,
               visor=(0, 230, 255), accent=(255, 190, 60)):
    """Vẽ robot. hip = tọa độ hông trên màn hình. Trả về dict vị trí tay/đầu."""
    hx, hy = hip

    def P(name):
        jx, jy = joints[name]
        return (hx + jx * facing * scale, hy + jy * scale)

    neck, head = P("neck"), P("head")
    so = 17 * scale * facing
    sh_l = (neck[0] - so, neck[1] + 6 * scale)
    sh_r = (neck[0] + so, neck[1] + 6 * scale)
    po = 11 * scale * facing
    hip_l, hip_r = (hx - po, hy), (hx + po, hy)
    dark = tuple(max(0, int(c * 0.55)) for c in color)
    w = max(4, int(15 * scale))

    def limb(p0, p1, p2, col):
        pygame.draw.lines(surface, col, False, [p0, p1, p2], w)
        pygame.draw.circle(surface, col, (int(p1[0]), int(p1[1])), max(3, int(w * 0.6)))
        pygame.draw.circle(surface, accent, (int(p2[0]), int(p2[1])), max(3, int(w * 0.55)))

    limb(hip_l, P("l_knee"), P("l_foot"), dark)
    limb(sh_l, P("l_elbow"), P("l_hand"), dark)

    pygame.draw.polygon(surface, color, [sh_l, sh_r, hip_r, hip_l])
    pygame.draw.polygon(surface, dark, [sh_l, sh_r, hip_r, hip_l], 2)
    chest = pygame.Rect(0, 0, int(20 * scale), int(20 * scale))
    chest.center = (int(neck[0]), int(neck[1] + 28 * scale))
    pygame.draw.rect(surface, accent, chest, border_radius=4)

    pygame.draw.line(surface, dark, neck, head, max(4, int(10 * scale)))
    hr = pygame.Rect(0, 0, int(38 * scale), int(34 * scale))
    hr.center = (int(head[0]), int(head[1]))
    pygame.draw.rect(surface, color, hr, border_radius=8)
    pygame.draw.rect(surface, dark, hr, 2, border_radius=8)
    vr = pygame.Rect(0, 0, int(28 * scale), int(10 * scale))
    vr.center = (int(head[0] + 4 * facing * scale), int(head[1] - 2 * scale))
    pygame.draw.rect(surface, visor, vr, border_radius=4)
    pygame.draw.line(surface, accent, (head[0] - 6 * facing * scale, head[1] - 17 * scale),
                     (head[0] - 12 * facing * scale, head[1] - 30 * scale), max(2, int(3 * scale)))

    limb(hip_r, P("r_knee"), P("r_foot"), color)
    limb(sh_r, P("r_elbow"), P("r_hand"), color)
    return {"r_hand": P("r_hand"), "l_hand": P("l_hand"), "head": head}
