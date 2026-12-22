"""Cảnh truyện mở đầu trước khi vào menu chính."""
from functools import lru_cache

import pygame

import config
from core.scene_manager import Scene
from ui.button import Button
from ui.draw_utils import draw_text, draw_wrapped


STORY = [
    (
        "NGƯỜI DẪN CHUYỆN",
        "Năm 2089, nhân loại đã dựng nên những thành phố công nghệ rực sáng. "
        "Từ quỹ đạo xa, một tín hiệu lạ bất ngờ làm tắt toàn bộ hệ thống phòng thủ.",
    ),
    (
        "NGƯỜI DẪN CHUYỆN",
        "Hạm đội máy móc ngoài hành tinh xuất hiện trên bầu trời. "
        "Từng đợt robot địch tràn xuống, nhắm thẳng vào lõi năng lượng của Trái Đất.",
    ),
    (
        "CHỈ HUY AN",
        "AX-07, cậu là đơn vị duy nhất còn hoạt động. Hãy bảo vệ thành phố "
        "và mở đường đến căn cứ của chúng!",
    ),
    (
        "AX-07",
        "Đã nhận lệnh. Khởi động vũ khí, kích hoạt lá chắn... "
        "Tôi sẽ không để Trái Đất thất thủ!",
    ),
    (
        "NGƯỜI DẪN CHUYỆN",
        "Cuộc phản công bắt đầu. Hãy chọn chiến binh, vượt qua từng màn chơi "
        "và đánh bại thủ lĩnh của hạm đội xâm lược.",
    ),
]

LEVEL_STORIES = {
    1: [
        (
            "CHỈ HUY AN",
            "Thành phố Tương Lai mất liên lạc sau khi tín hiệu lạ làm tê liệt "
            "hệ thống phòng thủ. AX-07, hãy chặn đợt robot đầu tiên!",
        ),
        (
            "AX-07",
            "Tôi đang tiến về lõi năng lượng. Đội cứu hộ cần thêm thời gian—"
            "tôi sẽ giữ vững tuyến phòng thủ!",
        ),
    ],
    2: [
        (
            "CHỈ HUY AN",
            "Dấu vết của hạm đội dẫn đến Sa Mạc Cát Đỏ. Kẻ địch đang lợi dụng "
            "bão cát để áp sát trạm tiếp vận.",
        ),
        (
            "AX-07",
            "Phát hiện đơn vị Titan giữa bão! Tôi sẽ dọn đường qua sa mạc "
            "trước khi chúng chiếm được trạm.",
        ),
    ],
    3: [
        (
            "CHỈ HUY AN",
            "Một nguồn năng lượng lớn đang phát ra từ Căn Cứ Ngầm. "
            "Hãy tìm đường xuống lòng đất và xác định kẻ điều khiển.",
        ),
        (
            "AX-07",
            "Guardian đang canh giữ lõi căn cứ. Tôi phải vượt qua nó "
            "để ngắt tín hiệu điều khiển bầy robot.",
        ),
    ],
    4: [
        (
            "CHỈ HUY AN",
            "Tín hiệu điều khiển đã rút lên Quỹ Đạo Không Gian. "
            "AX-07, khởi động tàu đánh chặn—đây là tuyến phòng thủ cuối.",
        ),
        (
            "AX-07",
            "Đã khóa mục tiêu. Titan cùng đội hộ tống đang chặn đường; "
            "tôi sẽ mở lối lên hạm đội mẹ.",
        ),
    ],
    5: [
        (
            "CHỈ HUY AN",
            "Hạm Đội Mẹ đang tiến vào quỹ đạo Trái Đất. Nếu lõi chỉ huy "
            "không bị phá hủy, cuộc xâm lược sẽ tiếp diễn.",
        ),
        (
            "AX-07",
            "Guardian và Titan cùng xuất hiện trong khoang chỉ huy. "
            "Đây là trận chiến cuối cùng—vì Trái Đất!",
        ),
    ],
}


@lru_cache(maxsize=1)
def _story_images():
    ui_dir = config.ASSETS_DIR / "images" / "ui"
    background = pygame.image.load(
        str(ui_dir / "Background_Cot_Truyen.png")
    ).convert()
    frame = pygame.image.load(str(ui_dir / "Khung _Truyen.png")).convert_alpha()
    return (
        pygame.transform.smoothscale(background, (config.WIDTH, config.HEIGHT)),
        pygame.transform.smoothscale(
            frame,
            (config.WIDTH, round(config.WIDTH * frame.get_height() / frame.get_width())),
        ),
    )


class StoryScene(Scene):
    def __init__(self, manager, level_id=None):
        super().__init__(manager)
        if level_id is not None and level_id not in LEVEL_STORIES:
            raise ValueError(f"Unknown story level: {level_id}")
        self.level_id = level_id
        self.story = STORY if level_id is None else LEVEL_STORIES[level_id]
        self.page = 0
        self.buttons.append(
            Button(
                (config.WIDTH - 190, 18, 165, 48),
                "BỎ QUA",
                self._skip,
                font_size=20,
            )
        )

    def _skip(self):
        if self.level_id is None:
            self.manager.change("main_menu")
        else:
            self.manager.change("gameplay", level_id=self.level_id)

    def _advance(self):
        if self.page + 1 == len(self.story):
            self._skip()
        else:
            self.page += 1

    def handle_event(self, event):
        if super().handle_event(event):
            return True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._skip()
                return True
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_RIGHT):
                self._advance()
                return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._advance()
            return True
        return False

    def draw(self, surface):
        background, frame = _story_images()
        surface.blit(background, (0, 0))
        frame_y = config.HEIGHT - frame.get_bounding_rect(min_alpha=16).bottom
        surface.blit(frame, (0, frame_y))

        title = "CỐT TRUYỆN" if self.level_id is None else f"CỐT TRUYỆN - MÀN {self.level_id}"
        draw_text(surface, title, 28, config.WHITE, (38, 28), bold=True)
        draw_text(
            surface,
            f"{self.page + 1}/{len(self.story)}",
            20,
            config.CYAN,
            (config.WIDTH - 38, 78),
            "topright",
            True,
        )
        speaker, dialogue = self.story[self.page]
        draw_text(
            surface,
            speaker,
            22,
            config.ORANGE,
            (config.WIDTH * 0.16, frame_y + frame.get_height() * 0.19),
            "center",
            bold=True,
        )
        draw_wrapped(
            surface,
            dialogue,
            22,
            config.WHITE,
            (config.WIDTH * 0.055, frame_y + frame.get_height() * 0.36),
            config.WIDTH * 0.86,
            line_gap=8,
        )
        prompt = (
            "Nhấn Space / Enter hoặc nhấp chuột để tiếp tục"
            if self.page + 1 < len(self.story)
            else (
                "Nhấn Space / Enter hoặc nhấp chuột để bắt đầu màn"
                if self.level_id is not None
                else "Nhấn Space / Enter hoặc nhấp chuột để vào menu"
            )
        )
        draw_text(
            surface,
            prompt,
            16,
            config.CYAN,
            (config.WIDTH - 78, config.HEIGHT - 55),
            "midright",
        )
        self.draw_buttons(surface)
