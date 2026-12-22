import math
from functools import lru_cache

import pygame
from PIL import Image, ImageSequence

import config
from entities.projectile import Projectile
from entities.robot_renderer import draw_robot, make_pose


LEVEL2_MOVE_SHEET_COLUMNS = 2
LEVEL2_MOVE_SHEET_ROWS = 4
LEVEL2_ATTACK_SHEET_COLUMNS = 2
LEVEL2_ATTACK_SHEET_ROWS = 3

LEVEL4_MOVE_SHEET_COLUMNS = 2
LEVEL4_MOVE_SHEET_ROWS = 4
LEVEL4_ACTION_SHEET_COLUMNS = 2
LEVEL4_ACTION_SHEET_ROWS = 4
LEVEL5_MOVE_SHEET_COLUMNS = 2
LEVEL5_MOVE_SHEET_ROWS = 4
LEVEL5_ATTACK_SHEET_COLUMNS = 2
LEVEL5_ATTACK_SHEET_ROWS = 4
LEVEL5_ATTACK_EFFECT_SHEET_COLUMNS = 2
LEVEL5_ATTACK_EFFECT_SHEET_ROWS = 2
LEVEL5_ATTACK_DURATION = 0.96


def _normalize_level5_enemy_frame(frame):
    rgba = frame.convert("RGBA")
    alpha = rgba.getchannel("A")
    bounds = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
    if not bounds:
        return rgba

    rgba = rgba.crop(bounds)
    canvas = Image.new("RGBA", (512, 512))
    scale = min(470 / rgba.width, 470 / rgba.height)
    content = rgba.resize(
        (
            max(1, round(rgba.width * scale)),
            max(1, round(rgba.height * scale)),
        ),
        Image.Resampling.LANCZOS,
    )
    canvas.alpha_composite(content, (
        (canvas.width - content.width) // 2,
        canvas.height - content.height,
    ))
    return canvas


def _normalize_level5_attack_frame(frame):
    """Giữ toàn bộ ô sprite đánh, không crop riêng theo vùng alpha."""
    rgba = frame.convert("RGBA")
    canvas = Image.new("RGBA", (512, 512))
    scale = min(470 / rgba.width, 470 / rgba.height)
    content = rgba.resize(
        (
            max(1, round(rgba.width * scale)),
            max(1, round(rgba.height * scale)),
        ),
        Image.Resampling.LANCZOS,
    )
    canvas.alpha_composite(content, (
        (canvas.width - content.width) // 2,
        canvas.height - content.height,
    ))
    return canvas


@lru_cache(maxsize=1)
def _load_level5_enemy_sprites():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv5"

    idle_path = directory / "Quai_dung_yen.png"
    with Image.open(str(idle_path)) as idle:
        idle_frame = _normalize_level5_enemy_frame(idle)
    idle_sprite = pygame.image.frombytes(
        idle_frame.tobytes(),
        idle_frame.size,
        "RGBA",
    ).convert_alpha()

    moving_frames = []
    with Image.open(str(directory / "Quai_di_chuyen.png")) as sheet:
        frame_width = sheet.width // LEVEL5_MOVE_SHEET_COLUMNS
        frame_height = sheet.height // LEVEL5_MOVE_SHEET_ROWS
        for row in range(LEVEL5_MOVE_SHEET_ROWS):
            for column in range(LEVEL5_MOVE_SHEET_COLUMNS):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                frame = _normalize_level5_enemy_frame(frame)
                moving_frames.append(
                    pygame.image.frombytes(
                        frame.tobytes(),
                        frame.size,
                        "RGBA",
                    ).convert_alpha()
                )
    attack_frames = []
    attack_path = directory / "Quai_danh.png"
    if attack_path.exists():
        with Image.open(str(attack_path)) as sheet:
            frame_width = sheet.width // LEVEL5_ATTACK_SHEET_COLUMNS
            frame_height = sheet.height // LEVEL5_ATTACK_SHEET_ROWS
            for row in range(LEVEL5_ATTACK_SHEET_ROWS):
                for column in range(LEVEL5_ATTACK_SHEET_COLUMNS):
                    frame = sheet.crop((
                        column * frame_width,
                        row * frame_height,
                        (column + 1) * frame_width,
                        (row + 1) * frame_height,
                    ))
                    frame = _normalize_level5_attack_frame(frame)
                    attack_frames.append(
                        pygame.image.frombytes(
                            frame.tobytes(),
                            frame.size,
                            "RGBA",
                        ).convert_alpha()
                    )
    if not attack_frames:
        attack_frames = list(moving_frames) if moving_frames else [idle_sprite]
    return idle_sprite, tuple(moving_frames), tuple(attack_frames)


