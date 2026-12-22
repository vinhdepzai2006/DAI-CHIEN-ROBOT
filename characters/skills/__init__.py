"""Đăng ký kỹ năng. Thêm kỹ năng mới: tạo file, import và thêm vào SKILLS."""
from .heal_pulse import HealPulse
from .laser_beam import LaserBeam
from .overdrive import Overdrive
from .shield import Shield

SKILLS = {cls.id: cls for cls in (Shield, LaserBeam, HealPulse, Overdrive)}


def create_skill(skill_id):
    return SKILLS[skill_id]()
