from .base_skill import BaseSkill


class Overdrive(BaseSkill):
    id, name = "overdrive", "Quá Tải"
    desc = "Nhân đôi sát thương trong 5 giây"
    color = (255, 170, 40)

    def activate(self, robot, scene):
        robot.overdrive_t = 5.0
