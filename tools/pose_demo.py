"""Demo riêng để thử pose tracking mà không cần vào game.
Chạy:  python -m tools.pose_demo      (R: căn lại vị trí, Esc: thoát)"""
import pygame

import config
from entities.robot_renderer import draw_robot
from tracking.pose_controller import PoseController
from ui.draw_utils import draw_text
from ui.hud import draw_pose_panel


def main():
    pygame.init()
    screen = pygame.display.set_mode((900, 600))
    pygame.display.set_caption("Demo Pose Tracking")
    clock = pygame.time.Clock()
    pose = PoseController(config.CAMERA_INDEX)
    pose.start()
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                pose.recalibrate()
        screen.fill((8, 16, 36))
        state = pose.get_state()
        if state:
            draw_robot(screen, (250, 300), state["joints"], (210, 215, 230), scale=1.8)
        draw_pose_panel(screen, pose, 384, right=880, top=60)
        pygame.display.flip()
        clock.tick(30)
    pose.stop()
    pygame.quit()


if __name__ == "__main__":
    main()
