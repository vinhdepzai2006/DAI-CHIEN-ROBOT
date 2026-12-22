import config
from levels.base_level import BaseLevel


class Level02(BaseLevel):
    """Sa mạc cát đỏ."""
    sky_top, sky_bottom = (90, 30, 50), (240, 150, 70)
    ground_color, ground_line = (120, 60, 40), (255, 200, 90)
    world_width = config.WIDTH * 3
    BACKGROUND_LAYERS = (
        ("01_bau_troi.png", 0.08),
        ("02_vach_nui_xa.png", 0.2),
        ("03_tram_khai_thac.png", 0.45),
        ("04_doi_cat_va_cong_trinh_gan.png", 0.75),
        ("05_mat_dat.png", 1.0),
    )

    def __init__(self, data):
        super().__init__(data)
        layers_dir = config.ASSETS_DIR / "images" / "backgrounds" / "lv2"
        self._load_background_layers(layers_dir, self.BACKGROUND_LAYERS)
