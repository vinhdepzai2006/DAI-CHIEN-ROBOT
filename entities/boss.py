from functools import lru_cache

import pygame
from PIL import Image, ImageSequence

import config
from entities.enemy import Enemy
from entities.projectile import Projectile


@lru_cache(maxsize=1)
def _load_boss_frames():
    path = config.ASSETS_DIR / "images" / "enemies" / "Lv1" / "Boss.gif"
    frames, durations = [], []
    with Image.open(str(path)) as animation:
        for frame in ImageSequence.Iterator(animation):
            rgba = frame.convert("RGBA")
            frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
            frames.append(frame_surface.convert_alpha())
            durations.append(max(1, frame.info.get("duration", 100)) / 1000)
    return tuple(frames), tuple(durations)


@lru_cache(maxsize=1)
def _load_level2_boss_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv2"
    movement = []
    attack = []
    drill = []

    for index in range(1, 7):
        with Image.open(str(
            directory / "boss_man2_di_chuyen_6_frame" / f"boss_di_chuyen_{index:02d}.png"
        )) as image:
            rgba = image.convert("RGBA")
            movement.append(
                pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
            )
        with Image.open(str(
            directory / "boss_man2_ban_mui_khoan" / f"boss_ban_khoan_{index:02d}.png"
        )) as image:
            rgba = image.convert("RGBA")
            attack.append(
                pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
            )
        with Image.open(str(
            directory / "mui_khoan_xoay_6_frame" / f"mui_khoan_xoay_{index:02d}.png"
        )) as image:
            rgba = image.convert("RGBA")
            drill.append(
                pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
            )

    return tuple(movement), tuple(attack), tuple(drill)


@lru_cache(maxsize=1)
def _load_level2_stomp_frames():
    path = config.ASSETS_DIR / "images" / "enemies" / "lv2" / "Giam_Cham_Boss.png"
    frames = []
    with Image.open(str(path)) as sheet:
        frame_width, frame_height = sheet.width // 2, sheet.height // 3
        for row in range(3):
            for column in range(2):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                rgba = frame.convert("RGBA")
                frames.append(
                    pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
                )
    return tuple(frames)


@lru_cache(maxsize=1)
def _load_level2_stomp_effect():
    path = config.ASSETS_DIR / "images" / "enemies" / "lv2" / "Chieu_Cuoi.png"
    with Image.open(str(path)) as image:
        rgba = image.convert("RGBA")
        frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
    return frame_surface.convert_alpha()


@lru_cache(maxsize=1)
def _load_level3_boss_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv3" / "Boss _Di_Chuyen"
    frames = []
    for index in range(1, 9):
        with Image.open(str(directory / f"boss_man3_di_{index:02d}.png")) as image:
            rgba = image.convert("RGBA")
            frames.append(
                pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
            )
    return tuple(frames)


@lru_cache(maxsize=1)
def _load_level3_laser_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv3" / "boss_man3_chieu_laser_xanh"
    attack_frames = []
    beam_frames = []
    for index in range(1, 7):
        with Image.open(str(directory / f"boss_laser_{index:02d}.png")) as image:
            rgba = image.convert("RGBA")
            attack_frames.append(
                pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
            )
    for index in range(1, 5):
        with Image.open(str(directory / f"tia_laser_xanh_{index:02d}.png")) as image:
            rgba = image.convert("RGBA")
            beam_frames.append(
                pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
            )
    return tuple(attack_frames), tuple(beam_frames)


def _normalize_level4_boss_frame(frame):
    rgba = frame.convert("RGBA")
    bounds = rgba.getchannel("A").point(
        lambda value: 255 if value > 8 else 0
    ).getbbox()
    if bounds:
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
def _load_level4_ultimate_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv4"
    ultimate = []
    ultimate_path = directory / "Boss_chieu_cuoi.png"
    if ultimate_path.exists():
        with Image.open(str(ultimate_path)) as sheet:
            frame_width = sheet.width
            frame_height = sheet.height // 3
            for row in range(3):
                frame = _normalize_level4_boss_frame(sheet.crop((
                    0,
                    row * frame_height,
                    frame_width,
                    (row + 1) * frame_height,
                )))
                ultimate.append(
                    pygame.image.frombytes(
                        frame.tobytes(),
                        frame.size,
                        "RGBA",
                    ).convert_alpha()
                )
    return tuple(ultimate)


