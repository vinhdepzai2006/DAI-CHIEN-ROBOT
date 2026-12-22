"""Đọc toàn bộ dữ liệu tĩnh (vũ khí, vật phẩm, nhân vật, kẻ địch, màn chơi) từ thư mục data/."""
import json

import config


def _load(name):
    with open(config.DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


class Database:
    def __init__(self):
        self.weapons = _load("weapons.json")
        self.consumables = _load("items.json")
        self.characters = _load("characters.json")
        self.enemies = _load("enemies.json")
        self.levels = _load("levels.json")

    def get_level(self, level_id):
        for lv in self.levels:
            if lv["id"] == level_id:
                return lv
        raise KeyError(f"Không có màn {level_id}")

    @property
    def level_count(self):
        return len(self.levels)
