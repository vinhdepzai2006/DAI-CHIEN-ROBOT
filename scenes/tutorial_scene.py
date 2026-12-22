import pygame

import config
from core.scene_manager import Scene
from entities.robot_renderer import draw_character_sprite
from ui.button import Button
from ui.draw_utils import draw_panel, draw_text

CYAN = (72, 225, 255)
MINT = (100, 242, 192)
GOLD = (255, 198, 87)
MUTED = (175, 199, 224)

KEYBOARD = (
    ("A / D", "Đi trái hoặc phải  •  Có thể dùng ← / →"),
    ("W / ↑", "Nhảy"),
    ("J / Space", "Giữ để đấm, chém hoặc bắn"),
    ("K / L", "Kỹ năng nhân vật theo ô đang có"),
    ("H", "Dùng bình hồi máu"),
    ("T", "Đổi dạng đấm, súng, kiếm"),
    ("C / Esc", "Đổi cỡ khung camera / Tạm dừng"),
)
CAMERA = (
    ("Di chuyển", "Trỏ đi phải, trỏ và giữa đi trái"),
    ("Tấn công", "Giơ thêm ngón cái hoặc chỉ giơ ngón cái"),
    ("Khiên", "Khép một tay, tay kia vẫn điều khiển"),
    ("Nhảy đánh", "Nắm hai tay và giơ hai ngón cái"),
    ("Hồi máu", "Chụm cái và trỏ trên mỗi tay"),
    ("Đổi dạng", "Ghép hai tay thành hình tam giác"),
    ("Bấm nút", "Trỏ vào nút rồi chụm cái và trỏ"),
)
SKILLS = (
    ("U", "Hai ngón trỏ hướng vào nhau", "Giơ hai ngón cái, co các ngón còn lại."),
    ("I", "Hai chữ V đối diện", "Giơ ngón cái, duỗi ngón trỏ và giữa."),
    ("O", "Hai tay tạo vòng tròn", "Chạm hai ngón trỏ ở trên, hai ngón cái ở dưới."),
)


def _controls(surface, x, title, rows, color):
    draw_panel(surface, (x, 109, 580, 337), (10, 30, 53, 245), (39, 74, 101), 18, 1)
    pygame.draw.rect(surface, color, (x + 22, 128, 5, 24), border_radius=2)
    draw_text(surface, title, 22, color, (x + 40, 140), "midleft", True)
    for i, (label, action) in enumerate(rows):
        y = 183 + i * 38
        rect = pygame.Rect(x + 20, y - 15, 121, 30)
        pygame.draw.rect(surface, (22, 53, 76), rect, border_radius=7)
        draw_text(surface, label, 17, color, rect.center, "center", True)
        draw_text(surface, action, 18, config.WHITE, (x + 158, y), "midleft")


class TutorialScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.buttons.append(Button((48, 643, 186, 52), "‹  QUAY LẠI", self.back, 21))
        self.page = pygame.Surface((config.WIDTH, config.HEIGHT))
        self.page.fill((4, 15, 32))
        for x in range(-720, config.WIDTH, 52):
            pygame.draw.line(self.page, (9, 28, 47), (x, 720), (x + 720, 0), 1)
        draw_text(self.page, "HƯỚNG DẪN", 40, config.WHITE, (48, 24), bold=True)
        draw_text(self.page, "Chọn bàn phím, camera hoặc kết hợp cả hai khi chơi.", 18, MUTED, (50, 73))
        self.page.set_clip((1020, 0, 210, 109))
        draw_character_sprite(self.page, "ax07", "dung_thang.png", (1125, 239), 225, -1)
        self.page.set_clip(None)
        _controls(self.page, 48, "BÀN PHÍM", KEYBOARD, CYAN)
        _controls(self.page, 652, "CAMERA", CAMERA, MINT)

        draw_text(self.page, "CHIÊU THEO DẠNG  /  AX-07", 21, GOLD, (48, 473), "midleft", True)
        draw_text(self.page, "Dạng kiếm có đủ 3 chiêu. Dạng đấm và súng dùng chiêu 1.",
                  17, MUTED, (1230, 473), "midright")
        for i, (key, title, detail) in enumerate(SKILLS):
            x = 48 + i * 400
            draw_panel(self.page, (x, 500, 384, 116), (14, 32, 53, 255), (69, 88, 106), 14, 1)
            pygame.draw.rect(self.page, GOLD, (x + 16, 514, 32, 28), border_radius=6)
            draw_text(self.page, key, 19, config.DARK, (x + 32, 528), "center", True)
            draw_text(self.page, f"CHIÊU {i + 1}", 16, GOLD, (x + 60, 528), "midleft", True)
            draw_text(self.page, title, 20, config.WHITE, (x + 16, 547), bold=True)
            draw_text(self.page, detail, 16, MUTED, (x + 16, 579))
        draw_text(self.page, "Giữ U, I, O hoặc giữ cử chỉ để tự lặp chiêu khi đòn trước kết thúc.",
                  19, CYAN, (1230, 656), "midright", True)

    def back(self):
        self.manager.change("main_menu")

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.back()
            return True
        return super().handle_event(event)

    def draw(self, surface):
        surface.blit(self.page, (0, 0))
        self.draw_buttons(surface)
