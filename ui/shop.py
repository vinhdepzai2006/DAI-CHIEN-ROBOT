"""Bệ trưng bày, danh mục và thanh mua hàng của cửa hàng robot."""
import math
from functools import lru_cache

import pygame

import config
from characters.skills import SKILLS
from entities.mech_renderer import RIGS, draw_mech
from ui.draw_utils import draw_text
from ui.fonts import get_font


BACK = pygame.Rect(30, 21, 155, 46)
TAB_RECTS = [pygame.Rect(605 + i * 218, 105, 208, 50) for i in range(3)]
ACTION = pygame.Rect(927, 623, 312, 60)
WHITE = (242, 250, 255)
MUTED = (157, 190, 213)
CYAN = (84, 226, 255)
GOLD = (255, 207, 83)
MINT = (104, 243, 190)
DARK = (7, 21, 40)
IMAGES = config.ASSETS_DIR / "images"
GOODS = (
    "fist_basic", "sword_basic", "sword_plasma",
    "gun_basic", "gun_laser", "gun_rail",
    "heal_small", "heal_large",
)
MECHS = tuple(RIGS)


def card_rects(count):
    rects = []
    for i in range(count):
        row, col = divmod(i, 3)
        columns = min(3, count - row * 3)
        x = 605 + (3 - columns) * 109 + col * 218
        rects.append(pygame.Rect(x, 168 + row * 222, 208, 431 if count <= 3 else 209))
    return rects


@lru_cache(maxsize=1)
def _background():
    image = pygame.image.load(str(IMAGES / "ui/shop_bg.png")).convert()
    background = pygame.transform.smoothscale(image, (config.WIDTH, config.HEIGHT))
    bar = pygame.Surface((config.WIDTH, 87), pygame.SRCALPHA)
    bar.fill((3, 13, 30, 214))
    background.blit(bar, (0, 0))
    pygame.draw.line(background, (40, 92, 128), (0, 86), (config.WIDTH, 86))
    return background


@lru_cache(maxsize=2)
def _sheet(filename):
    return pygame.image.load(str(IMAGES / "ui" / filename)).convert_alpha()


@lru_cache(maxsize=64)
def _art(key, width, height):
    if key in ("coin", "gem", "ax07"):
        path = {"coin": "Coin/Coin_02.png", "gem": "Coin/KC_01.png",
                "ax07": "robots/ax07/dung_thang_01.png"}[key]
        sprite = pygame.image.load(str(IMAGES / path)).convert_alpha()
    else:
        if key in GOODS:
            sheet, grid, index = _sheet("shop_goods.png"), 3, GOODS.index(key)
        elif key in MECHS:
            sheet, grid, index = _sheet("shop_mechs.png"), 2, MECHS.index(key)
        else:
            return get_font(40, True).render("?", True, MUTED)
        side = sheet.get_width() // grid
        row, column = divmod(index, grid)
        sprite = sheet.subsurface((column * side, row * side, side, side))
    bounds = sprite.get_bounding_rect(min_alpha=50)
    sprite = sprite.subsurface(bounds.inflate(12, 12).clip(sprite.get_rect()))
    size = sprite.get_rect().fit((0, 0, width, height)).size
    return pygame.transform.smoothscale(sprite, size)


def _place(surface, image, center):
    surface.blit(image, image.get_rect(center=center))


@lru_cache(maxsize=36)
def _plate(size, top, bottom, edge, thickness):
    """Tấm kim loại vát góc. Chỉ tạo lại khi kích thước hoặc màu thay đổi."""
    w, h = size
    panel = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(h):
        t = y / (h - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(top, bottom))
        inset = max(0, 12 - y, y - h + 13)
        pygame.draw.line(panel, color, (inset, y), (w - 1 - inset, y))
    corners = ((12, 0), (w - 13, 0), (w - 1, 12), (w - 1, h - 13),
               (w - 13, h - 1), (12, h - 1), (0, h - 13), (0, 12))
    pygame.draw.polygon(panel, edge, corners, thickness)
    return panel


def _panel(surface, rect, edge=(56, 102, 135), top=(18, 48, 79, 239),
           bottom=(5, 18, 36, 248), thickness=1):
    surface.blit(_plate(rect.size, top, bottom, edge, thickness), rect)


def _text(surface, text, size, color, center, max_width=None, bold=True):
    while max_width and size > 13 and get_font(size, bold).size(text)[0] > max_width:
        size -= 1
    draw_text(surface, text, size, color, center, "center", bold)


def draw_header(surface, title, data):
    surface.blit(_background(), (0, 0))
    hover = BACK.collidepoint(pygame.mouse.get_pos())
    _panel(surface, BACK, WHITE if hover else CYAN)
    pygame.draw.lines(surface, CYAN, False, ((59, 35), (50, 44), (59, 53)), 3)
    _text(surface, "QUAY LẠI", 18, WHITE, (119, 44))
    label = draw_text(surface, title, 36, WHITE, (213, 42), "midleft", True)
    for i in range(3):
        x = label.right + 16 + 12 * i
        pygame.draw.polygon(surface, GOLD, [(x, 55), (x + 8, 32), (x + 15, 32), (x + 7, 55)])
    for key, x in (("coin", 937), ("gem", 1099)):
        rect = pygame.Rect(x, 21, 150, 46)
        _panel(surface, rect)
        _place(surface, _art(key, 35, 35), (x + 27, 44))
        _text(surface, f"{data[key + 's']:,}", 23, WHITE, (x + 93, 43), 97)


