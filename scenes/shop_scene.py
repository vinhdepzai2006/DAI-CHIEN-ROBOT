"""Chọn sản phẩm để xem trên bệ trưng bày, mua bằng xu hoặc kim cương."""
from functools import partial

import pygame

from scenes.list_scene import ListScene, TABS
from ui import shop
from ui.button import HotspotButton


class ShopScene(ListScene):
    title = "CỬA HÀNG"

    def __init__(self, manager):
        self.selected = None
        self.elapsed = 0.0
        super().__init__(manager)

    def set_tab(self, key):
        if key != self.tab:
            self.selected = None
            self.message_t = 0
            super().set_tab(key)

    def get_rows(self, tab):
        db, data = self.game.db, self.game.save.data
        catalog = {"weapons": db.weapons, "items": db.consumables, "characters": db.characters}
        owned = data[f"owned_{tab}"] if tab != "items" else ()
        return [
            {
                "id": key, "title": product["name"], "product": product,
                "owned": key in owned, "count": data["consumables"].get(key, 0),
                "on_click": partial(self._buy, tab, key, product),
            }
            for key, product in catalog[tab].items()
        ]

    def rebuild(self):
        self.rows = self.get_rows(self.tab)
        if self.selected is None:
            self.selected = next((i for i, row in enumerate(self.rows) if not row["owned"]), 0)
        self.buttons = [
            HotspotButton(rect, partial(self.set_tab, key))
            for (key, _), rect in zip(TABS, shop.TAB_RECTS)
        ]
        self.buttons.append(HotspotButton(shop.BACK, partial(self.manager.change, "main_menu")))
        self.cards = shop.card_rects(len(self.rows))
        for index, rect in enumerate(self.cards):
            self.buttons.append(HotspotButton(rect, partial(self._select, self.tab, index)))
        if self.rows:
            self.buttons.append(HotspotButton(shop.ACTION, self._checkout))

    def _select(self, tab, index):
        if tab == self.tab:
            self.selected = index
            self.message_t = 0

    def _checkout(self):
        row = self.rows[self.selected]
        if row["owned"]:
            self.manager.change("inventory")
            self.manager.current.set_tab(self.tab)
        else:
            row["on_click"]()

    def _buy(self, tab, key, product):
        save = self.game.save
        if tab != "items" and key in save.data[f"owned_{tab}"]:
            return
        price, currency = product["price"], product["currency"]
        if not save.spend(price, currency):
            unit = "kim cương" if currency == "gem" else "xu"
            self.say(f"Còn thiếu {price - save.balance(currency):,} {unit}")
            return
        if tab == "items":
            counts = save.data["consumables"]
            counts[key] = counts.get(key, 0) + 1
        else:
            save.data[f"owned_{tab}"].append(key)
        save.save()
        self.say("Mua thành công!")
        self.rebuild()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.manager.change("main_menu")
            return True
        return super().handle_event(event)

    def update(self, dt):
        super().update(dt)
        self.elapsed += dt

    def draw(self, surface):
        shop.draw_header(surface, self.title, self.game.save.data)
        shop.draw_catalog(surface, TABS, self.tab, self.rows, self.cards, self.selected)
        if self.rows:
            row = self.rows[self.selected]
            shop.draw_preview(surface, row, self.tab, self.elapsed)
            shop.draw_checkout(surface, row, self.message if self.message_t else "")
