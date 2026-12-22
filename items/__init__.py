"""Điểm vào duy nhất để mô tả / dùng vật phẩm. Thêm loại vật phẩm mới: tạo file trong
items/weapons hoặc items/consumables rồi đăng ký ở đây."""
from items.base_item import price_text  # noqa: F401
from items.consumables import heal
from items.weapons import fist, gun, sword

_WEAPON_TYPES = {"fist": fist, "sword": sword, "gun": gun}
_CONSUMABLE_TYPES = {"heal": heal}


def describe(data):
    t = data.get("type")
    module = _WEAPON_TYPES.get(t) or _CONSUMABLE_TYPES.get(t)
    return module.describe(data) if module else ""


def use_consumable(robot, data):
    _CONSUMABLE_TYPES[data["type"]].apply(robot, data)