@lru_cache(maxsize=1)
def _load_level5_attack_effect_frames():
    path = (
        config.ASSETS_DIR
        / "images"
        / "enemies"
        / "lv5"
        / "Quai_danh_hieu_ung.png"
    )
    if not path.exists():
        return tuple()

    frames = []
    with Image.open(str(path)) as sheet:
        frame_width = sheet.width // LEVEL5_ATTACK_EFFECT_SHEET_COLUMNS
        frame_height = sheet.height // LEVEL5_ATTACK_EFFECT_SHEET_ROWS
        for row in range(LEVEL5_ATTACK_EFFECT_SHEET_ROWS):
            for column in range(LEVEL5_ATTACK_EFFECT_SHEET_COLUMNS):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                rgba = frame.convert("RGBA")
                frame_surface = pygame.image.frombytes(
                    rgba.tobytes(),
                    rgba.size,
                    "RGBA",
                ).convert_alpha()
                frames.append(frame_surface)
    return tuple(frames)


@lru_cache(maxsize=16)
def _scaled_level5_attack_effect_frame(size, facing, frame_index):
    frames = _load_level5_attack_effect_frames()
    if not frames:
        return None
    frame = frames[frame_index % len(frames)]
    width = max(1, round(size * frame.get_width() / frame.get_height()))
    scaled = pygame.transform.smoothscale(frame, (width, size))
    if facing < 0:
        scaled = pygame.transform.flip(scaled, True, False)
    return scaled


@lru_cache(maxsize=8)
def _scaled_level5_enemy_sprites(height, facing):
    idle, moving, attack = _load_level5_enemy_sprites()
    result = []
    for frame in (idle, *moving, *attack):
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        result.append(scaled)
    return (
        result[0],
        tuple(result[1:1 + len(moving)]),
        tuple(result[1 + len(moving):]),
    )


def _level5_attack_frame_index(attack_t, duration, frame_count):
    progress = 1.0 - max(0.0, attack_t) / duration
    return min(frame_count - 1, max(0, int(progress * frame_count)))


@lru_cache(maxsize=1)
def _load_level4_gif_attack_frames():
    path = (
        config.ASSETS_DIR
        / "images"
        / "enemies"
        / "lv4"
        / "Quai"
        / "Quai_danh.gif"
    )
    if not path.exists():
        return tuple(), tuple()

    frames = []
    durations = []
    with Image.open(str(path)) as animation:
        for frame in ImageSequence.Iterator(animation):
            normalized = _normalize_level4_attack_frame(frame)
            frame_surface = pygame.image.frombytes(
                normalized.tobytes(),
                normalized.size,
                "RGBA",
            ).convert_alpha()
            frames.append(frame_surface)
            durations.append(max(1, frame.info.get("duration", 170)) / 1000)
    return tuple(frames), tuple(durations)


@lru_cache(maxsize=8)
def _scaled_level4_gif_attack_frames(height, facing):
    frames, durations = _load_level4_gif_attack_frames()
    scaled_frames = []
    for frame in frames:
        frame_width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(
            frame,
            (frame_width, height),
        )
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_frames.append(scaled)
    return tuple(scaled_frames), durations


@lru_cache(maxsize=1)
def _load_level5_gif_attack_frames():
    path = (
        config.ASSETS_DIR
        / "images"
        / "enemies"
        / "lv5"
        / "Quai_danh"
        / "Quai_danh1.gif"
    )
    if not path.exists():
        return tuple()

    frames = []
    durations = []
    with Image.open(str(path)) as animation:
        for frame in ImageSequence.Iterator(animation):
            rgba = frame.convert("RGBA")
            canvas = _normalize_level5_enemy_frame(rgba)
            frame_surface = pygame.image.frombytes(
                canvas.tobytes(),
                canvas.size,
                "RGBA",
            ).convert_alpha()
            frames.append(frame_surface)
            durations.append(max(1, frame.info.get("duration", 160)) / 1000)
    return tuple(frames), tuple(durations)


