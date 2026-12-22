import config
from levels.base_level import BaseLevel


class Level03(BaseLevel):
    """Căn cứ ngầm: ống dẫn và đèn báo."""
    sky_top, sky_bottom = (12, 20, 24), (30, 50, 52)
    ground_color, ground_line = (24, 36, 38), (90, 255, 160)
    ground_y = 500
    world_width = config.WIDTH * 3
    BACKGROUND_LAYERS = (
        ("01_vach_hang.png", 0.08),
        ("02_cua_thep_va_hanh_lang.png", 0.2),
        ("03_lo_phan_ung.png", 0.45),
        ("04_duong_ong_va_may_moc.png", 0.75),
        ("05_san_thep.png", 1.0),
    )

    def __init__(self, data):
        super().__init__(data)
        layers_dir = config.ASSETS_DIR / "images" / "backgrounds" / "lv3"
        self._load_background_layers(layers_dir, self.BACKGROUND_LAYERS)
