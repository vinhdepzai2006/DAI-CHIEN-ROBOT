import pygame

import config
from ui.fonts import get_font


class Button:
    def __init__(self, rect, text, callback=None, font_size=26, primary=False, enabled=True):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.callback = callback
        self.font_size = font_size
        self.primary = primary
        self.enabled = enabled

    def handle_event(self, event):
        if (self.enabled and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.rect.collidepoint(event.pos)):
            if self.callback:
                self.callback()
            return True
        return False

    def draw(self, surface):
        hover = self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())
        if not self.enabled:
            fill, border, color = (24, 30, 44, 200), (70, 80, 100), config.GRAY
        elif self.primary:
            fill, border, color = ((150, 80, 10, 235) if hover else (110, 55, 10, 225)), config.ORANGE, (255, 230, 150)
        else:
            fill, border, color = ((20, 70, 120, 235) if hover else (10, 35, 75, 215)), config.CYAN, config.WHITE
        panel = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, fill, panel.get_rect(), border_radius=10)
        surface.blit(panel, self.rect.topleft)
        pygame.draw.rect(surface, border, self.rect, 3 if hover else 2, border_radius=10)
        img = get_font(self.font_size, True).render(self.text, True, color)
        surface.blit(img, img.get_rect(center=self.rect.center))


class HotspotButton(Button):
    """Vùng bấm trong suốt cho nút đã được vẽ sẵn trong ảnh nền."""

    def __init__(self, rect, callback):
        super().__init__(rect, "", callback)

    def draw(self, surface):
        pass
