import config
from levels.base_level import BaseLevel


class Level05(BaseLevel):
    """Hạm đội mẹ: báo động đỏ."""
    ground_y = 545
    sky_top, sky_bottom = (30, 4, 10), (90, 20, 30)
    ground_color, ground_line = (36, 12, 16), (255, 70, 70)
    world_width = config.WIDTH * 3
    BACKGROUND_LAYERS = (
        ("01_tinh_van.png", 0.08),
        ("02_chien_ham_xa.png", 0.2),
        ("03_vach_ham_tau.png", 0.45),
        ("04_tru_do_va_lo_nang_luong.png", 0.75),
        ("05_san_dau_truong.png", 1.0),
    )

    def __init__(self, data):
        super().__init__(data)
        layers_dir = config.ASSETS_DIR / "images" / "backgrounds" / "lv5"
        self._load_background_layers(layers_dir, self.BACKGROUND_LAYERS)