@lru_cache(maxsize=8)
def _scaled_level5_gif_attack_frames(height, facing):
    frames, durations = _load_level5_gif_attack_frames()
    scaled_frames = []
    for frame in frames:
        frame_width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled_frame = pygame.transform.smoothscale(frame, (frame_width, height))
        if facing > 0:
            scaled_frame = pygame.transform.flip(scaled_frame, True, False)
        scaled_frames.append(scaled_frame)
    return tuple(scaled_frames), durations


def _level4_attack_frame_index(attack_t, duration, frame_count):
    progress = 1.0 - max(0.0, attack_t) / duration
    return min(frame_count - 1, max(0, int(progress * frame_count)))


def _level4_attack_frame(attack, idle, moving, frame_index, moving_state):
    if not attack:
        if moving_state and moving:
            return moving[int(frame_index * 7) % len(moving)]
        return idle[0] if idle else moving[0]
    frame = attack[frame_index]
    if pygame.mask.from_surface(frame).count() == 0:
        if moving_state and moving:
            return moving[int(frame_index * 7) % len(moving)]
        return idle[0] if idle else moving[0]
    return frame


def _normalize_level4_enemy_frame(frame):
    rgba = frame.convert("RGBA")
    alpha = rgba.getchannel("A")
    bounds = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
    if not bounds:
        return rgba

    rgba = rgba.crop(bounds)
    canvas = Image.new("RGBA", (512, 512))
    scale = min(470 / rgba.width, 470 / rgba.height)
    content = rgba.resize(
        (
            max(1, round(rgba.width * scale)),
            max(1, round(rgba.height * scale)),
        ),
        Image.Resampling.LANCZOS,
    )
    canvas.alpha_composite(content, (
        (canvas.width - content.width) // 2,
        canvas.height - content.height,
    ))
    return canvas


def _normalize_level4_attack_frame(frame):
    rgba = frame.convert("RGBA")
    alpha = rgba.getchannel("A")
    bounds = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
    if not bounds:
        return rgba

    rgba = rgba.crop(bounds)
    canvas = Image.new("RGBA", (512, 512))
    scale = min(470 / rgba.width, 470 / rgba.height)
    content = rgba.resize(
        (
            max(1, round(rgba.width * scale)),
            max(1, round(rgba.height * scale)),
        ),
        Image.Resampling.LANCZOS,
    )
    canvas.alpha_composite(content, (
        (canvas.width - content.width) // 2,
        canvas.height - content.height,
    ))
    return canvas


@lru_cache(maxsize=1)
def _load_level4_enemy_sprites():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv4"

    idle_path = directory / "Quai_dung_yen.png"
    if not idle_path.exists():
        idle_path = directory / "Quai-dung-yen.png"
    idle_frames = []
    with Image.open(str(idle_path)) as idle:
        frame = _normalize_level4_enemy_frame(idle)
        idle_frames.append(
            pygame.image.frombytes(
                frame.tobytes(),
                frame.size,
                "RGBA",
            ).convert_alpha()
        )

    moving_frames = []
    move_path = directory / "Quai_di_chuyen.png"
    if not move_path.exists():
        move_path = directory / "Quai-di-chuyen.png"
    with Image.open(str(move_path)) as sheet:
        frame_width = sheet.width // LEVEL4_MOVE_SHEET_COLUMNS
        frame_height = sheet.height // LEVEL4_MOVE_SHEET_ROWS
        for row in range(LEVEL4_MOVE_SHEET_ROWS):
            for column in range(LEVEL4_MOVE_SHEET_COLUMNS):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                frame = _normalize_level4_enemy_frame(frame)
                moving_frames.append(
                    pygame.image.frombytes(
                        frame.tobytes(),
                        frame.size,
                        "RGBA",
                    ).convert_alpha()
                )

    attack_frames = []
    attack_path = directory / "Quai_danh.png"
    if attack_path.exists():
        with Image.open(str(attack_path)) as sheet:
            frame_width = sheet.width // LEVEL4_ACTION_SHEET_COLUMNS
            frame_height = sheet.height // LEVEL4_ACTION_SHEET_ROWS
            for row in range(LEVEL4_ACTION_SHEET_ROWS):
                for column in range(LEVEL4_ACTION_SHEET_COLUMNS):
                    frame = sheet.crop((
                        column * frame_width,
                        row * frame_height,
                        (column + 1) * frame_width,
                        (row + 1) * frame_height,
                    ))
                    frame = _normalize_level4_attack_frame(frame)
                    attack_frames.append(
                        pygame.image.frombytes(
                            frame.tobytes(),
                            frame.size,
                            "RGBA",
                        ).convert_alpha()
                    )
    if not attack_frames:
        attack_frames = list(idle_frames)
    return (
        tuple(idle_frames),
        tuple(moving_frames),
        tuple(attack_frames),
    )


