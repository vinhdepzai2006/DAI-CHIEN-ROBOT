import pygame

import config
from .base_skill import BaseSkill


class LaserBeam(BaseSkill):
    id, name = "laser_beam", "Tia Laser"
    desc = "Tia xuyên thủng mọi kẻ địch phía trước"
    color = (255, 80, 80)
    damage = 70
    length = 800

    def activate(self, robot, scene):
        x0 = robot.x
        x1 = robot.x + robot.facing * self.length
        beam = pygame.Rect(min(x0, x1), robot.y - 140, self.length, 60)
        dmg = self.damage * robot.damage_mult()
        for e in scene.enemies:
            if beam.colliderect(e.rect):
                scene.damage_enemy(e, dmg)
        scene.beams.append([x0, robot.y - 105, x1, 0.2])