@lru_cache(maxsize=1)
def _load_level4_laser_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv4"
    frames = []
    laser_path = directory / "Boss_lare.png"
    if laser_path.exists():
        with Image.open(str(laser_path)) as sheet:
            frame_width = sheet.width
            frame_height = sheet.height // 3
            for row in range(3):
                frame = sheet.crop((
                    0,
                    row * frame_height,
                    frame_width,
                    (row + 1) * frame_height,
                ))
                rgba = frame.convert("RGBA")
                frames.append(
                    pygame.image.frombytes(
                        rgba.tobytes(),
                        rgba.size,
                        "RGBA",
                    ).convert_alpha()
                )
    return tuple(frames)


def _normalize_level5_boss_frame(frame):
    rgba = frame.convert("RGBA")
    bounds = rgba.getchannel("A").point(
        lambda value: 255 if value > 8 else 0
    ).getbbox()
    if bounds:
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
def _load_level5_boss_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv5"
    with Image.open(str(directory / "Boss_dung.png")) as image:
        idle = pygame.image.frombytes(
            _normalize_level5_boss_frame(image).tobytes(),
            (512, 512),
            "RGBA",
        ).convert_alpha()

    movement = []
    with Image.open(str(directory / "Boss_di_chuyen.png")) as sheet:
        frame_width = sheet.width // 2
        frame_height = sheet.height // 4
        for row in range(4):
            for column in range(2):
                frame = _normalize_level5_boss_frame(sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                )))
                movement.append(
                    pygame.image.frombytes(
                        frame.tobytes(),
                        frame.size,
                        "RGBA",
                    ).convert_alpha()
                )
    return idle, tuple(movement)


@lru_cache(maxsize=8)
def _scaled_level5_boss_frames(height, facing):
    idle, movement = _load_level5_boss_frames()
    scaled = []
    for frame in (idle, *movement):
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        surface = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            surface = pygame.transform.flip(surface, True, False)
        scaled.append(surface)
    return scaled[0], tuple(scaled[1:])


@lru_cache(maxsize=1)
def _load_level4_boss_frames():
    directory = config.ASSETS_DIR / "images" / "enemies" / "lv4"

    fallback_path = directory / "Quai_dung_yen.png"
    if not fallback_path.exists():
        fallback_path = directory / "Quai-dung-yen.png"
    with Image.open(str(fallback_path)) as fallback_idle:
        fallback_idle_frame = _normalize_level4_boss_frame(fallback_idle)
    fallback_idle = tuple(
        pygame.image.frombytes(
            fallback_idle_frame.tobytes(),
            fallback_idle_frame.size,
            "RGBA",
        ).convert_alpha()
        for _ in range(9)
    )

    fallback_movement_path = directory / "Quai_di_chuyen.png"
    if not fallback_movement_path.exists():
        fallback_movement_path = directory / "Quai-di-chuyen.png"
    with Image.open(str(fallback_movement_path)) as sheet:
        frame_width = sheet.width // 2
        frame_height = sheet.height // 4
        fallback_movement = []
        for row in range(4):
            for column in range(2):
                frame = _normalize_level4_boss_frame(sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                )))
                fallback_movement.append(
                    pygame.image.frombytes(
                        frame.tobytes(),
                        frame.size,
                        "RGBA",
                    ).convert_alpha()
                )

    boss_idle_path = directory / "Boss_dung_yen.png"
    if not boss_idle_path.exists():
        boss_idle_path = directory / "Boss-dung-yen.png"
    if not boss_idle_path.exists():
        return (
            fallback_idle,
            tuple(fallback_movement),
            tuple(fallback_movement),
            tuple(fallback_movement[:2]),
        )

    idle = []
    with Image.open(str(boss_idle_path)) as idle_image:
        frame = _normalize_level4_boss_frame(idle_image)
        idle.append(
            pygame.image.frombytes(
                frame.tobytes(),
                frame.size,
                "RGBA",
            ).convert_alpha()
        )

    movement = []
    boss_movement_path = directory / "Boss_di_chuyen.png"
    if not boss_movement_path.exists():
        boss_movement_path = directory / "Boss-di-chuyen.png"
    with Image.open(str(boss_movement_path)) as sheet:
        frame_width = sheet.width // 2
        frame_height = sheet.height // 4
        for row in range(4):
            for column in range(2):
                frame = sheet.crop((
                    column * frame_width,
                    row * frame_height,
                    (column + 1) * frame_width,
                    (row + 1) * frame_height,
                ))
                frame = _normalize_level4_boss_frame(frame)
                movement.append(
                    pygame.image.frombytes(
                        frame.convert("RGBA").tobytes(),
                        frame.size,
                        "RGBA",
                    ).convert_alpha()
                )

    attack = list(movement)
    ultimate = list(_load_level4_ultimate_frames()) or list(movement[:2])
    return tuple(idle), tuple(movement), tuple(attack), tuple(ultimate)


