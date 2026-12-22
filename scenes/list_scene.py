"""Lớp cha cho Shop và Kho đồ: có các tab, danh sách hàng, nút ở mỗi hàng."""
import pygame

import config
from characters import create_character
from core.scene_manager import Scene
from entities.mech_renderer import RIGS, draw_mech
from entities.robot_renderer import draw_character_sprite, draw_robot, make_pose
from ui.background import draw_inventory_background, draw_menu_background, inventory_rect
from ui.button import Button, HotspotButton
from ui.draw_utils import draw_currency, draw_panel, draw_text

TABS = [("weapons", "VŨ KHÍ"), ("items", "VẬT PHẨM"), ("characters", "NHÂN VẬT")]
INVENTORY_TABS = [
    ("characters", (805, 211, 240, 70)),
    ("weapons", (1055, 211, 240, 70)),
    ("items", (1305, 211, 245, 70)),
]
INVENTORY_SLOTS = [
    (805 + column * 190, 315 + row * 165, 170, 140)
    for row in range(3)
    for column in range(4)
]


class ListScene(Scene):
    title = ""

    def __init__(self, manager):
        super().__init__(manager)
        self.tab = TABS[0][0]
        self.preview_time = 0.0
        self.message, self.message_t = "", 0.0
        self.rows = []
        self.rebuild()

    def get_rows(self, tab):
        """Trả về list dict: title, desc, info, btn_text, btn_enabled, on_click."""
        raise NotImplementedError

    def say(self, text):
        self.message, self.message_t = text, 2.5

    def set_tab(self, key):
        self.tab = key
        self.rebuild()

    def rebuild(self):
        self.buttons = []
        inventory = self.title == "KHO ĐỒ"
        if inventory:
            for key, rect in INVENTORY_TABS:
                self.buttons.append(HotspotButton(
                    inventory_rect(*rect), lambda k=key: self.set_tab(k)
                ))
            self.buttons.append(HotspotButton(
                inventory_rect(24, 28, 285, 78),
                lambda: self.manager.change("main_menu"),
            ))
        else:
            for i, (key, label) in enumerate(TABS):
                self.buttons.append(Button(
                    (60 + i * 210, 100, 200, 48),
                    label,
                    (lambda k=key: self.set_tab(k)),
                    22,
                    primary=(key == self.tab),
                ))
            self.buttons.append(Button(
                (40, 640, 200, 56),
                "QUAY LẠI",
                lambda: self.manager.change("main_menu"),
            ))
        self.rows = self.get_rows(self.tab)
        for i, row in enumerate(self.rows):
            def cb(r=row):
                r["on_click"]()
                self.rebuild()

            if inventory and i < len(INVENTORY_SLOTS):
                x, y, width, _ = INVENTORY_SLOTS[i]
                rect = inventory_rect(x + 10, y + 100, width - 20, 30)
                self.buttons.append(Button(
                    rect, row["btn_text"], cb, 13, enabled=row["btn_enabled"]
                ))
            elif not inventory:
                self.buttons.append(Button(
                    (1010, 177 + i * 90, 190, 52),
                    row["btn_text"],
                    cb,
                    22,
                    enabled=row["btn_enabled"],
                ))

    def update(self, dt):
        self.preview_time += dt
        self.message_t = max(0.0, self.message_t - dt)

    def draw(self, surface):
        inventory = self.title == "KHO ĐỒ"
        if inventory:
            draw_inventory_background(surface)
            self._draw_inventory(surface)
        else:
            draw_menu_background(surface)
            draw_text(surface, self.title, 40, config.WHITE, (60, 30), bold=True)
            draw_currency(surface, self.game.save.data)
            for i, row in enumerate(self.rows):
                rect = pygame.Rect(60, 165 + i * 90, 1150, 78)
                draw_panel(surface, rect)
                draw_text(surface, row["title"], 26, config.WHITE, (rect.x + 20, rect.y + 8), bold=True)
                draw_text(surface, row["desc"], 18, config.GRAY, (rect.x + 20, rect.y + 40))
                draw_text(surface, row["info"], 18, config.CYAN, (rect.x + 20, rect.y + 58))
            if not self.rows:
                draw_text(surface, "Chưa có gì ở mục này.", 24, config.GRAY, (config.WIDTH // 2, 300), "center")
        if self.message_t > 0:
            draw_text(surface, self.message, 24, config.ORANGE, (config.WIDTH // 2, 660), "center", True)
        self.draw_buttons(surface)

    def _draw_inventory(self, surface):
        data = self.game.save.data
        character = create_character(data["selected_character"], self.game.db)
        x, y = inventory_rect(390, 775, 0, 0).topleft
        sprite_drawn = character.id == "ax07" and draw_character_sprite(
            surface, "ax07", "dung_thang_01.png", (x, y), 360
        )
        if character.id in RIGS:
            draw_mech(surface, character.id, (x, y), 360, self.preview_time)
        elif not sprite_drawn:
            scale = 1.9
            draw_robot(
                surface,
                (x, y - 80 * scale),
                make_pose(),
                character.color,
                scale=scale,
            )
        draw_text(
            surface,
            f"{data['coins']:,}",
            20,
            config.WHITE,
            inventory_rect(1540, 38, 0, 0).topleft,
            "midright",
            True,
        )
        draw_text(
            surface,
            f"{data['gems']:,}",
            20,
            config.WHITE,
            inventory_rect(1540, 98, 0, 0).topleft,
            "midright",
            True,
        )
        for index, row in enumerate(self.rows[:len(INVENTORY_SLOTS)]):
            x, y, width, height = INVENTORY_SLOTS[index]
            rect = inventory_rect(x, y, width, height)
            center_x = rect.centerx
            draw_text(
                surface,
                self._shorten(row["title"], 15),
                14,
                config.WHITE,
                (center_x, rect.y + 12),
                "midtop",
                True,
            )
            draw_text(
                surface,
                self._shorten(row["desc"], 19),
                12,
                config.GRAY,
                (center_x, rect.y + 39),
                "midtop",
            )
            draw_text(
                surface,
                self._shorten(row["info"], 20),
                12,
                config.CYAN,
                (center_x, rect.y + 56),
                "midtop",
            )
        if not self.rows:
            draw_text(
                surface,
                "Chưa có vật phẩm",
                20,
                config.GRAY,
                inventory_rect(1180, 550, 0, 0).topleft,
                "center",
            )

    @staticmethod
    def _shorten(text, limit):
        text = " ".join(str(text).split())
        if len(text) > limit:
            return text[:limit - 3].rstrip() + "..."
        return text
