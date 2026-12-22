import math
from functools import lru_cache

import pygame
from PIL import Image, ImageSequence

import config


@lru_cache(maxsize=1)
def _load_small_enemy_shot_frames():
    path = config.ASSETS_DIR / "images" / "enemies" / "Lv1" / "Dan_Quai_Nho.png"
    frames = []
    with Image.open(str(path)) as sheet:
        frame_width, frame_height = sheet.width // 4, sheet.height // 2
        for row in range(2):
            for column in range(4):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                alpha = frame.getchannel("A")
                visible = alpha.point(lambda value: 255 if value > 8 else 0)
                bounds = visible.getbbox()
                if bounds:
                    frame = frame.crop(bounds)
                rgba = frame.convert("RGBA")
                frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
                frames.append(frame_surface.convert_alpha())
    return tuple(frames)


@lru_cache(maxsize=1)
def _load_level2_enemy_shot_frames():
    path = config.ASSETS_DIR / "images" / "enemies" / "lv2" / "Dan_Quai.png"
    frames = []
    with Image.open(str(path)) as sheet:
        frame_width, frame_height = sheet.width // 2, sheet.height // 2
        for row in range(2):
            for column in range(2):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                alpha = frame.getchannel("A")
                visible = alpha.point(lambda value: 255 if value > 8 else 0)
                bounds = visible.getbbox()
                if bounds:
                    frame = frame.crop(bounds)
                rgba = frame.convert("RGBA")
                frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
                frames.append(frame_surface.convert_alpha())
    return tuple(frames)


@lru_cache(maxsize=1)
def _load_level4_enemy_shot_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv4"
    candidates = (
        directory / "Quái_dan.png",
        directory / "Quai_dan.png",
        directory / "Quai-dan.png",
        directory / "Quai-ban-dan.png",
    )
    path = next((candidate for candidate in candidates if candidate.exists()), None)
    if path is None:
        fallback = config.ASSETS_DIR / "images" / "enemies" / "lv4" / "Quai_dung_yen.png"
        if not fallback.exists():
            fallback = config.ASSETS_DIR / "images" / "enemies" / "lv4" / "Quai-dung-yen.png"
        with Image.open(str(fallback)) as image:
            rgba = image.convert("RGBA")
            frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
            frame = frame_surface.convert_alpha()
        return tuple(frame for _ in range(6))
    frames = []
    with Image.open(str(path)) as sheet:
        frame_width, frame_height = sheet.width // 3, sheet.height // 2
        for row in range(2):
            for column in range(3):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                alpha = frame.getchannel("A")
                visible = alpha.point(lambda value: 255 if value > 8 else 0)
                bounds = visible.getbbox()
                if bounds:
                    frame = frame.crop(bounds)
                rgba = frame.convert("RGBA")
                frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
                frames.append(frame_surface.convert_alpha())
    return tuple(frames)


