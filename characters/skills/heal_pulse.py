from .base_skill import BaseSkill


class HealPulse(BaseSkill):
    id, name = "heal_pulse", "Xung Hồi Phục"
    desc = "Hồi 40 máu"
    color = (90, 255, 140)

    def activate(self, robot, scene):
        robot.heal(40)
