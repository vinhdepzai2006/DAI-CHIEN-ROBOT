import config
from levels.base_level import BaseLevel


class Level04(BaseLevel):
    """Quỹ đạo không gian: sao và hành tinh."""
    ground_y = 550
    sky_top, sky_bottom = (2, 2, 14), (14, 10, 44)
    ground_color, ground_line = (30, 30, 48), (150, 120, 255)
    world_width = config.WIDTH * 3
    BACKGROUND_LAYERS = (
        ("01_canh_sao.png", 0.08),
        ("02_trai_dat.png", 0.2),
        ("03_ve_tinh_va_ket_cau_xa.png", 0.45),
        ("04_ket_cau_tram_gan.png", 0.75),
        ("05_san_tram.png", 1.0),
    )

    def __init__(self, data):
        super().__init__(data)
        layers_dir = config.ASSETS_DIR / "images" / "backgrounds" / "lv4"
        self._load_background_layers(layers_dir, self.BACKGROUND_LAYERS)
