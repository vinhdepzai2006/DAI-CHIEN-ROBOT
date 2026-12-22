from functools import lru_cache

import pygame
from PIL import Image

import config


DROP_SIZE = 36


@lru_cache(maxsize=2)
def _load_frames(currency):
    prefix = "Coin" if currency == "coin" else "KC"
    count = 3 if currency == "coin" else 4
    frames = []
    for index in range(1, count + 1):
        path = config.ASSETS_DIR / "images" / "Coin" / f"{prefix}_{index:02}.png"
        with Image.open(str(path)) as image:
            rgba = image.convert("RGBA")
            bounds = rgba.getchannel("A").getbbox()
            if bounds:
                rgba = rgba.crop(bounds)
            frame = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
            frames.append(pygame.transform.smoothscale(frame, (DROP_SIZE, DROP_SIZE)))
    return tuple(frames)


class CurrencyDrop:
    """Vật phẩm xu hoặc kim cương rơi ra khi kẻ địch bị hạ."""

    def __init__(self, currency, x, y, value, index=0, count=1, ground_y=config.GROUND_Y):
        self.currency = currency
        self.value = value
        self.x, self.y = float(x), float(y)
        self.ground_y = ground_y
        self.vx = (index - (count - 1) / 2) * 70
        self.vy = -190
        self.elapsed = 0.0
        self.bounces = 0

    @property
    def rect(self):
        return pygame.Rect(0, 0, DROP_SIZE, DROP_SIZE).move(
            round(self.x - DROP_SIZE / 2), round(self.y - DROP_SIZE / 2)
        )

    def update(self, dt):
        self.elapsed += dt
        self.vy += 720 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        floor_y = self.ground_y - DROP_SIZE / 2
        if self.y >= floor_y:
            self.y = floor_y
            if self.bounces == 0:
                self.vy *= -0.3
                self.bounces = 1
            else:
                self.vy = 0
                self.vx *= max(0.0, 1 - 8 * dt)

    def draw(self, surface, camera_x=0):
        frames = _load_frames(self.currency)
        frame = frames[int(self.elapsed / 0.12) % len(frames)]
        surface.blit(
            frame,
            frame.get_rect(center=(round(self.x - camera_x), round(self.y))),
        )