@lru_cache(maxsize=8)
def _scaled_level4_enemy_sprites(height, facing):
    idle, moving, attack = _load_level4_enemy_sprites()
    result = []
    for frame in (*idle, *moving, *attack):
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        result.append(scaled)
    idle_count = len(idle)
    moving_count = len(moving)
    return (
        tuple(result[:idle_count]),
        tuple(result[idle_count:idle_count + moving_count]),
        tuple(result[idle_count + moving_count:]),
    )





@lru_cache(maxsize=1)
def _load_quai_vat_frames():
    path = config.ASSETS_DIR / "images" / "enemies" / "Lv1" / "Quai_Vat.gif"
    frames, durations = [], []
    with Image.open(str(path)) as animation:
        for frame in ImageSequence.Iterator(animation):
            rgba = frame.convert("RGBA")
            frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
            frames.append(frame_surface.convert_alpha())
            durations.append(max(1, frame.info.get("duration", 100)) / 1000)
    return tuple(frames), tuple(durations)


@lru_cache(maxsize=8)
def _scaled_quai_vat_frames(height, facing):
    frames, durations = _load_quai_vat_frames()
    scaled_frames = []
    for frame in frames:
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_frames.append(scaled)
    return tuple(scaled_frames), durations


def _normalize_level2_sprite(frame, target_content_size, canvas_size):
    alpha = frame.getchannel("A")
    visible = alpha.point(lambda value: 255 if value > 8 else 0)
    bounds = visible.getbbox()
    if not bounds:
        return Image.new("RGBA", canvas_size)
    content = frame.crop(bounds).resize(target_content_size, Image.Resampling.LANCZOS)
    content.putalpha(content.getchannel("A").point(
        lambda value: 255 if value > 8 else 0
    ))
    canvas = Image.new("RGBA", canvas_size)
    left = (canvas.width - content.width) // 2
    top = canvas.height - content.height
    canvas.alpha_composite(content, (left, top))
    return canvas