def _price(surface, product, center, size):
    gem = product["currency"] == "gem"
    price = f"{product['price']:,}"
    width = get_font(size, True).size(price)[0]
    x, y = center
    _place(surface, _art(product["currency"], size + 5, size + 5), (x - width // 2 - 4, y))
    _text(surface, price, size, CYAN if gem else GOLD, (x + (size + 12) // 2, y))


def draw_catalog(surface, tabs, tab, rows, cards, selected):
    mouse = pygame.mouse.get_pos()
    for rect, (key, label) in zip(TAB_RECTS, tabs):
        if key == tab:
            _panel(surface, rect, CYAN, (29, 160, 212), (6, 76, 140), 2)
            pygame.draw.line(surface, WHITE, (rect.x + 43, rect.bottom - 2),
                             (rect.right - 43, rect.bottom - 2), 3)
        else:
            _panel(surface, rect, CYAN if rect.collidepoint(mouse) else (56, 102, 135))
        _text(surface, label, 20, WHITE if key == tab or rect.collidepoint(mouse) else MUTED, rect.center)

    for i, (row, rect) in enumerate(zip(rows, cards)):
        active = i == selected
        if active:
            _panel(surface, rect, GOLD, (75, 65, 55, 248), (34, 26, 29, 250), 3)
        elif rect.collidepoint(mouse):
            _panel(surface, rect, CYAN, (26, 80, 116), thickness=2)
        else:
            _panel(surface, rect)
        cx, y = rect.centerx, rect.y
        if active:
            pygame.draw.polygon(surface, GOLD, ((rect.x + 7, y + 16), (rect.x + 16, y + 7),
                                                (rect.x + 37, y + 7), (rect.x + 7, y + 37)))
        large = rect.height > 250
        art = _art(row["id"], 172, 191 if large else 121)
        _place(surface, art, (cx, y + (148 if large else 72)))
        _text(surface, row["title"], 19, WHITE, (cx, y + (278 if large else 149)), rect.w - 18)
        if large:
            _text(surface, f"Đang có  ×{row['count']}", 17, MUTED, (cx, y + 313))
        line_y = rect.bottom - (73 if large else 43)
        pygame.draw.line(surface, (136, 104, 55) if active else (37, 76, 105),
                         (rect.left + 15, line_y), (rect.right - 15, line_y))
        price_y = (line_y + rect.bottom) // 2
        if row["owned"]:
            pygame.draw.lines(surface, MINT, False,
                              ((cx - 47, price_y), (cx - 42, price_y + 5), (cx - 33, price_y - 6)), 3)
            _text(surface, "Đã có", 17, MINT, (cx + 10, price_y))
        else:
            _price(surface, row["product"], (cx, price_y), 22 if large else 19)
    if not rows:
        _text(surface, "Chưa có sản phẩm.", 22, WHITE, (927, 385))


def _stats(row, tab):
    p = row["product"]
    if tab == "characters":
        skills = "  •  ".join(SKILLS[s].name for s in p["skills"])
        return (("Máu", p["hp"]), ("Tốc độ", p["speed"]), ("Kỹ năng", skills))
    if tab == "items":
        label = "Hồi máu"
        return ((label, f"+{p['amount']}"), ("Trong kho", f"×{row['count']}"))
    distance = ("Tốc độ đạn", p["projectile_speed"]) if p["type"] == "gun" else ("Tầm đánh", p["range"])
    return (("Sát thương", p["damage"]), distance, ("Hồi chiêu", f"{p['cooldown']:g} s"))


def draw_preview(surface, row, tab, elapsed):
    cx = 312
    character = tab == "characters"
    if row["id"] in RIGS:
        draw_mech(surface, row["id"], (cx, 463), 350, elapsed)
    else:
        art = _art(row["id"], 390, 350 if character else 296)
        y = 463 - art.get_height() // 2 if character else 274 + round(5 * math.sin(elapsed * 2.6))
        _place(surface, art, (cx, y))
    panel = pygame.Rect(30, 513, 556, 180)
    _panel(surface, panel, (62, 131, 165), (8, 31, 56, 235), (3, 14, 31, 247))
    product = row["product"]
    name = row["title"] + ("   •   " + product["role"] if character else "")
    _text(surface, name, 29, WHITE, (panel.centerx, 544), 528)
    _text(surface, product["desc"], 18, (202, 225, 242), (panel.centerx, 578), 524, False)
    pygame.draw.line(surface, (41, 85, 115), (54, 606), (562, 606))
    stats = _stats(row, tab)
    widths = (134, 134, 288) if character else [panel.width / len(stats)] * len(stats)
    x = panel.left
    for (label, value), width in zip(stats, widths):
        if x != panel.left:
            pygame.draw.line(surface, (41, 85, 115), (round(x), 621), (round(x), 677))
        _text(surface, label, 16, MUTED, (round(x + width / 2), 631))
        _text(surface, str(value), 23, CYAN, (round(x + width / 2), 661), width - 16)
        x += width


def draw_checkout(surface, row, message):
    _panel(surface, pygame.Rect(605, 613, 644, 80))
    owned = row["owned"]
    if message:
        _text(surface, message, 21, GOLD if message.startswith("Còn thiếu") else MINT, (765, 652), 291)
    elif owned:
        _text(surface, "Đã sở hữu", 22, MINT, (765, 652))
    else:
        _text(surface, "Giá bán", 18, MUTED, (682, 652))
        _price(surface, row["product"], (822, 652), 26)
    hover = ACTION.collidepoint(pygame.mouse.get_pos())
    if owned:
        _panel(surface, ACTION, WHITE if hover else CYAN, (20, 113, 157), (8, 55, 92), 2)
        _text(surface, "MỞ KHO ĐỒ", 22, WHITE, ACTION.center)
    else:
        _panel(surface, ACTION, (255, 239, 158), (255, 241, 143) if hover else (255, 214, 92),
               (255, 172, 26) if hover else (255, 140, 16), 2)
        _text(surface, "MUA NGAY", 23, DARK, ACTION.center)
