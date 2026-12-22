from levels.base_level import BaseLevel
from levels.level_01 import Level01
from levels.level_02 import Level02
from levels.level_03 import Level03
from levels.level_04 import Level04
from levels.level_05 import Level05

LEVEL_CLASSES = {1: Level01, 2: Level02, 3: Level03, 4: Level04, 5: Level05}


class LevelManager:
    def __init__(self, db):
        self.db = db

    def load(self, level_id):
        data = self.db.get_level(level_id)
        return LEVEL_CLASSES.get(level_id, BaseLevel)(data)
