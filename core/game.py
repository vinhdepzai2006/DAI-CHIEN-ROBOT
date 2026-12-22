"""Vòng lặp chính của game."""
import os

import pygame

import config
from core.audio_manager import AudioManager
from core.database import Database
from core.save_manager import SaveManager
from core.scene_manager import SceneManager
from scenes.gameplay_scene import GameplayScene
from scenes.inventory_scene import InventoryScene
from scenes.level_select import LevelSelectScene
from scenes.main_menu import MainMenuScene
from scenes.settings_scene import SettingsScene
from scenes.shop_scene import ShopScene
from scenes.story_scene import StoryScene
from scenes.tutorial_scene import TutorialScene
from ui.hand_pointer import HandPointer


class Game:
    def __init__(self):
        os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "2")
        pygame.init()
        pygame.display.set_caption(config.TITLE)
        self.save = SaveManager()
        self.db = Database()
        self.audio = AudioManager()
        s = self.save.data["settings"]
        self.audio.set_volumes(s["music"], s["sfx"])
        self.screen = None
        self.apply_display()
        self.clock = pygame.time.Clock()
        self.running = True
        self.hand_pointer = HandPointer()
        self.pose = None            # HandController (camera + cử chỉ tay), chạy suốt từ lúc mở game
        self.cam_mode = 1           # khung camera: 0 ẩn, 1 nhỏ, 2 lớn (phím C)

        self.scenes = SceneManager(self)
        for name, cls in {
            "main_menu": MainMenuScene, "level_select": LevelSelectScene,
            "gameplay": GameplayScene, "inventory": InventoryScene,
            "shop": ShopScene, "settings": SettingsScene, "tutorial": TutorialScene,
            "story": StoryScene,
        }.items():
            self.scenes.register(name, cls)
        if s.get("use_pose") and not os.environ.get("DCR_NO_CAMERA"):
            self.start_pose()           # bật camera ngay khi mở game

    def apply_display(self):
        flags = pygame.SCALED
        if self.save.data["settings"].get("fullscreen"):
            flags |= pygame.FULLSCREEN
        try:
            self.screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT), flags)
        except pygame.error:   # một số máy/driver không hỗ trợ SCALED
            self.screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))

    # --- điều khiển bằng cử chỉ tay (camera) ---
    def start_pose(self):
        if os.environ.get("DCR_NO_CAMERA"):     # dùng khi chạy test / máy không có camera
            return
        if self.pose is None:
            from tracking.hand_controller import HandController
            self.pose = HandController(config.CAMERA_INDEX)
        self.pose.start()

    def stop_pose(self):
        self.hand_pointer.reset()
        if self.pose is not None:
            self.pose.stop()
            self.pose = None

    def draw_camera_overlay(self):
        """Khung camera + khung xương bàn tay, hiện ở mọi màn hình khi điều khiển bằng camera đang bật."""
        if not self.pose or isinstance(self.scenes.current, SettingsScene):
            return
        from ui.hud import draw_pose_panel, draw_shop_camera, pose_panel_height
        if isinstance(self.scenes.current, ShopScene):
            draw_shop_camera(self.screen, self.pose, self.cam_mode)
            return
        scene = self.scenes.current
        in_game = isinstance(scene, GameplayScene) and scene.state == "playing"
        width = {0: None, 1: 256, 2: 384}[self.cam_mode]
        if in_game:
            draw_pose_panel(self.screen, self.pose, width, legend=False)
        else:
            width = None if width is None else 192
            top = config.HEIGHT - 90 - (pose_panel_height(width, False) if width else 0)
            if width:
                panel = pygame.Rect(216 - width - 8, top, width + 16, pose_panel_height(width, False))
                if isinstance(scene, (StoryScene, TutorialScene)) or any(
                    panel.colliderect(button.rect) for button in scene.buttons
                ):
                    return
            draw_pose_panel(self.screen, self.pose, width, right=216, top=top, legend=False)

    def quit(self):
        self.running = False

    def run(self):
        self.scenes.change("story")
        while self.running:
            dt = min(self.clock.tick(config.FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_c and self.pose:
                    self.cam_mode = (self.cam_mode + 1) % 3
                else:
                    self.scenes.current.handle_event(event)
            if self.pose:
                state = self.pose.get_state() or {}
                self.hand_pointer.update(self.scenes.current, state.get("pointer"))
            self.scenes.current.update(dt)
            self.scenes.current.draw(self.screen)
            self.draw_camera_overlay()
            if self.pose and self.pose.available:
                self.hand_pointer.draw(self.screen, self.scenes.current)
            pygame.display.flip()
        self.stop_pose()
        self.save.save()
        pygame.quit()
