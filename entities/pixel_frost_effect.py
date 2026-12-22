import math
import random

import pygame


class PixelFrostNova:
    PALETTE = (
        (45, 170, 255),
        (75, 215, 255),
        (105, 145, 255),
        (35, 105, 220),
    )

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.elapsed = 0.0
        rng = random.Random()
        self.particles = []
        for index in range(24):
            angle = math.tau * index / 24 + rng.uniform(-0.12, 0.12)
            speed = rng.uniform(95, 175)
            lifetime = rng.uniform(0.28, 0.48)
            size = rng.choice((3, 4, 5))
            self.particles.append((
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                lifetime,
                size,
                "back" if index % 2 == 0 else "front",
                self.PALETTE[index % len(self.PALETTE)],
            ))
        self.duration = max(particle[2] for particle in self.particles)

    @property
    def alive(self):
        return self.elapsed < self.duration

    def update(self, dt):
        self.elapsed += dt

    def draw(self, surface, layer, camera_x=0):
        for vx, vy, lifetime, start_size, particle_layer, base_color in self.particles:
            if particle_layer != layer or self.elapsed >= lifetime:
                continue
            progress = self.elapsed / lifetime
            fade = max(0.35, 1 - max(0, progress - 0.4) * 1.08)
            color = tuple(round(channel * fade) for channel in base_color)
            size = max(1, round(start_size * (1 - progress)))
            age = self.elapsed
            x = round(self.x + vx * age - camera_x)
            y = round(self.y + vy * age + 80 * age * age)
            pygame.draw.rect(
                surface,
                color,
                (x - size // 2, y - size // 2, size, size),
            )
