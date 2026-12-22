"""Font hỗ trợ tiếng Việt. Muốn dùng font riêng: đặt file assets/fonts/main.ttf"""
from functools import lru_cache

import pygame

import config


@lru_cache(maxsize=None)
def get_font(size, bold=False):
    custom = config.ASSETS_DIR / "fonts" / "main.ttf"
    if custom.exists():
        return pygame.font.Font(str(custom), size)
    return pygame.font.SysFont("segoeui,arial,tahoma,dejavusans,helvetica", size, bold=bold)
