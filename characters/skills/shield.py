from .base_skill import BaseSkill


class Shield(BaseSkill):
    id, name = "shield", "Khiên"
    desc = "Bất tử 3 giây"
    color = (80, 200, 255)

    def activate(self, robot, scene):
        robot.shield_t = 3.0
        robot.invuln = max(robot.invuln, 3.0)