@lru_cache(maxsize=1)
def _load_level2_enemy_sprites():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv2"
    idle_source = Image.open(str(directory / "Quai_Dung_Yen.png")).convert("RGBA")
    idle_bounds = idle_source.getchannel("A").point(
        lambda value: 255 if value > 8 else 0
    ).getbbox()
    target_content_size = (
        idle_bounds[2] - idle_bounds[0],
        idle_bounds[3] - idle_bounds[1],
    )
    idle = _normalize_level2_sprite(
        idle_source,
        target_content_size,
        idle_source.size,
    )
    idle_surface = pygame.image.frombytes(idle.tobytes(), idle.size, "RGBA").convert_alpha()

    moving_frames = []
    with Image.open(str(directory / "Quai_Chuyen_Dong.png")) as sheet:
        # Sprite sheet thực tế gồm 2 cột x 4 hàng = 8 frame.
        # (Trước đây chia 5 hàng nên ô bị thấp hơn frame thật -> cắt mất nửa thân quái.)
        columns, rows = LEVEL2_MOVE_SHEET_COLUMNS, LEVEL2_MOVE_SHEET_ROWS
        frame_width = sheet.width // columns
        frame_height = sheet.height // rows
        for row in range(rows):
            for column in range(columns):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                rgba = frame.convert("RGBA")
                normalized = _normalize_level2_sprite(
                    rgba,
                    target_content_size,
                    idle_source.size,
                )
                moving_frames.append(
                    pygame.image.frombytes(
                        normalized.tobytes(), normalized.size, "RGBA"
                    ).convert_alpha()
                )

    attack_frames = []
    with Image.open(str(directory / "Quai_Danh.png")) as sheet:
        columns, rows = LEVEL2_ATTACK_SHEET_COLUMNS, LEVEL2_ATTACK_SHEET_ROWS
        frame_width = sheet.width // columns
        frame_height = sheet.height // rows
        for row in range(rows):
            for column in range(columns):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                rgba = frame.convert("RGBA")
                normalized = _normalize_level2_sprite(
                    rgba,
                    target_content_size,
                    idle_source.size,
                )
                attack_frames.append(
                    pygame.image.frombytes(
                        normalized.tobytes(), normalized.size, "RGBA"
                    ).convert_alpha()
                )
    return idle_surface, tuple(moving_frames), tuple(attack_frames)


@lru_cache(maxsize=8)
def _scaled_level2_enemy_sprites(height, facing):
    idle, moving, attack = _load_level2_enemy_sprites()
    width = max(1, round(idle.get_width() * height / idle.get_height()))
    scaled_frames = []
    for frame in (idle, *moving, *attack):
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_frames.append(scaled)
    return (
        scaled_frames[0],
        tuple(scaled_frames[1:1 + len(moving)]),
        tuple(scaled_frames[1 + len(moving):]),
    )


