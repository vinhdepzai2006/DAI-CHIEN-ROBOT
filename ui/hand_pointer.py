"""Con trỏ trong game, dùng tọa độ camera đã lật gương."""
import time

import pygame

import config
from ui.draw_utils import draw_text


class HandPointer:
    def __init__(self):
        self.reset()

    def reset(self):
        self.pos = None
        self.ready = False
        self.pressed = False
        self.last_sample = None
        self.pinching = False

    def update(self, scene, sample):
        if not sample or not scene.buttons or time.monotonic() - sample[3] > 0.3:
            self.reset()
            return
        x, y, gap, timestamp = sample
        if timestamp == self.last_sample:
            return
        self.last_sample = timestamp
        # Map the central area to the full screen so edges are reachable.
        target = pygame.Vector2(
            max(0, min(config.WIDTH - 1, (x - 0.12) * config.WIDTH / 0.76)),
            max(0, min(config.HEIGHT - 1, (y - 0.12) * config.HEIGHT / 0.76)),
        )
        if gap >= 0.58:
            self.pos = target if self.pos is None else self.pos.lerp(target, 0.45)
            self.ready = True
            self.pressed = False
            self.pinching = False
            return

        # Freeze the aim as the index finger moves towards the thumb.
        if not self.ready or gap > 0.32:
            self.pinching = False
            return
        if not self.pinching:
            self.pinching = True
            return
        self.ready = False
        self.pressed = True
        scene.handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=(round(self.pos.x), round(self.pos.y)),
        ))

    def draw(self, surface, scene):
        if not scene.buttons:
            return
        hint = pygame.Rect(0, 0, 350, 30)
        hint.midbottom = (config.WIDTH // 2, config.HEIGHT - 5)
        if not any(b.rect.colliderect(hint) for b in scene.buttons):
            pygame.draw.rect(surface, (5, 26, 46), hint, border_radius=15)
            draw_text(surface, "Trỏ một tay • Chụm cái và trỏ để bấm", 16,
                      config.WHITE, hint.center, "center", True)
        if self.pos is None:
            return
        point = round(self.pos.x), round(self.pos.y)
        color = config.GREEN if self.pressed else (65, 242, 255)
        for button in scene.buttons:
            if button.enabled and button.callback and button.rect.collidepoint(point):
                pygame.draw.rect(surface, color, button.rect.inflate(6, 6), 3, border_radius=10)
                break
        radius = 8 if self.pressed else 13
        pygame.draw.circle(surface, (3, 21, 40), point, radius + 2, 6)
        pygame.draw.circle(surface, color, point, radius, 3)
        pygame.draw.circle(surface, config.WHITE, point, 4)