@lru_cache(maxsize=1)
def _load_level5_enemy_shot_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv5"
    gif_path = directory / "Dan" / "Quai_dan.gif"
    sheet_path = directory / "Quai_dan.png"

    frames = []
    if gif_path.exists():
        with Image.open(str(gif_path)) as animation:
            for frame in ImageSequence.Iterator(animation):
                rgba = frame.convert("RGBA")
                alpha = rgba.getchannel("A")
                bounds = alpha.point(
                    lambda value: 255 if value > 8 else 0
                ).getbbox()
                if bounds:
                    rgba = rgba.crop(bounds)
                canvas = Image.new("RGBA", (512, 256))
                scale = min(470 / rgba.width, 220 / rgba.height)
                content = rgba.resize(
                    (
                        max(1, round(rgba.width * scale)),
                        max(1, round(rgba.height * scale)),
                    ),
                    Image.Resampling.LANCZOS,
                )
                canvas.alpha_composite(content, (
                    (canvas.width - content.width) // 2,
                    (canvas.height - content.height) // 2,
                ))
                frames.append(
                    pygame.image.frombytes(
                        canvas.tobytes(),
                        canvas.size,
                        "RGBA",
                    ).convert_alpha()
                )
        if frames:
            return tuple(frames)

    if sheet_path.exists():
        with Image.open(str(sheet_path)) as sheet:
            frame_width, frame_height = sheet.width // 3, sheet.height // 2
            for row in range(2):
                for column in range(3):
                    rgba = sheet.crop((
                        column * frame_width,
                        row * frame_height,
                        (column + 1) * frame_width,
                        (row + 1) * frame_height,
                    )).convert("RGBA")
                    bounds = rgba.getchannel("A").point(
                        lambda value: 255 if value > 8 else 0
                    ).getbbox()
                    if bounds:
                        rgba = rgba.crop(bounds)
                    canvas = Image.new("RGBA", (512, 256))
                    scale = min(470 / rgba.width, 220 / rgba.height)
                    content = rgba.resize(
                        (
                            max(1, round(rgba.width * scale)),
                            max(1, round(rgba.height * scale)),
                        ),
                        Image.Resampling.LANCZOS,
                    )
                    canvas.alpha_composite(content, (
                        (canvas.width - content.width) // 2,
                        (canvas.height - content.height) // 2,
                    ))
                    frames.append(
                        pygame.image.frombytes(
                            canvas.tobytes(),
                            canvas.size,
                            "RGBA",
                        ).convert_alpha()
                    )
        if frames:
            return tuple(frames)

    fallback = directory / "Quai_dung_yen.png"
    with Image.open(str(fallback)) as image:
        rgba = image.convert("RGBA")
        frame = pygame.image.frombytes(
            rgba.tobytes(),
            rgba.size,
            "RGBA",
        ).convert_alpha()
    return tuple(frame for _ in range(4))


@lru_cache(maxsize=1)
def _load_boss_shot():
    path = config.ASSETS_DIR / "images" / "enemies" / "Lv1" / "Dan_Boss.png"
    with Image.open(str(path)) as image:
        alpha = image.getchannel("A")
        visible = alpha.point(lambda value: 255 if value > 8 else 0)
        bounds = visible.getbbox()
        if bounds:
            image = image.crop(bounds)
        rgba = image.convert("RGBA")
        frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
    return frame_surface.convert_alpha()


@lru_cache(maxsize=1)
def _load_boss_drill_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv2" / "mui_khoan_xoay_6_frame"
    frames = []
    for index in range(1, 7):
        with Image.open(str(directory / f"mui_khoan_xoay_{index:02d}.png")) as image:
            rgba = image.convert("RGBA")
            frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
            frames.append(frame_surface.convert_alpha())
    return tuple(frames)


@lru_cache(maxsize=1)
def _load_level4_boss_shot_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv4"
    candidates = (
        directory / "Boss_dan.png",
        directory / "Boss-dan.png",
        directory / "Boss-ban-dan.png",
    )
    path = next((candidate for candidate in candidates if candidate.exists()), None)
    if path is None:
        fallback = directory / "Quai_dung_yen.png"
        with Image.open(str(fallback)) as image:
            rgba = image.convert("RGBA")
            frame = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
        return tuple(frame for _ in range(6))
    with Image.open(str(path)) as image:
        rgba = image.convert("RGBA")
        frame = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
    return tuple(frame for _ in range(6))


@lru_cache(maxsize=1)
def _load_ax07_gatling_bullet():
    path = (
        config.ASSETS_DIR / "images" / "robots" / "ax07"
        / "Gatling_6_vien" / "Dan6" / "dan.png"
    )
    return pygame.image.load(str(path)).convert_alpha()


