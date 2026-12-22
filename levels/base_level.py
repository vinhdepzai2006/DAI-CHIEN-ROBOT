import math
import random

import pygame

import config


class BaseLevel:
    """Lớp cha của màn chơi. Dữ liệu đợt địch nằm trong data/levels.json;
    mỗi file level_XX.py chỉ lo phần hình nền / hiệu ứng riêng."""
    sky_top = (8, 14, 40)
    sky_bottom = (30, 70, 140)
    ground_color = (22, 32, 52)
    ground_line = (0, 200, 255)
    ground_y = config.GROUND_Y
    world_width = config.WIDTH

    def __init__(self, data):
        self.data = data
        self.id = data["id"]
        self.name = data["name"]
        self.desc = data.get("desc", "")
        self.waves = data["waves"]
        self.reward_coins = data.get("reward_coins", 0)
        self.reward_gems = data.get("reward_gems", 0)
        self._bg = self._make_gradient()

    def _make_gradient(self):
        surf = pygame.Surface((config.WIDTH, config.HEIGHT))
        for y in range(config.HEIGHT):
            t = y / config.HEIGHT
            col = tuple(int(a + (b - a) * t) for a, b in zip(self.sky_top, self.sky_bottom))
            pygame.draw.line(surf, col, (0, y), (config.WIDTH, y))
        return surf

    def _load_background_layers(self, folder, speeds):
        max_camera_x = self.world_width - config.WIDTH
        layers = []
        for filename, speed in speeds:
            image = pygame.image.load(str(folder / filename)).convert_alpha()
            width = config.WIDTH + math.ceil(max_camera_x * speed)
            scaled = pygame.transform.smoothscale(image, (width, config.HEIGHT))
            layers.append((scaled, speed))
        self._background_layers = tuple(layers)

    def draw_background(self, surface, t, camera_x=0):
        if hasattr(self, "_background_layers"):
            max_camera_x = self.world_width - config.WIDTH
            camera_x = max(0, min(camera_x, max_camera_x))
            for image, speed in self._background_layers:
                surface.blit(image, (-round(camera_x * speed), 0))
            return
        surface.blit(self._bg, (0, 0))
        self.draw_decor(surface, t)
        pygame.draw.rect(surface, self.ground_color,
                         (0, config.GROUND_Y, config.WIDTH, config.HEIGHT - config.GROUND_Y))
        pygame.draw.line(surface, self.ground_line, (0, config.GROUND_Y), (config.WIDTH, config.GROUND_Y), 3)

    def draw_decor(self, surface, t):
        pass

    @staticmethod
    def skyline(surface, seed, color, min_h=80, max_h=300, window=None):
        rng = random.Random(seed)
        x = 0
        while x < config.WIDTH:
            w, h = rng.randint(40, 110), rng.randint(min_h, max_h)
            rect = pygame.Rect(x, config.GROUND_Y - h, w, h)
            pygame.draw.rect(surface, color, rect)
            if window:
                for wy in range(rect.top + 10, rect.bottom - 10, 22):
                    for wx in range(rect.left + 8, rect.right - 8, 16):
                        if rng.random() < 0.35:
                            pygame.draw.rect(surface, window, (wx, wy, 6, 8))
            x += w + rng.randint(0, 12)
