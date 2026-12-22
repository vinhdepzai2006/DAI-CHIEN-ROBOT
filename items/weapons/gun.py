"""Súng: bắn đạn bay thẳng (xử lý trong entities/robot.py)."""


def describe(data):
    return f"Súng | Sát thương {data['damage']} | Tốc độ đạn {data.get('projectile_speed', 900)} | Hồi {data['cooldown']}s"
