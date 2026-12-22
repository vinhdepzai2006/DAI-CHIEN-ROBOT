"""Lưu / đọc tiến độ người chơi (tiền, đồ, nhân vật, màn đã mở khoá, cài đặt)."""
import copy
import json

import config

COMBAT_DEFAULTS = {
    f"{group}_{stat}": 100
    for group in ("player", "enemy", "boss")
    for stat in ("hp", "damage")
}

DEFAULT_SAVE = {
    "coins": 1000,
    "gems": 20,
    "xp": 0,
    "owned_weapons": ["fist_basic", "sword_basic", "gun_basic"],
    "equipped_weapon": "sword_basic",
    "consumables": {"heal_small": 2},
    "owned_characters": ["ax07"],
    "selected_character": "ax07",
    "unlocked_level": 1,
    "settings": {
        "music": 0.7, "sfx": 0.8, "use_pose": True, "fullscreen": False,
        **COMBAT_DEFAULTS,
    },
}


class SaveManager:
    def __init__(self, path=None):
        self.path = path or config.SAVE_PATH
        self.data = self._load()
        obsolete = {"ax07_bao_kiem", "ax07_thien_quang"}
        owned = self.data["owned_weapons"]
        cleaned = [weapon_id for weapon_id in owned if weapon_id not in obsolete]
        changed = cleaned != owned
        if self.data["consumables"].pop("energy_cell", None) is not None:
            changed = True
        if "fist_basic" not in cleaned:
            cleaned.insert(0, "fist_basic")
            changed = True
        self.data["owned_weapons"] = cleaned
        if self.data["equipped_weapon"] in obsolete:
            self.data["equipped_weapon"] = "sword_basic"
            changed = True
        if changed:
            self.save()

    def _load(self):
        data = copy.deepcopy(DEFAULT_SAVE)
        try:
            with open(self.path, encoding="utf-8") as f:
                loaded = json.load(f)
            for key, value in loaded.items():
                if isinstance(value, dict) and isinstance(data.get(key), dict):
                    data[key].update(value)
                else:
                    data[key] = value
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        return data

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def reset(self):
        self.data = copy.deepcopy(DEFAULT_SAVE)
        self.save()

    # --- tiền tệ ---
    @staticmethod
    def _key(currency):
        return "gems" if currency == "gem" else "coins"

    def balance(self, currency="coin"):
        return self.data[self._key(currency)]

    def add(self, amount, currency="coin"):
        self.data[self._key(currency)] += int(amount)

    def spend(self, amount, currency="coin"):
        """Trừ tiền nếu đủ. Trả về True nếu thành công."""
        if self.balance(currency) < amount:
            return False
        self.data[self._key(currency)] -= int(amount)
        return True

    @property
    def player_level(self):
        return 1 + self.data["xp"] // 100
