"""Animated energy shield shared by all robot forms."""
import math
from functools import lru_cache

import pygame


@lru_cache(maxsize=4)
def _shell(radius):
    # Build the glass and honeycomb once at twice the display resolution.
    r = radius * 2
    c = r + 32
    shell = pygame.Surface((2 * c, 2 * c), pygame.SRCALPHA)
    for d in range(r + 26, r, -1):
        alpha = round(120 * (1 - (d - r) / 27) ** 2)
        pygame.draw.circle(shell, (0, 173, 255, alpha), (c, c), d)
    for d in range(r, 0, -2):
        alpha = round(12 + 135 * (d / r) ** 8)
        pygame.draw.circle(shell, (8, 166, 255, alpha), (c, c), d)

    grid = pygame.Surface(shell.get_size(), pygame.SRCALPHA)
    side = r / 7
    for i in range(-5, 6):
        for j in range(-5, 6):
            x = i * 1.5 * side
            y = (j + (i % 2) / 2) * math.sqrt(3) * side
            distance = math.hypot(x, y) / r
            if distance > 1.15:
                continue
            points = [(c + x + (side - 2) * math.cos(k * math.pi / 3),
                       c + y + (side - 2) * math.sin(k * math.pi / 3)) for k in range(6)]
            pygame.draw.polygon(grid, (113, 244, 255, int(108 * distance ** 3)), points, 2)
    mask = pygame.Surface(shell.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(mask, "white", (c, c), r - 5)
    grid.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    shell.blit(grid, (0, 0))
    pygame.draw.circle(shell, (50, 207, 255, 175), (c, c), r - 9, 2)
    pygame.draw.circle(shell, (169, 252, 255, 245), (c, c), r, 4)
    return pygame.transform.smoothscale(shell, (c, c))


def draw_shield(surface, center, radius, remaining, flash):
    r = max(1, round(radius))
    layer = _shell(r).copy()
    c = layer.get_width() // 2
    pulse = (1 + math.sin(remaining * 7)) / 2
    for i in range(6):
        angle = i * math.pi / 3 - remaining * 0.85
        points = [(round(c + (r + 5) * math.cos(angle + j * 0.035)),
                   round(c + (r + 5) * math.sin(angle + j * 0.035))) for j in range(15)]
        pygame.draw.lines(layer, (22, 190, 255, 220), False, points, 3)
        pygame.draw.aalines(layer, (181, 255, 255), False, points)
        pygame.draw.circle(layer, (62, 230, 255, 100), points[-1], 6)
        pygame.draw.circle(layer, (225, 255, 255), points[-1], 3)
    if flash > 0:
        strength = flash / 0.24
        pygame.draw.circle(layer, (220, 255, 255, round(230 * strength)),
                           (c, c), round(r * (1.08 - 0.23 * strength)), 4)
    layer.set_alpha(round((210 + 45 * pulse) * min(1, remaining / 0.35)))
    surface.blit(layer, layer.get_rect(center=(round(center[0]), round(center[1]))))
