"""Nền dùng chung cho các menu và ảnh sảnh chính."""
from functools import lru_cache

import pygame

import config

LOBBY_REF_W, LOBBY_REF_H = 1672, 941
INVENTORY_REF_W, INVENTORY_REF_H = 1585, 992
LEVEL_SELECT_REF_W, LEVEL_SELECT_REF_H = 1672, 941
SETTINGS_REF_W, SETTINGS_REF_H = 1672, 941


def inventory_rect(x, y, width, height):
    scale_x = config.WIDTH / INVENTORY_REF_W
    scale_y = config.HEIGHT / INVENTORY_REF_H
    return pygame.Rect(
        round(x * scale_x),
        round(y * scale_y),
        round(width * scale_x),
        round(height * scale_y),
    )


def level_select_rect(x, y, width, height):
    scale_x = config.WIDTH / LEVEL_SELECT_REF_W
    scale_y = config.HEIGHT / LEVEL_SELECT_REF_H
    return pygame.Rect(
        round(x * scale_x),
        round(y * scale_y),
        round(width * scale_x),
        round(height * scale_y),
    )


def settings_rect(x, y, width, height):
    scale_x = config.WIDTH / SETTINGS_REF_W
    scale_y = config.HEIGHT / SETTINGS_REF_H
    return pygame.Rect(
        round(x * scale_x),
        round(y * scale_y),
        round(width * scale_x),
        round(height * scale_y),
    )


@lru_cache(maxsize=1)
def _menu_bg():
    path = config.ASSETS_DIR / "images" / "ui" / "menu_bg.png"
    if path.exists():
        return pygame.transform.smoothscale(pygame.image.load(str(path)).convert(), (config.WIDTH, config.HEIGHT))
    surf = pygame.Surface((config.WIDTH, config.HEIGHT))
    for y in range(config.HEIGHT):
        t = y / config.HEIGHT
        pygame.draw.line(surf, (int(4 + 8 * t), int(10 + 30 * t), int(30 + 60 * t)), (0, y), (config.WIDTH, y))
    for x in range(0, config.WIDTH, 64):
        pygame.draw.line(surf, (12, 40, 80), (x, 0), (x, config.HEIGHT))
    for y in range(0, config.HEIGHT, 64):
        pygame.draw.line(surf, (12, 40, 80), (0, y), (config.WIDTH, y))
    return surf


@lru_cache(maxsize=4)
def _inventory_bg(width, height):
    path = config.ASSETS_DIR / "images" / "ui" / "kho_do_bg.png"
    image = pygame.image.load(str(path)).convert()
    return pygame.transform.smoothscale(image, (width, height))


@lru_cache(maxsize=4)
def _level_select_bg(width, height):
    path = config.ASSETS_DIR / "images" / "ui" / "Chon_Man_Choi.png"
    image = pygame.image.load(str(path)).convert()
    return pygame.transform.smoothscale(image, (width, height))


@lru_cache(maxsize=4)
def _settings_bg(width, height):
    path = config.ASSETS_DIR / "images" / "ui" / "Cai_Dat.png"
    image = pygame.image.load(str(path)).convert()
    return pygame.transform.smoothscale(image, (width, height))


def draw_menu_background(surface):
    surface.blit(_menu_bg(), (0, 0))


def draw_level_select_background(surface):
    surface.blit(_level_select_bg(*surface.get_size()), (0, 0))


def draw_settings_background(surface):
    surface.blit(_settings_bg(*surface.get_size()), (0, 0))


def draw_inventory_background(surface):
    surface.blit(_inventory_bg(*surface.get_size()), (0, 0))


class Lobby:
    """Ảnh sảnh chính được co theo chiều cao, giữ đúng tỉ lệ."""

    def __init__(self, surface, offset_x, width, height):
        self.surface = surface
        self.offset_x = offset_x
        self.width = width
        self.height = height
        self.scale = height / LOBBY_REF_H

    def pt(self, x, y):
        return (
            self.offset_x + x / LOBBY_REF_W * self.width,
            y / LOBBY_REF_H * self.height,
        )

    def rect(self, x, y, width, height):
        px, py = self.pt(x, y)
        return pygame.Rect(
            round(px),
            round(py),
            round(width / LOBBY_REF_W * self.width),
            round(height / LOBBY_REF_H * self.height),
        )

    def draw(self, surface):
        surface.blit(self.surface, (0, 0))


@lru_cache(maxsize=1)
def get_lobby():
    path = config.ASSETS_DIR / "images" / "ui" / "menu_bg.png"
    if not path.exists():
        return None

    image = pygame.image.load(str(path)).convert()
    image_width, image_height = image.get_size()
    width, height = config.WIDTH, config.HEIGHT
    result = pygame.Surface((width, height))

    if image_width / image_height < width / height:
        scaled_height = height
        scaled_width = round(image_width * height / image_height)
        offset_x = (width - scaled_width) // 2
        scaled = pygame.transform.smoothscale(image, (scaled_width, height))
        result.blit(scaled, (offset_x, 0))
        right_width = width - offset_x - scaled_width
        if offset_x > 0:
            left_edge = pygame.transform.scale(
                scaled.subsurface((0, 0, 1, height)), (offset_x, height)
            )
            result.blit(left_edge, (0, 0))
        if right_width > 0:
            right_edge = pygame.transform.scale(
                scaled.subsurface((scaled_width - 1, 0, 1, height)),
                (right_width, height),
            )
            result.blit(right_edge, (offset_x + scaled_width, 0))
        if offset_x > 0 or right_width > 0:
            shade = pygame.Surface((width, height), pygame.SRCALPHA)
            shade.fill((2, 6, 16, 175))
            if offset_x > 0:
                result.blit(shade, (0, 0), (0, 0, offset_x, height))
            if right_width > 0:
                result.blit(shade, (offset_x + scaled_width, 0),
                            (0, 0, right_width, height))
    else:
        scaled_width, scaled_height, offset_x = width, height, 0
        result.blit(pygame.transform.smoothscale(image, (width, height)), (0, 0))

    return Lobby(result, offset_x, scaled_width, scaled_height)
