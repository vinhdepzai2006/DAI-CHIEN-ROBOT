"""Trang chủ: Bắt đầu / Kho đồ / Shop / Cài đặt / Hướng dẫn / Thoát."""
import math
from functools import lru_cache

import pygame

import config
from characters import create_character
from core.scene_manager import Scene
from entities.mech_renderer import RIGS, draw_mech
from entities.robot_renderer import draw_character_sprite, draw_robot, make_pose
from ui.background import draw_menu_background, get_lobby
from ui.button import Button, HotspotButton
from ui.draw_utils import draw_currency, draw_panel, draw_text
from ui.fonts import get_font


# Tọa độ nút theo kích thước ảnh menu_bg.png (1672x941).
HOTSPOTS = {
    "start": (1189, 258, 466, 158),
    "inventory": (1187, 422, 477, 92),
    "shop": (1178, 520, 481, 96),
    "settings": (1168, 620, 492, 95),
    "tutorial": (1157, 719, 500, 96),
    "quit": (21, 843, 240, 73),
    "plus_coin": (1572, 42, 82, 66),
    "plus_gem": (1572, 120, 82, 65),
}
PEDESTAL_REF = (490, 810)


@lru_cache(maxsize=8)
def _portrait(character_id, color, size):
    image = pygame.Surface((size, size), pygame.SRCALPHA)
    if character_id == "ax07":
        draw_character_sprite(image, character_id, "dung_thang.png",
                              (size // 2, round(size * 2.55)), round(size * 2.5))
    elif character_id in RIGS:
        draw_mech(image, character_id, (size // 2, round(size * 2.24)), size * 2.2, 0)
    else:
        draw_robot(image, (size // 2, round(size * 1.37)), make_pose(0),
                   color, scale=size / 102)
    mask = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(mask, "white", image.get_rect().center, size // 2)
    image.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return image


class MainMenuScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.t = 0.0
        self.lobby = get_lobby()
        actions = {
            "start": lambda: manager.change("level_select"),
            "inventory": lambda: manager.change("inventory"),
            "shop": lambda: manager.change("shop"),
            "settings": lambda: manager.change("settings"),
            "tutorial": lambda: manager.change("tutorial"),
            "quit": self.game.quit,
            "plus_coin": lambda: manager.change("shop"),
            "plus_gem": lambda: manager.change("shop"),
        }
        if self.lobby:
            for key, rect in HOTSPOTS.items():
                self.buttons.append(HotspotButton(self.lobby.rect(*rect), actions[key]))
        else:
            entries = [
                ("BẮT ĐẦU", actions["start"], True),
                ("KHO ĐỒ", actions["inventory"], False),
                ("SHOP", actions["shop"], False),
                ("CÀI ĐẶT", actions["settings"], False),
                ("HƯỚNG DẪN", actions["tutorial"], False),
                ("THOÁT", actions["quit"], False),
            ]
            for i, (text, cb, primary) in enumerate(entries):
                self.buttons.append(Button((900, 230 + i * 74, 340, 62), text, cb, 30, primary))

    def on_enter(self):
        self.game.audio.play_music("Nhac_Nen")

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        save = self.game.save
        char = create_character(save.data["selected_character"], self.game.db)

        if self.lobby:
            self._draw_lobby(surface, save, char)
            self.draw_buttons(surface)
            return

        draw_menu_background(surface)
        # thẻ người chơi
        draw_panel(surface, (24, 20, 400, 100))
        draw_text(surface, char.name, 26, config.WHITE, (44, 32), bold=True)
        draw_text(surface, f"LV. {save.player_level}", 22, config.ORANGE, (44, 74), bold=True)
        draw_currency(surface, save.data)

        # tiêu đề
        cx = 560
        draw_text(surface, "ĐẠI CHIẾN", 60, config.WHITE, (cx, 160), "midtop", True)
        draw_text(surface, "ROBOT", 130, config.CYAN, (cx, 215), "midtop", True)
        draw_panel(surface, (cx - 230, 375, 460, 56), border=config.CYAN)
        draw_text(surface, "BẢO VỆ TRÁI ĐẤT", 32, config.CYAN, (cx, 403), "center", True)

        # robot trên bệ
        pygame.draw.ellipse(surface, (20, 60, 100), (80, 560, 330, 60))
        pygame.draw.ellipse(surface, config.CYAN, (80, 560, 330, 60), 3)
        pose = make_pose(self.t, moving=False)
        sprite_drawn = char.id == "ax07" and draw_character_sprite(
            surface, "ax07", "dung_thang.png", (245, 565), 350
        )
        if char.id in RIGS:
            draw_mech(surface, char.id, (245, 565), 350, self.t)
        elif not sprite_drawn:
            draw_robot(surface, (245, 565 - 80 * 1.9 + math.sin(self.t * 2) * 3),
                       pose, char.color, scale=1.9)

        self.draw_buttons(surface)

    def _draw_profile(self, surface, save, char):
        lobby = self.lobby
        avatar = lobby.rect(54, 49, 128, 128)
        surface.blit(_portrait(char.id, tuple(char.color), avatar.width), avatar)
        name_box = lobby.rect(198, 49, 165, 53)
        size = round(25 * lobby.scale)
        while size > 1 and get_font(size, True).size(char.name)[0] > name_box.width:
            size -= 1
        draw_text(surface, char.name, size, config.WHITE, name_box.center, "center", True)

        xp = save.data["xp"] % 100
        draw_text(surface, f"Cấp {save.player_level}", round(21 * lobby.scale),
                  (255, 202, 65), lobby.pt(211, 123), "midleft", True)
        draw_text(surface, f"{xp}/100 XP", round(18 * lobby.scale),
                  (147, 234, 255), lobby.pt(400, 123), "midright", True)
        if xp:
            end = 214 + 185 * xp / 100
            points = [(214, 143), (end, 143), (end - 7, 153), (207, 153)]
            pygame.draw.polygon(surface, (28, 223, 255), [lobby.pt(*p) for p in points])

    def _draw_lobby(self, surface, save, char):
        lobby = self.lobby
        lobby.draw(surface)
        self._draw_profile(surface, save, char)
        draw_text(surface, f"{save.data['coins']:,}", int(36 * lobby.scale),
                  config.WHITE, lobby.pt(1550, 68), "midright", True)
        draw_text(surface, f"{save.data['gems']:,}", int(36 * lobby.scale),
                  config.WHITE, lobby.pt(1550, 144), "midright", True)
        x, y = lobby.pt(*PEDESTAL_REF)
        bob = math.sin(self.t * 2) * 3
        sprite_drawn = char.id == "ax07" and draw_character_sprite(
            surface, "ax07", "dung_thang.png", (x, y + bob), 360
        )
        if char.id in RIGS:
            draw_mech(surface, char.id, (x, y), 360, self.t)
        elif not sprite_drawn:
            draw_robot(surface, (x, y - 80 * 1.8 + bob), make_pose(self.t),
                       char.color, scale=1.8)
