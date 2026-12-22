import math

import pygame

import config
from ui.fonts import get_font


def draw_text(surface, text, size, color, pos, anchor="topleft", bold=False):
    img = get_font(size, bold).render(str(text), True, color)
    rect = img.get_rect(**{anchor: pos})
    surface.blit(img, rect)
    return rect


def draw_panel(surface, rect, fill=(10, 25, 55, 200), border=config.CYAN, radius=10, width=2):
    rect = pygame.Rect(rect)
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(panel, fill, panel.get_rect(), border_radius=radius)
    surface.blit(panel, rect.topleft)
    pygame.draw.rect(surface, border, rect, width, border_radius=radius)


def draw_bar(surface, rect, ratio, color, back=(20, 30, 50)):
    rect = pygame.Rect(rect)
    ratio = max(0.0, min(1.0, ratio))
    pygame.draw.rect(surface, back, rect, border_radius=5)
    if ratio > 0:
        pygame.draw.rect(surface, color, (rect.x, rect.y, int(rect.width * ratio), rect.height), border_radius=5)
    pygame.draw.rect(surface, config.WHITE, rect, 1, border_radius=5)


def draw_coin(surface, center, r=11):
    pygame.draw.circle(surface, config.ORANGE, center, r)
    pygame.draw.circle(surface, (255, 220, 120), center, r, 2)
    pygame.draw.circle(surface, (255, 220, 120), center, r // 2, 2)


def draw_gem(surface, center, r=12):
    cx, cy = center
    pts = [(cx, cy - r), (cx + r, cy - r // 3), (cx, cy + r), (cx - r, cy - r // 3)]
    pygame.draw.polygon(surface, (60, 150, 255), pts)
    pygame.draw.polygon(surface, (200, 235, 255), pts, 2)


def draw_currency(surface, save_data):
    scale = config.HEIGHT / 941
    value_x = config.WIDTH * 1550 / 1672
    for y, value in ((68, save_data["coins"]), (144, save_data["gems"])):
        draw_text(
            surface,
            f"{value:,}",
            int(36 * scale),
            config.WHITE,
            (value_x, y * scale),
            "midright",
            True,
        )


def draw_wrapped(surface, text, size, color, pos, max_width, line_gap=2):
    """Vẽ chữ tự xuống dòng. Trả về tọa độ y ngay dưới đoạn chữ."""
    font = get_font(size)
    lines, cur = [], ""
    for word in str(text).split(" "):
        test = (cur + " " + word).strip()
        if cur and font.size(test)[0] > max_width:
            lines.append(cur)
            cur = word
        else:
            cur = test
    if cur:
        lines.append(cur)
    y = pos[1]
    for line in lines:
        surface.blit(font.render(line, True, color), (pos[0], y))
        y += font.get_height() + line_gap
    return y
