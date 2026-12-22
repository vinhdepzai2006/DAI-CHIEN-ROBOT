class BaseSkill:
    id = "skill"
    name = "Kỹ năng"
    desc = ""
    color = (0, 200, 255)

    def activate(self, robot, scene):
        raise NotImplementedError
