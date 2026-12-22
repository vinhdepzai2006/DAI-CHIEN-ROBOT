import config
from levels.base_level import BaseLevel


class Level01(BaseLevel):
    """Thành phố tương lai ban đêm."""
    sky_top, sky_bottom = (6, 10, 36), (30, 70, 150)
    world_width = config.WIDTH * 3
    BACKGROUND_LAYERS = (
        ("sky.png", 0.08),
        ("city_far.png", 0.2),
        ("city_mid.png", 0.45),
        ("city_near.png", 0.75),
        ("ground.png", 1.0),
    )

    def __init__(self, data):
        super().__init__(data)
        layers_dir = config.ASSETS_DIR / "images" / "backgrounds" / "Lv1"
        self._load_background_layers(layers_dir, self.BACKGROUND_LAYERS)

