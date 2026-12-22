"""Quản lý các màn hình (scene): menu, shop, kho đồ, đang chơi...
Mỗi scene là 1 class kế thừa Scene, nằm trong thư mục scenes/."""


class Scene:
    def __init__(self, manager):
        self.manager = manager
        self.game = manager.game
        self.buttons = []

    def on_enter(self):
        pass

    def on_exit(self):
        pass

    def handle_event(self, event):
        for b in list(self.buttons):
            if b.handle_event(event):
                return True
        return False

    def update(self, dt):
        pass

    def draw(self, surface):
        pass

    def draw_buttons(self, surface):
        for b in self.buttons:
            b.draw(surface)


class SceneManager:
    def __init__(self, game):
        self.game = game
        self._registry = {}
        self.current = None

    def register(self, name, scene_cls):
        self._registry[name] = scene_cls

    def change(self, name, **kwargs):
        if self.current is not None:
            self.current.on_exit()
        self.current = self._registry[name](self, **kwargs)
        self.current.on_enter()