@lru_cache(maxsize=8)
def _scaled_boss_frames(height, facing):
    frames, durations = _load_boss_frames()
    scaled_frames = []
    for frame in frames:
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_frames.append(scaled)
    return tuple(scaled_frames), durations


@lru_cache(maxsize=8)
def _scaled_level2_boss_frames(height, facing):
    movement, attack, drill = _load_level2_boss_frames()
    scaled_movement = []
    scaled_attack = []
    scaled_drill = []

    for frame in movement:
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_movement.append(scaled)

    for frame in attack:
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_attack.append(scaled)

    for frame in drill:
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_drill.append(scaled)

    return tuple(scaled_movement), tuple(scaled_attack), tuple(scaled_drill)


@lru_cache(maxsize=8)
def _scaled_level2_stomp_frames(height, facing):
    frames = []
    for frame in _load_level2_stomp_frames():
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing > 0:
            scaled = pygame.transform.flip(scaled, True, False)
        frames.append(scaled)
    return tuple(frames)


@lru_cache(maxsize=8)
def _scaled_level2_stomp_effect(width):
    frame = _load_level2_stomp_effect()
    height = max(1, round(frame.get_height() * width / frame.get_width()))
    return pygame.transform.smoothscale(frame, (width, height))


@lru_cache(maxsize=8)
def _scaled_level4_boss_frames(height, facing):
    idle, movement, attack, ultimate = _load_level4_boss_frames()
    scaled = []
    for frame_group in (idle, movement, attack, ultimate):
        group = []
        for frame in frame_group:
            width = max(1, round(frame.get_width() * height / frame.get_height()))
            image = pygame.transform.smoothscale(frame, (width, height))
            if facing > 0:
                image = pygame.transform.flip(image, True, False)
            group.append(image)
        scaled.append(tuple(group))
    return tuple(scaled)


def _ground_level3_frame(frame, height, facing):
    width = round(frame.get_width() * height / frame.get_height())
    scaled = pygame.transform.smoothscale(frame, (width, height))
    if facing > 0:
        scaled = pygame.transform.flip(scaled, True, False)
    # Keep the original scale and horizontal anchor, remove padding below the feet.
    bottom = scaled.get_bounding_rect(min_alpha=100).bottom
    return scaled.subsurface((0, 0, width, bottom))


@lru_cache(maxsize=8)
def _scaled_level3_boss_frames(height, facing):
    return tuple(_ground_level3_frame(f, height, facing) for f in _load_level3_boss_frames())


@lru_cache(maxsize=8)
def _scaled_level3_laser_frames(height, facing):
    attack_frames, beam_frames = _load_level3_laser_frames()
    scaled_attack = [_ground_level3_frame(f, height, facing) for f in attack_frames]
    scaled_beams = []
    for frame in beam_frames:
        scaled = pygame.transform.smoothscale(frame, (config.WIDTH + 120, 96))
        if facing < 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_beams.append(scaled)
    return tuple(scaled_attack), tuple(scaled_beams)