class Enemy:
    """Kẻ địch thường. Chỉ số lấy từ data/enemies.json."""
    is_boss = False
    LEVEL2_SPRITE_HEIGHT = 150
    LEVEL2_ATTACK_DURATION = 0.72
    LEVEL4_ATTACK_DURATION = 0.96
    LEVEL5_ATTACK_DURATION = 0.96
    LEVEL4_MELEE_RANGE = 76
    LEVEL5_MELEE_RANGE = 76

    def __init__(self, etype, data, x, use_animated_sprite=False, level_id=1, ground_y=config.GROUND_Y):
        self.type = etype
        self.name = data["name"]
        self.max_hp = self.hp = data["hp"]
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.scale = data.get("scale", 1.0)
        self.color = tuple(data["color"])
        self.ranged = data.get("ranged", False)
        self.shoot_cd = data.get("shoot_cd", 2.0)
        self.coins = data.get("coins", 10)
        self.gems = data.get("gems", 0)
        self.x = float(x)
        self.y = ground_y
        self.ground_y = ground_y
        self.facing = -1
        self.touch_cd = 0.0
        self.shoot_t = self.shoot_cd * 0.5
        self.anim_t = 0.0
        self.attack_t = 0.0
        self.dead = False
        self.use_animated_sprite = use_animated_sprite
        self.level_id = level_id

    @property
    def rect(self):
        if self.use_animated_sprite:
            if self.level_id == 5:
                height = round(210 * self.scale)
                idle, moving, attack = _scaled_level5_enemy_sprites(height, self.facing)
                gif_frames, _ = _scaled_level5_gif_attack_frames(height, self.facing)
                if self.attack_t > 0 and gif_frames:
                    frame_index = _level5_attack_frame_index(
                        self.attack_t,
                        self.LEVEL5_ATTACK_DURATION,
                        len(gif_frames),
                    )
                    sprite = gif_frames[frame_index]
                elif getattr(self, "moving", False):
                    sprite = moving[int(self.anim_t * 7) % len(moving)]
                else:
                    sprite = idle
                return sprite.get_rect(midbottom=(round(self.x), round(self.y)))
            if self.level_id == 4:
                height = round(210 * self.scale)
                idle, moving, attack = _scaled_level4_enemy_sprites(height, self.facing)
                gif_frames, _ = _scaled_level4_gif_attack_frames(height, self.facing)
                if self.attack_t > 0 and gif_frames:
                    frame_index = _level4_attack_frame_index(
                        self.attack_t,
                        self.LEVEL4_ATTACK_DURATION,
                        len(gif_frames),
                    )
                    sprite = gif_frames[frame_index]
                elif getattr(self, "moving", False):
                    sprite = moving[int(self.anim_t * 7) % len(moving)]
                else:
                    sprite = idle[int(self.anim_t * 4) % len(idle)]
                return sprite.get_rect(midbottom=(round(self.x), round(self.y)))
            if self.type in ("scout", "gunner", "brute") and self.level_id in (2, 3):
                height = round(self.LEVEL2_SPRITE_HEIGHT * self.scale)
                idle, moving, attack = _scaled_level2_enemy_sprites(height, self.facing)
                if self.attack_t > 0:
                    sprite = attack[min(
                        len(attack) - 1,
                        int((self.LEVEL2_ATTACK_DURATION - self.attack_t)
                            / self.LEVEL2_ATTACK_DURATION * len(attack)),
                    )]
                elif getattr(self, "moving", False):
                    sprite = moving[0]
                else:
                    sprite = idle
                return sprite.get_rect(
                    midbottom=(round(self.x), round(self.y))
                )
            w, h = int(125 * self.scale), int(165 * self.scale)
            return pygame.Rect(int(self.x - w / 2), int(self.y - h), w, h)
        w, h = int(50 * self.scale), int(170 * self.scale)
        return pygame.Rect(int(self.x - w / 2), int(self.y - h), w, h)

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.dead = True

    def _draw_level5_claw(self, surface, camera_x):
        if self.attack_t <= 0:
            return

        progress = 1 - self.attack_t / self.LEVEL5_ATTACK_DURATION
        side = self.facing
        shoulder_x = round(self.x - camera_x + side * 42)
        shoulder_y = round(self.y - 112)
        sweep = math.sin(progress * math.pi)
        reach = 28 + int(sweep * 42)
        claw_x = shoulder_x + side * reach

        pygame.draw.arc(
            surface,
            (255, 70, 70),
            pygame.Rect(
                min(claw_x - 18, shoulder_x - 18),
                shoulder_y - 32,
                abs(claw_x - shoulder_x) + 36,
                64,
            ),
            0.25 if side > 0 else 3.0,
            2.9 if side > 0 else 5.95,
            6,
        )
        for offset in (-18, 0, 18):
            end_x = claw_x + side * 18
            end_y = shoulder_y + offset + int(math.sin(progress * math.pi * 2) * 6)
            pygame.draw.line(
                surface,
                (255, 130, 130),
                (shoulder_x - side * 8, shoulder_y + offset),
                (claw_x, end_y),
                5,
            )
            pygame.draw.line(
                surface,
                (255, 235, 235),
                (claw_x, end_y),
                (end_x, end_y),
                3,
            )

    def _draw_level4_claw(self, surface, camera_x):
        if self.attack_t <= 0:
            return
        progress = 1 - self.attack_t / self.LEVEL4_ATTACK_DURATION
        side = self.facing
        shoulder_x = round(self.x - camera_x + self.facing * 38)
        shoulder_y = round(self.y - 118)
        sweep = math.sin(progress * math.pi)
        reach = 18 + int(sweep * 42)

        for index, offset in enumerate((-16, 0, 16)):
            claw_x = shoulder_x + side * reach
            claw_y = shoulder_y + offset + int(math.sin(progress * math.pi * 2) * 8)
            elbow_x = shoulder_x + side * (18 + index * 4)
            elbow_y = shoulder_y + offset * 0.55
            pygame.draw.line(
                surface,
                (90, 50, 110),
                (shoulder_x, shoulder_y + offset),
                (elbow_x, elbow_y),
                8,
            )
            pygame.draw.line(
                surface,
                (210, 120, 255),
                (elbow_x, elbow_y),
                (claw_x, claw_y),
                7,
            )
            for claw_offset in (-7, 0, 7):
                tip_x = claw_x + side * 12
                tip_y = claw_y + claw_offset
                pygame.draw.line(
                    surface,
                    (255, 220, 255),
                    (claw_x - side * 4, claw_y),
                    (tip_x, tip_y),
                    3,
                )

    def shoot(self, player, projectiles):
        d = 1 if player.x > self.x else -1
        if self.level_id == 5:
            projectile_y = self.y - 105 * self.scale
            projectile_x = self.x + d * 95 * self.scale
            if self.ranged:
                projectiles.append(Projectile(
                    projectile_x,
                    projectile_y,
                    d * 430,
                    0,
                    self.damage,
                    "enemy",
                    (255, 60, 60),
                    radius=12,
                    sprite="level5_enemy",
                    sprite_width=112,
                ))
                return
        if self.level_id == 4:
            projectile_y = self.y - 105 * self.scale
            projectile_x = self.x + d * 95 * self.scale
            if self.ranged:
                projectiles.append(Projectile(
                    projectile_x,
                    projectile_y,
                    d * 430,
                    0,
                    self.damage,
                    "enemy",
                    (255, 90, 255),
                    radius=14,
                    sprite="level4_enemy",
                    sprite_width=112,
                ))
                return
        sprite = "level4_enemy" if self.level_id == 4 else ("level2_enemy" if self.level_id in (2, 3) else (
            "small_enemy" if self.use_animated_sprite else None
        ))
        projectiles.append(Projectile(self.x + d * 40 * self.scale, self.y - 100 * self.scale,
                                      d * 430, 0, self.damage, "enemy", (255, 90, 60),
                                      sprite=sprite))

    def update(self, dt, player, projectiles):
        self.anim_t += dt
        self.attack_t = max(0.0, self.attack_t - dt)
        self.touch_cd = max(0.0, self.touch_cd - dt)
        self.y = self.ground_y
        dx = player.x - self.x
        self.facing = 1 if dx > 0 else -1
        stop_dist = 380 if self.ranged else (
            self.LEVEL5_MELEE_RANGE if self.level_id == 5
            else self.LEVEL4_MELEE_RANGE if self.level_id == 4
            else 40
        )
        if abs(dx) > stop_dist:
            self.x += self.facing * self.speed * dt
            self.moving = True
        else:
            self.moving = False
            if (
                self.level_id in (2, 3, 4, 5)
                and not self.ranged
                and self.touch_cd <= 0
                and self.attack_t <= 0
            ):
                self.attack_t = (
                    self.LEVEL5_ATTACK_DURATION
                    if self.level_id == 5
                    else self.LEVEL4_ATTACK_DURATION
                    if self.level_id == 4
                    else self.LEVEL2_ATTACK_DURATION
                )
        if self.ranged and abs(dx) < 700:
            self.shoot_t -= dt
            if self.shoot_t <= 0:
                self.shoot_t = self.shoot_cd
                self.shoot(player, projectiles)

    def draw(self, surface, camera_x=0):
        if self.use_animated_sprite:
            if self.level_id == 5:
                height = round(210 * self.scale)
                idle, moving, attack = _scaled_level5_enemy_sprites(height, self.facing)
                gif_frames, _ = _scaled_level5_gif_attack_frames(height, self.facing)
                if self.attack_t > 0 and gif_frames:
                    frame_index = _level5_attack_frame_index(
                        self.attack_t,
                        self.LEVEL5_ATTACK_DURATION,
                        len(gif_frames),
                    )
                    sprite = gif_frames[frame_index]
                elif getattr(self, "moving", False):
                    sprite = moving[int(self.anim_t * 7) % len(moving)]
                else:
                    sprite = idle
                rect = sprite.get_rect(midbottom=(round(self.x - camera_x), round(self.y)))
                surface.blit(sprite, rect)
                if self.hp < self.max_hp:
                    bar = pygame.Rect(
                        rect.centerx - rect.width // 2,
                        rect.top - 12,
                        rect.width,
                        6,
                    )
                    pygame.draw.rect(surface, (40, 20, 20), bar)
                    pygame.draw.rect(
                        surface,
                        config.RED,
                        (bar.x, bar.y, int(bar.width * self.hp / self.max_hp), bar.height),
                    )
                return
            if self.level_id == 4:
                height = round(210 * self.scale)
                idle, moving, attack = _scaled_level4_enemy_sprites(height, self.facing)
                gif_frames, _ = _scaled_level4_gif_attack_frames(height, self.facing)
                if self.attack_t > 0 and gif_frames:
                    frame_index = _level4_attack_frame_index(
                        self.attack_t,
                        self.LEVEL4_ATTACK_DURATION,
                        len(gif_frames),
                    )
                    sprite = gif_frames[frame_index]
                elif getattr(self, "moving", False):
                    frame_index = int(self.anim_t * 7) % len(moving)
                    sprite = moving[frame_index]
                else:
                    frame_index = int(self.anim_t * 4) % len(idle)
                    sprite = idle[frame_index]
                rect = sprite.get_rect(midbottom=(round(self.x - camera_x), round(self.y)))
                surface.blit(sprite, rect)
                if self.hp < self.max_hp:
                    bar = pygame.Rect(
                        rect.centerx - rect.width // 2,
                        rect.top - 12,
                        rect.width,
                        6,
                    )
                    pygame.draw.rect(surface, (40, 20, 20), bar)
                    pygame.draw.rect(
                        surface,
                        config.RED,
                        (bar.x, bar.y, int(bar.width * self.hp / self.max_hp), bar.height),
                    )
                return
            if self.level_id in (2, 3):
                height = round(self.LEVEL2_SPRITE_HEIGHT * self.scale)
                idle, moving, attack = _scaled_level2_enemy_sprites(height, self.facing)
                if self.attack_t > 0:
                    frame_index = min(
                        len(attack) - 1,
                        int((self.LEVEL2_ATTACK_DURATION - self.attack_t)
                            / self.LEVEL2_ATTACK_DURATION * len(attack)),
                    )
                    sprite = attack[frame_index]
                elif getattr(self, "moving", False):
                    frame_index = int(self.anim_t * 7) % len(moving)
                    sprite = moving[frame_index]
                else:
                    sprite = idle
                rect = sprite.get_rect(
                    midbottom=(round(self.x - camera_x), round(self.y))
                )
                surface.blit(sprite, rect)
                if self.hp < self.max_hp:
                    bar = pygame.Rect(
                        self.rect.centerx - round(camera_x) - self.rect.width // 2,
                        self.rect.top - 12,
                        self.rect.width,
                        6,
                    )
                    pygame.draw.rect(surface, (40, 20, 20), bar)
                    pygame.draw.rect(
                        surface,
                        config.RED,
                        (bar.x, bar.y, int(bar.width * self.hp / self.max_hp), bar.height),
                    )
                return
            frames, durations = _scaled_quai_vat_frames(
                round(210 * self.scale), self.facing
            )
            frame_time = sum(durations)
            elapsed = self.anim_t % frame_time
            frame_index = 0
            for duration in durations:
                if elapsed < duration:
                    break
                elapsed -= duration
                frame_index += 1
            sprite = frames[frame_index]
            rect = sprite.get_rect(
                midbottom=(round(self.x - camera_x), round(self.y))
            )
            surface.blit(sprite, rect)
            if self.hp < self.max_hp:
                bar = pygame.Rect(
                    self.rect.centerx - round(camera_x) - self.rect.width // 2,
                    self.rect.top - 12,
                    self.rect.width,
                    6,
                )
                pygame.draw.rect(surface, (40, 20, 20), bar)
                pygame.draw.rect(
                    surface,
                    config.RED,
                    (bar.x, bar.y, int(bar.width * self.hp / self.max_hp), bar.height),
                )
            return

        pose = make_pose(self.anim_t, moving=getattr(self, "moving", True))
        draw_robot(surface, (self.x - camera_x, self.y - 80 * self.scale), pose, self.color,
                   scale=self.scale, facing=self.facing, visor=(255, 60, 60), accent=(255, 120, 60))
        if self.hp < self.max_hp and not self.is_boss:
            r = self.rect
            r.move_ip(-round(camera_x), 0)
            bar = pygame.Rect(r.x, r.top - 12, r.width, 6)
            pygame.draw.rect(surface, (40, 20, 20), bar)
            pygame.draw.rect(surface, config.RED, (bar.x, bar.y, int(bar.width * self.hp / self.max_hp), 6))