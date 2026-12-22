"""Cài đặt: camera pose tracking, toàn màn hình, âm lượng, xoá dữ liệu."""
import importlib.util

import pygame

import config
from core.save_manager import COMBAT_DEFAULTS
from core.scene_manager import Scene
from ui.background import draw_settings_background, settings_rect
from ui.button import Button, HotspotButton
from ui.draw_utils import draw_text


class SettingsScene(Scene):
    GROUPS = (
        ("player", "NHÂN VẬT", (62, 226, 255)),
        ("enemy", "QUÁI", (255, 185, 72)),
        ("boss", "BOSS", (255, 105, 136)),
    )
    STATS = (("hp", "Máu tối đa"), ("damage", "Sức mạnh"))
    MIN_PERCENT, MAX_PERCENT, STEP = 10, 300, 10

    def __init__(self, manager):
        super().__init__(manager)
        self.combat = False
        self.msg = ""
        self.confirm_reset = False
        self.rebuild()

    @property
    def s(self):
        return self.game.save.data["settings"]

    def toggle_pose(self):
        if not self.s["use_pose"]:
            missing = [m for m in ("cv2", "mediapipe") if importlib.util.find_spec(m) is None]
            if missing:
                self.msg = "Chưa cài opencv-python / mediapipe. Xem README (requirements-tracking.txt)."
                return
        self.s["use_pose"] = not self.s["use_pose"]
        if self.s["use_pose"]:
            self.game.start_pose()
        else:
            self.game.stop_pose()
        self.apply()

    def toggle_fullscreen(self):
        self.s["fullscreen"] = not self.s["fullscreen"]
        self.game.apply_display()
        self.apply()

    def change_volume(self, key, delta):
        self.s[key] = round(max(0.0, min(1.0, self.s[key] + delta)), 1)
        self.game.audio.set_volumes(self.s["music"], self.s["sfx"])
        self.apply()

    def reset(self):
        if not self.confirm_reset:
            self.confirm_reset = True
            self.msg = "Bấm lần nữa để XOÁ toàn bộ tiến độ."
        else:
            self.game.save.reset()
            self.confirm_reset = False
            self.msg = "Đã xoá dữ liệu."
        self.rebuild()

    def apply(self):
        self.confirm_reset = False
        self.msg = ""
        self.game.save.save()
        self.rebuild()

    def switch_page(self):
        self.combat = not self.combat
        self.confirm_reset = False
        self.msg = ""
        self.rebuild()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.combat:
                self.switch_page()
            else:
                self.manager.change("main_menu")
            return True
        return super().handle_event(event)

    def adjust(self, key, delta):
        self.s[key] = max(self.MIN_PERCENT, min(self.MAX_PERCENT, self.s[key] + delta))
        self.apply()

    def restore_combat(self):
        self.s.update(COMBAT_DEFAULTS)
        self.apply()

    def rows(self):
        for i, (group, _, color) in enumerate(self.GROUPS):
            for j, (stat, label) in enumerate(self.STATS):
                yield f"{group}_{stat}", label, color, 260 + i * 380, 319 + j * 125

    def rebuild(self):
        self.buttons = []
        if self.combat:
            for key, _, _, x, y in self.rows():
                for sign, label in ((-1, "−"), (1, "+")):
                    delta = sign * self.STEP
                    self.buttons.append(Button(
                        (x + sign * 122 - 24, y - 24, 48, 48), label,
                        lambda k=key, d=delta: self.adjust(k, d), 30,
                        enabled=self.MIN_PERCENT <= self.s[key] + delta <= self.MAX_PERCENT,
                    ))
            self.buttons.append(Button((905, 640, 305, 56), "Khôi phục mặc định", self.restore_combat, 21))
            self.buttons.append(HotspotButton(settings_rect(33, 838, 302, 76), self.switch_page))
            return
        controls = (
            ((1308, 211, 240, 65), self.toggle_pose),
            ((1308, 320, 240, 65), self.toggle_fullscreen),
            ((820, 427, 78, 64), lambda: self.change_volume("music", -0.1)),
            ((1478, 427, 82, 64), lambda: self.change_volume("music", 0.1)),
            ((820, 529, 78, 64), lambda: self.change_volume("sfx", -0.1)),
            ((1478, 529, 82, 64), lambda: self.change_volume("sfx", 0.1)),
            ((1116, 628, 442, 82), self.reset),
            ((33, 838, 302, 76), lambda: self.manager.change("main_menu")),
        )
        self.buttons.extend(
            HotspotButton(settings_rect(*rect), callback)
            for rect, callback in controls
        )
        self.buttons.append(Button((418, 637, 444, 62), "CHỈ SỐ CHIẾN ĐẤU   »", self.switch_page, 25, primary=True))

    def draw(self, surface):
        draw_settings_background(surface)
        if self.combat:
            self.draw_combat(surface)
            self.draw_buttons(surface)
            return
        self._draw_toggle(surface, (1308, 211, 240, 65), self.s["use_pose"])
        self._draw_toggle(surface, (1308, 320, 240, 65), self.s["fullscreen"])
        self._draw_volume(surface, "music", 449)
        self._draw_volume(surface, "sfx", 551)
        if self.msg:
            draw_text(
                surface,
                self.msg,
                max(14, round(20 * config.HEIGHT / 941)),
                config.ORANGE,
                settings_rect(836, 807, 0, 0).topleft,
                "center",
            )
        self.draw_buttons(surface)

    def draw_combat(self, surface):
        pygame.draw.rect(surface, (3, 17, 34), (48, 136, 1184, 430), border_radius=12)
        draw_text(surface, "CHỈ SỐ CHIẾN ĐẤU", 28, config.WHITE, (640, 166), "center", True)
        for i, (_, title, color) in enumerate(self.GROUPS):
            x = 260 + i * 380
            rect = pygame.Rect(x - 176, 198, 352, 342)
            pygame.draw.rect(surface, (10, 34, 55), rect, border_radius=18)
            pygame.draw.rect(surface, color, rect, 2, border_radius=18)
            draw_text(surface, title, 25, color, (x, 231), "center", True)
        for key, label, color, x, y in self.rows():
            value = self.s[key]
            draw_text(surface, label, 20, (190, 213, 233), (x, y - 41), "center")
            draw_text(surface, f"{value}%", 33, config.WHITE, (x, y), "center", True)
            track = pygame.Rect(x - 146, y + 40, 292, 9)
            pygame.draw.rect(surface, (37, 66, 90), track, border_radius=5)
            track.width = round(track.width * value / self.MAX_PERCENT)
            pygame.draw.rect(surface, color, track, border_radius=5)
        pygame.draw.rect(surface, (5, 27, 48), (295, 647, 567, 44), border_radius=22)
        draw_text(surface, "100% là chỉ số gốc  •  Tự lưu và áp dụng từ trận sau",
                  19, config.WHITE, (578, 669), "center", True)

    @staticmethod
    def _draw_toggle(surface, reference_rect, enabled):
        rect = settings_rect(*reference_rect)
        fill = (5, 84, 94) if enabled else (5, 28, 45)
        edge = (64, 245, 205) if enabled else (112, 158, 188)
        pygame.draw.rect(surface, fill, rect, border_radius=rect.height // 2)
        pygame.draw.rect(surface, edge, rect, 2, border_radius=rect.height // 2)
        scale = config.HEIGHT / 941
        knob_radius = max(10, round(24 * scale))
        knob_x = rect.right - knob_radius - 5 if enabled else rect.left + knob_radius + 5
        pygame.draw.circle(surface, (225, 240, 250), (knob_x, rect.centery), knob_radius)
        pygame.draw.circle(surface, (100, 220, 255), (knob_x, rect.centery), knob_radius, 2)
        label_x = rect.centerx - round(50 * scale) if enabled else rect.centerx + round(50 * scale)
        draw_text(
            surface,
            "BẬT" if enabled else "TẮT",
            max(16, round(30 * scale)),
            config.WHITE,
            (label_x, rect.centery),
            "center",
            True,
        )

    def _draw_volume(self, surface, key, y):
        value = self.s[key]
        track = settings_rect(932, y, 396, 21)
        pygame.draw.rect(surface, (15, 44, 62), track, border_radius=track.height // 2)
        filled_width = round(track.width * value)
        if filled_width:
            fill = pygame.Rect(track.x, track.y, filled_width, track.height)
            pygame.draw.rect(surface, config.CYAN, fill, border_radius=track.height // 2)
        knob_x = min(track.right - track.height // 2, track.x + filled_width)
        pygame.draw.circle(
            surface, (225, 240, 250), (knob_x, track.centery), max(5, track.height // 2)
        )
        draw_text(
            surface,
            f"{int(value * 100)}%",
            max(14, round(22 * config.HEIGHT / 941)),
            config.WHITE,
            settings_rect(1382, y, 0, 21).midleft,
            "midleft",
            True,
        )