@lru_cache(maxsize=64)
def _projectile_sprite(kind, width, frame_index, rotation):
    if kind == "ax07_gatling_bullet":
        frame = _load_ax07_gatling_bullet()
        forward_angle = 0
    elif kind == "small_enemy":
        frame = _load_small_enemy_shot_frames()[frame_index]
        forward_angle = 180
    elif kind == "level2_enemy":
        frame = _load_level2_enemy_shot_frames()[frame_index]
        forward_angle = 180
    elif kind == "level4_enemy":
        frame = _load_level4_enemy_shot_frames()[frame_index]
        forward_angle = 180
    elif kind == "level5_enemy":
        frame = _load_level5_enemy_shot_frames()[frame_index]
        forward_angle = 0
    elif kind == "boss_drill":
        frame = _load_boss_drill_frames()[frame_index]
        forward_angle = 180
    elif kind == "level4_boss":
        frame = _load_level4_boss_shot_frames()[frame_index]
        forward_angle = 180
    else:
        frame = _load_boss_shot()
        forward_angle = -45
    height = max(1, round(frame.get_height() * width / frame.get_width()))
    scaled = pygame.transform.smoothscale(frame, (width, height))
    return pygame.transform.rotate(scaled, forward_angle - rotation)


class Projectile:
    def __init__(
        self, x, y, vx, vy, damage, owner, color=(0, 220, 255), radius=7,
        life=2.5, sprite=None, sprite_width=None, delay=0.0, follow_target=None,
        follow_facing=1, follow_offset=(0.0, 0.0),
    ):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.damage, self.owner, self.color = damage, owner, color
        self.radius, self.life = radius, life
        self.sprite = sprite
        self.sprite_width = sprite_width
        self.delay = max(0.0, delay)
        self.follow_target = follow_target if self.delay > 0 else None
        self.follow_facing = follow_facing
        self.follow_offset = follow_offset
        self.anim_t = 0.0

    def update(self, dt):
        if self.delay > 0:
            if self.follow_target is not None:
                self.x = (
                    self.follow_target.x
                    + self.follow_facing * self.follow_offset[0]
                )
                self.y = self.follow_target.y + self.follow_offset[1]
            waiting = min(self.delay, dt)
            self.delay -= waiting
            dt -= waiting
            if self.delay <= 0:
                self.follow_target = None
            if dt <= 0:
                return
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        self.anim_t += dt

    @property
    def active(self):
        return self.delay <= 0

    @property
    def alive(self):
        return self.life > 0 and -60 < self.y < config.HEIGHT

    @property
    def rect(self):
        r = self.radius
        if self.sprite_width:
            width = self.sprite_width
            if self.sprite == "level5_enemy":
                frame = _load_level5_enemy_shot_frames()[0]
                height = max(
                    1,
                    round(width * frame.get_height() / frame.get_width()),
                )
            else:
                height = max(1, round(width * 96 / 256))
            return pygame.Rect(
                int(self.x - width / 2),
                int(self.y - height / 2),
                width,
                height,
            )
        return pygame.Rect(int(self.x - r), int(self.y - r), r * 2, r * 2)

    def draw(self, surface, camera_x=0):
        if self.delay > 0:
            return
        screen_x = int(self.x - camera_x)
        if self.sprite:
            if self.sprite == "small_enemy":
                frame_index = int(self.anim_t / 0.08) % 8
            elif self.sprite == "ax07_gatling_bullet":
                frame_index = 0
            elif self.sprite == "level2_enemy":
                frame_index = int(self.anim_t / 0.08) % 4
            elif self.sprite == "level4_enemy":
                frame_index = int(self.anim_t / 0.08) % 6
            elif self.sprite == "level5_enemy":
                frame_index = int(self.anim_t / 0.08) % len(
                    _load_level5_enemy_shot_frames()
                )
            elif self.sprite == "boss_drill":
                frame_index = int(self.anim_t / 0.08) % 6
            elif self.sprite == "level4_boss":
                frame_index = int(self.anim_t / 0.08) % 6
            else:
                frame_index = 0
            direction = round(math.degrees(math.atan2(self.vy, self.vx)))
            image = _projectile_sprite(
                self.sprite,
                self.sprite_width or (
                    48 if self.sprite == "ax07_gatling_bullet"
                    else 88 if self.sprite in ("small_enemy", "level2_enemy") else 112
                ),
                frame_index, direction,
            )
            surface.blit(image, image.get_rect(center=(screen_x, round(self.y))))
            return
        pygame.draw.circle(surface, self.color, (screen_x, int(self.y)), self.radius)
        pygame.draw.circle(surface, (255, 255, 255), (screen_x, int(self.y)), max(2, self.radius // 2))
