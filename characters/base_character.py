from characters.skills import create_skill


class BaseCharacter:
    """Lớp cha của mọi nhân vật. Chỉ số lấy từ data/characters.json,
    mỗi nhân vật con chỉ khai báo phần nội tại (passive) riêng."""
    damage_taken_mult = 1.0
    damage_dealt_mult = 1.0
    cooldown_mult = 1.0

    def __init__(self, char_id, data):
        self.id = char_id
        self.name = data["name"]
        self.role = data.get("role", "")
        self.max_hp = data["hp"]
        self.speed = data["speed"]
        self.color = tuple(data["color"])
        self.skills = [create_skill(s) for s in data["skills"]]