@lru_cache(maxsize=1)
def _load_laser_charge_frames():
    path = config.ASSETS_DIR / "images" / "enemies" / "Lv1" / "Loi_Chieu_Cuoi.png"
    frames = []
    with Image.open(str(path)) as sheet:
        frame_width, frame_height = sheet.width // 4, sheet.height // 3
        for row in range(3):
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
def _load_laser_windup_frames():
    path = config.ASSETS_DIR / "images" / "enemies" / "Lv1" / "Chuoi_cuoi_01.png"
    frames = []
    with Image.open(str(path)) as sheet:
        frame_width = sheet.width // 4
        for column in range(4):
            frame = sheet.crop((
                column * frame_width,
                0,
                (column + 1) * frame_width,
                sheet.height,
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
def _load_laser_full_beam():
    path = config.ASSETS_DIR / "images" / "enemies" / "Lv1" / "Chieu_cuoi_02.png"
    with Image.open(str(path)) as image:
        rgba = image.convert("RGBA")
        frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
    return frame_surface.convert_alpha()


@lru_cache(maxsize=1)
def _load_level5_ultimate_frames():
    path = (
        config.ASSETS_DIR
        / "images"
        / "enemies"
        / "lv5"
        / "Chieu_cuoi_boss.png"
    )
    if not path.exists():
        return tuple()

    frames = []
    with Image.open(str(path)) as sheet:
        frame_width = sheet.width
        frame_height = sheet.height // 3
        for row in range(3):
            frame = sheet.crop((
                0,
                row * frame_height,
                frame_width,
                (row + 1) * frame_height,
            ))
            rgba = frame.convert("RGBA")
            frame_surface = pygame.image.frombytes(
                rgba.tobytes(),
                rgba.size,
                "RGBA",
            )
            frames.append(frame_surface.convert_alpha())
    return tuple(frames)


@lru_cache(maxsize=8)
def _scaled_laser_charge_frames(height):
    frames = _load_laser_charge_frames()
    scaled_frames = []
    for frame in frames:
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        scaled_frames.append(pygame.transform.smoothscale(frame, (width, height)))
    return tuple(scaled_frames)


@lru_cache(maxsize=8)
def _scaled_laser_windup_frames(width, height, facing):
    scaled_frames = []
    for frame in _load_laser_windup_frames():
        scaled = pygame.transform.smoothscale(frame, (width, height))
        if facing < 0:
            scaled = pygame.transform.flip(scaled, True, False)
        scaled_frames.append(scaled)
    return tuple(scaled_frames)


@lru_cache(maxsize=8)
def _scaled_laser_full_beam(width, facing):
    frame = _load_laser_full_beam()
    height = max(1, round(width * frame.get_height() / frame.get_width()))
    scaled = pygame.transform.smoothscale(frame, (width, height))
    if facing < 0:
        scaled = pygame.transform.flip(scaled, True, False)
    return scaled


@lru_cache(maxsize=16)
def _scaled_level5_ultimate_frame(frame_index, width, height, facing):
    frames = _load_level5_ultimate_frames()
    if not frames:
        return None
    frame = frames[frame_index % len(frames)]
    scaled = pygame.transform.smoothscale(frame, (width, height))
    if facing < 0:
        scaled = pygame.transform.flip(scaled, True, False)
    return scaled


class Boss(Enemy):
    """Trùm: bắn 3 tia tỏa, dưới 50% máu thì nổi giận (nhanh và bắn dồn dập hơn)."""
    is_boss = True
    LASER_CHARGE_CORE_SCALE = 0.34
    LASER_WINDUP_MUZZLE_RATIO = 0.19
    LASER_FULL_MUZZLE_RATIO = 0.11
    LASER_CHARGE_DURATION = 0.96
    LASER_WINDUP_DURATION = 0.48
    LASER_FIRE_DURATION = 1.2
    LASER_RECOVERY_DURATION = 0.35
    LEVEL2_BOSS_HEIGHT = 230
    LEVEL2_BOSS_SCALE_REFERENCE = 1.8
    LEVEL2_BOSS_WIDTH_RATIO = 1.48
    LEVEL2_ATTACK_DURATION = 0.72
    LEVEL2_DRILL_WIDTH = 180
    LEVEL2_MUZZLE_OFFSET = 145
    LEVEL2_MUZZLE_Y = 110
    LEVEL2_DRILL_SPEED = 300
    LEVEL2_STOMP_DURATION = 1.2
    LEVEL2_STOMP_COOLDOWN = 4.5
    LEVEL2_STOMP_RANGE = 360

    def __init__(self, etype, data, x, use_animated_sprite=False, level_id=1, ground_y=config.GROUND_Y):
        super().__init__(etype, data, x, use_animated_sprite, level_id, ground_y)
        self.enraged = False
        self.laser_enabled = etype == "boss_guardian" or level_id in (4, 5)
        self.laser_phase = "idle"
        self.laser_phase_t = 0.0
        self.laser_facing = -1
        self.laser_50_triggered = False
        self.laser_25_triggered = False
        self.laser_pending = False
        self.attack_t = 0.0
        self.stomp_t = self.LEVEL2_STOMP_COOLDOWN
        self.stomp_phase_t = 0.0
        self.stomp_hit = False

    @property
    def rect(self):
        if self.level_id == 5:
            height = round(240 * self.scale)
            idle, movement = _scaled_level5_boss_frames(height, self.facing)
            sprite = movement[int(self.anim_t * 7) % len(movement)] if getattr(self, "moving", False) else idle
            return sprite.get_rect(midbottom=(round(self.x), round(self.y)))
        if self.level_id == 4:
            height = round(190 * self.scale)
            return pygame.Rect(
                round(self.x - height * 0.9),
                round(self.y - height),
                round(height * 1.8),
                height,
            )
        if self.level_id == 2:
            height = round(
                self.LEVEL2_BOSS_HEIGHT * self.scale / self.LEVEL2_BOSS_SCALE_REFERENCE
            )
            width = round(height * self.LEVEL2_BOSS_WIDTH_RATIO)
            return pygame.Rect(
                round(self.x - width / 2),
                round(self.y - height),
                width,
                height,
            )
        height = round(240 * self.scale)
        width = round(height * 512 / 356)
        return pygame.Rect(
            round(self.x - width / 2),
            round(self.y - height),
            width,
            height,
        )

    @property
    def chest_position(self):
        return self.x, self.y - self.rect.height * 0.52

    @staticmethod
    def _laser_image_rect(image, chest_position, camera_x, facing, muzzle_ratio):
        screen_chest_x = chest_position[0] - camera_x
        width = image.get_width()
        if facing > 0:
            left = round(screen_chest_x - width * muzzle_ratio)
        else:
            left = round(screen_chest_x - width + width * muzzle_ratio)
        return image.get_rect(midleft=(left, round(chest_position[1])))

    def _start_laser(self, player):
        self.laser_phase = "charge"
        self.laser_phase_t = 0.0
        self.laser_facing = 1 if player.x > self.x else -1
        self.shoot_t = self.shoot_cd

    def _check_laser_thresholds(self, player):
        if not self.laser_enabled:
            return
        if self.hp <= self.max_hp * 0.5 and not self.laser_50_triggered:
            self.laser_50_triggered = True
            if self.laser_phase == "idle":
                self._start_laser(player)
            else:
                self.laser_pending = True
        if self.hp <= self.max_hp * 0.25 and not self.laser_25_triggered:
            self.laser_25_triggered = True
            if self.laser_phase == "idle":
                self._start_laser(player)
            else:
                self.laser_pending = True

    def _advance_laser(self, dt):
        durations = {
            "charge": self.LASER_CHARGE_DURATION,
            "windup": self.LASER_WINDUP_DURATION,
            "fire": self.LASER_FIRE_DURATION,
            "recover": self.LASER_RECOVERY_DURATION,
        }
        phases = ("charge", "windup", "fire", "recover")
        while dt > 0 and self.laser_phase != "idle":
            remaining = durations[self.laser_phase] - self.laser_phase_t
            if dt < remaining:
                self.laser_phase_t += dt
                return
            dt -= remaining
            self.laser_phase_t = 0.0
            phase_index = phases.index(self.laser_phase)
            self.laser_phase = phases[phase_index + 1] if phase_index + 1 < len(phases) else "idle"

    def update(self, dt, player, projectiles):
        self.attack_t = max(0.0, self.attack_t - dt)
        if self.level_id == 2:
            if self.stomp_phase_t > 0:
                self.stomp_phase_t = max(0.0, self.stomp_phase_t - dt)
                if self.stomp_phase_t == 0:
                    self.stomp_hit = False
            else:
                self.stomp_t = max(0.0, self.stomp_t - dt)
                if self.stomp_t == 0 and abs(player.x - self.x) <= 650:
                    self.stomp_phase_t = self.LEVEL2_STOMP_DURATION
                    self.stomp_t = self.LEVEL2_STOMP_COOLDOWN
                    self.stomp_hit = False
        if not self.enraged and self.hp < self.max_hp * 0.5:
            self.enraged = True
            self.speed *= 1.5
            self.shoot_cd *= 0.7
        self._check_laser_thresholds(player)
        super().update(dt, player, projectiles)
        if self.laser_phase != "idle":
            self.facing = self.laser_facing
            self._advance_laser(dt)
        if self.laser_phase == "idle" and self.laser_pending:
            self.laser_pending = False
            self._start_laser(player)

    def draw(self, surface, camera_x=0):
        height = self.rect.height
        if self.level_id == 5:
            idle, movement = _scaled_level5_boss_frames(height, self.facing)
            if getattr(self, "moving", False):
                frame_index = int(self.anim_t * 7) % len(movement)
                sprite = movement[frame_index]
            else:
                sprite = idle
            rect = sprite.get_rect(midbottom=(round(self.x - camera_x), round(self.y)))
            surface.blit(sprite, rect)
            return
        if self.level_id == 4:
            idle, movement, attack, ultimate = _scaled_level4_boss_frames(height, self.facing)
            if self.laser_phase != "idle":
                frame_index = min(
                    len(ultimate) - 1,
                    int(
                        (self.laser_phase_t / (
                            self.LASER_CHARGE_DURATION
                            if self.laser_phase == "charge"
                            else self.LASER_WINDUP_DURATION
                            if self.laser_phase == "windup"
                            else self.LASER_FIRE_DURATION
                            if self.laser_phase == "fire"
                            else self.LASER_RECOVERY_DURATION
                        )) * len(ultimate)
                    ),
                )
                sprite = ultimate[frame_index]
            elif self.attack_t > 0:
                frame_index = min(
                    len(attack) - 1,
                    int(
                        (self.LEVEL2_ATTACK_DURATION - self.attack_t)
                        / self.LEVEL2_ATTACK_DURATION
                        * len(attack)
                    ),
                )
                sprite = attack[frame_index]
            elif getattr(self, "moving", False):
                sprite = movement[int(self.anim_t * 6) % len(movement)]
            else:
                sprite = idle[int(self.anim_t * 5) % len(idle)]
            rect = sprite.get_rect(midbottom=(round(self.x - camera_x), round(self.y)))
            surface.blit(sprite, rect)
            return
        if self.level_id == 2:
            movement, attack, _ = _scaled_level2_boss_frames(height, self.facing)
            if self.stomp_phase_t > 0:
                frames = _scaled_level2_stomp_frames(height, self.facing)
                frame_index = min(
                    len(frames) - 1,
                    int(
                        (self.LEVEL2_STOMP_DURATION - self.stomp_phase_t)
                        / self.LEVEL2_STOMP_DURATION
                        * len(frames)
                    ),
                )
                sprite = frames[frame_index]
            elif self.attack_t > 0:
                frame_index = min(
                    len(attack) - 1,
                    int(
                        (self.LEVEL2_ATTACK_DURATION - self.attack_t)
                        / self.LEVEL2_ATTACK_DURATION
                        * len(attack)
                    ),
                )
                sprite = attack[frame_index]
            else:
                frame_index = int(self.anim_t * 10) % len(movement)
                sprite = movement[frame_index]
            rect = sprite.get_rect(midbottom=(round(self.x - camera_x), round(self.y)))
            surface.blit(sprite, rect)
            return

        if self.level_id == 3:
            if self.laser_phase == "idle":
                frames = _scaled_level3_boss_frames(height, self.facing)
                frame_index = int(self.anim_t * 10) % len(frames)
                sprite = frames[frame_index]
            else:
                frames, _ = _scaled_level3_laser_frames(height, self.facing)
                frame_index = min(
                    len(frames) - 1,
                    int(
                        self.laser_phase_t
                        / {
                            "charge": self.LASER_CHARGE_DURATION,
                            "windup": self.LASER_WINDUP_DURATION,
                            "fire": self.LASER_FIRE_DURATION,
                            "recover": self.LASER_RECOVERY_DURATION,
                        }[self.laser_phase]
                        * len(frames)
                    ),
                )
                sprite = frames[frame_index]
            rect = sprite.get_rect(midbottom=(round(self.x - camera_x), round(self.y)))
            surface.blit(sprite, rect)
            return

        frames, durations = _scaled_boss_frames(height, self.facing)
        elapsed = self.anim_t % sum(durations)
        frame_index = 0
        for duration in durations:
            if elapsed < duration:
                break
            elapsed -= duration
            frame_index += 1
        sprite = frames[frame_index]
        rect = sprite.get_rect(midbottom=(round(self.x - camera_x), round(self.y)))
        surface.blit(sprite, rect)
        if self.laser_phase != "idle":
            frames = _scaled_laser_charge_frames(
                round(height * self.LASER_CHARGE_CORE_SCALE)
            )
            if self.laser_phase == "charge":
                frame_index = min(
                    len(frames) - 1,
                    int(self.laser_phase_t / self.LASER_CHARGE_DURATION * len(frames)),
                )
            else:
                frame_index = len(frames) - 1
            core = frames[frame_index]
            chest_x, chest_y = self.chest_position
            surface.blit(
                core,
                core.get_rect(center=(round(chest_x - camera_x), round(chest_y))),
            )

    def draw_laser(self, surface, camera_x=0):
        if self.level_id == 5:
            if self.laser_phase not in ("charge", "windup", "fire", "recover"):
                return
            frames = _load_level5_ultimate_frames()
            if not frames:
                return
            frame_index = {
                "charge": 0,
                "windup": 0,
                "fire": 1,
                "recover": 2,
            }[self.laser_phase]
            beam_width = config.WIDTH + 240
            beam_height = round(
                self.rect.height * (
                    0.28 if self.laser_phase in ("charge", "windup", "recover")
                    else 0.62
                )
            )
            beam = _scaled_level5_ultimate_frame(
                frame_index,
                beam_width,
                beam_height,
                self.laser_facing,
            )
            chest_x, chest_y = self.chest_position
            screen_x = chest_x - camera_x
            if self.laser_facing > 0:
                rect = beam.get_rect(midleft=(round(screen_x), round(chest_y)))
            else:
                rect = beam.get_rect(midright=(round(screen_x), round(chest_y)))
            surface.blit(beam, rect)
            return
        if self.level_id == 4:
            if self.laser_phase not in ("windup", "fire"):
                return
            chest_x, chest_y = self.chest_position
            laser_frames = _load_level4_laser_frames()
            if laser_frames:
                frame_index = min(
                    len(laser_frames) - 1,
                    int(self.laser_phase_t / (
                        self.LASER_WINDUP_DURATION
                        if self.laser_phase == "windup"
                        else self.LASER_FIRE_DURATION
                    ) * len(laser_frames)),
                )
                beam = laser_frames[frame_index]
                beam = pygame.transform.smoothscale(
                    beam,
                    (config.WIDTH + 240, round(self.rect.height * 0.42)),
                )
                if self.laser_facing < 0:
                    beam = pygame.transform.flip(beam, True, False)
                screen_x = chest_x - camera_x
                if self.laser_facing > 0:
                    rect = beam.get_rect(midleft=(round(screen_x), round(chest_y)))
                else:
                    rect = beam.get_rect(midright=(round(screen_x), round(chest_y)))
                surface.blit(beam, rect)
            return
        if self.level_id == 2 and self.stomp_phase_t > 0:
            progress = 1 - self.stomp_phase_t / self.LEVEL2_STOMP_DURATION
            if progress >= 0.55:
                width = round(260 + 480 * min(1.0, (progress - 0.55) / 0.45))
                effect = _scaled_level2_stomp_effect(width)
                effect.set_alpha(round(255 * (1 - max(0.0, progress - 0.75) / 0.25)))
                surface.blit(
                    effect,
                    effect.get_rect(midbottom=(round(self.x - camera_x), self.ground_y + 20)),
                )
            return
        if self.laser_phase not in ("windup", "fire"):
            return
        if self.level_id == 3:
            _, frames = _scaled_level3_laser_frames(self.rect.height, self.laser_facing)
            frame_index = min(
                len(frames) - 1,
                int(self.laser_phase_t / self.LASER_FIRE_DURATION * len(frames)),
            )
            image = frames[frame_index]
            chest_x, chest_y = self.chest_position
            surface.blit(
                image,
                self._laser_image_rect(
                    image,
                    (chest_x, chest_y),
                    camera_x,
                    self.laser_facing,
                    0.03,
                ),
            )
            return
        width = config.WIDTH + 120
        chest_x, chest_y = self.chest_position
        if self.laser_phase == "windup":
            height = round(self.rect.height * 0.48)
            frames = _scaled_laser_windup_frames(width, height, self.laser_facing)
            frame_index = min(
                len(frames) - 1,
                int(self.laser_phase_t / (self.LASER_WINDUP_DURATION / len(frames))),
            )
            image = frames[frame_index]
            muzzle_ratio = self.LASER_WINDUP_MUZZLE_RATIO
        else:
            image = _scaled_laser_full_beam(width, self.laser_facing)
            muzzle_ratio = self.LASER_FULL_MUZZLE_RATIO
        surface.blit(
            image,
            self._laser_image_rect(
                image, (chest_x, chest_y), camera_x, self.laser_facing, muzzle_ratio
            ),
        )

    def laser_hits_player(self, player):
        if self.level_id == 2 and self.stomp_phase_t > 0:
            impact_progress = 1 - self.stomp_phase_t / self.LEVEL2_STOMP_DURATION
            if (
                impact_progress >= 0.55
                and not self.stomp_hit
                and abs(player.x - self.x) <= self.LEVEL2_STOMP_RANGE
            ):
                self.stomp_hit = True
                return True
            return False
        if self.laser_phase != "fire":
            return False
        chest_x, chest_y = self.chest_position
        end_x = chest_x + self.laser_facing * max(config.WIDTH, abs(player.x - chest_x) + 100)
        beam_rect = pygame.Rect(
            round(min(chest_x, end_x)),
            round(chest_y - 55),
            round(abs(end_x - chest_x)),
            110,
        )
        return beam_rect.colliderect(player.rect)

    def shoot(self, player, projectiles):
        if self.level_id == 4:
            direction = 1 if player.x > self.x else -1
            self.attack_t = self.LEVEL2_ATTACK_DURATION
            if self.laser_phase != "idle":
                return
            chest_x, chest_y = self.chest_position
            projectiles.append(Projectile(
                chest_x + direction * 18 * self.scale,
                chest_y,
                direction * 520,
                0,
                self.damage,
                "enemy",
                (90, 170, 255),
                radius=18,
                sprite="level4_boss",
                sprite_width=120,
            ))
            return
        if self.level_id == 5:
            direction = 1 if player.x > self.x else -1
            self.attack_t = self.LEVEL2_ATTACK_DURATION
            chest_x, chest_y = self.chest_position
            for vy in (-140, 0, 140):
                projectiles.append(Projectile(
                    chest_x + direction * 42 * self.scale,
                    chest_y,
                    direction * 460,
                    vy,
                    self.damage,
                    "enemy",
                    (255, 60, 60),
                    radius=14,
                    sprite="level5_enemy",
                    sprite_width=112,
                ))
            return
        if self.level_id == 2:
            direction = 1 if player.x > self.x else -1
            self.attack_t = self.LEVEL2_ATTACK_DURATION
            muzzle_x = self.x + direction * self.LEVEL2_MUZZLE_OFFSET
            projectile_x = muzzle_x + direction * self.LEVEL2_DRILL_WIDTH / 2
            projectiles.append(Projectile(
                projectile_x,
                self.y - self.LEVEL2_MUZZLE_Y,
                direction * self.LEVEL2_DRILL_SPEED,
                0,
                self.damage,
                "enemy",
                (255, 120, 40),
                radius=self.LEVEL2_DRILL_WIDTH // 2,
                sprite="boss_drill",
                sprite_width=self.LEVEL2_DRILL_WIDTH,
            ))
            return
        if self.laser_phase != "idle":
            return
        d = 1 if player.x > self.x else -1
        for vy in (-140, 0, 140):
            projectiles.append(Projectile(self.x + d * 50 * self.scale, self.y - 110 * self.scale,
                                          d * 460, vy, self.damage, "enemy", (255, 60, 60),
                                          radius=14, sprite="boss"))
