"""Chọn màn chơi (5 màn). Màn sau mở khoá khi thắng màn trước."""
import pygame

import config
from core.scene_manager import Scene
from ui.background import draw_level_select_background, level_select_rect
from ui.button import Button, HotspotButton
from ui.draw_utils import draw_currency


class LevelSelectScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        unlocked = self.game.save.data["unlocked_level"]
        play_buttons = (
            (92, 627, 243, 68),
            (405, 627, 243, 68),
            (719, 627, 243, 68),
            (1032, 627, 243, 68),
            (1348, 627, 243, 68),
        )
        for lv, rect in zip(self.game.db.levels, play_buttons):
            ok = lv["id"] <= unlocked
            callback = lambda lid=lv["id"]: manager.change("story", level_id=lid)
            if ok:
                self.buttons.append(Button(
                    level_select_rect(*rect), "CHƠI", callback, 26
                ))
            else:
                self.buttons.append(HotspotButton(level_select_rect(*rect), None))

        self.buttons.extend((
            HotspotButton(
                level_select_rect(34, 823, 285, 80),
                lambda: manager.change("main_menu"),
            ),
            HotspotButton(
                level_select_rect(1256, 823, 385, 80),
                lambda: manager.change("tutorial"),
            ),
            HotspotButton(
                level_select_rect(1574, 45, 66, 52),
                lambda: manager.change("shop"),
            ),
            HotspotButton(
                level_select_rect(1574, 123, 66, 52),
                lambda: manager.change("shop"),
            ),
        ))

    def draw(self, surface):
        draw_level_select_background(surface)
        draw_currency(surface, self.game.save.data)
        self.draw_buttons(surface)
