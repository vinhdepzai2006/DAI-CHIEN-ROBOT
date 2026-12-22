"""Kho đồ: trang bị vũ khí, xem vật phẩm đang có, chọn nhân vật."""
import items
from scenes.list_scene import ListScene


class InventoryScene(ListScene):
    title = "KHO ĐỒ"

    def _set(self, key, value):
        self.game.save.data[key] = value
        self.game.save.save()

    def get_rows(self, tab):
        db, data = self.game.db, self.game.save.data
        rows = []
        if tab == "weapons":
            for wid in data["owned_weapons"]:
                w = db.weapons[wid]
                on = data["equipped_weapon"] == wid
                rows.append({"title": w["name"], "desc": w["desc"], "info": items.describe(w),
                             "btn_text": "ĐANG DÙNG" if on else "TRANG BỊ", "btn_enabled": not on,
                             "on_click": (lambda wid=wid: self._set("equipped_weapon", wid))})
        elif tab == "items":
            for cid, it in db.consumables.items():
                n = data["consumables"].get(cid, 0)
                if n > 0:
                    rows.append({"title": it["name"], "desc": it["desc"], "info": items.describe(it),
                                 "btn_text": f"x{n}", "btn_enabled": False, "on_click": lambda: None})
        else:
            for chid in data["owned_characters"]:
                ch = db.characters[chid]
                on = data["selected_character"] == chid
                rows.append({"title": f"{ch['name']}  ({ch['role']})", "desc": ch["desc"],
                             "info": f"HP {ch['hp']} | Tốc độ {ch['speed']}",
                             "btn_text": "ĐANG CHỌN" if on else "CHỌN", "btn_enabled": not on,
                             "on_click": (lambda chid=chid: self._set("selected_character", chid))})
        return rows
