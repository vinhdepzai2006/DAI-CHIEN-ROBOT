"""Kiếm: sát thương cận chiến theo vùng phía trước (xử lý trong entities/robot.py)."""


def describe(data):
    return f"Kiếm | Sát thương {data['damage']} | Tầm {data.get('range', 110)} | Hồi {data['cooldown']}s"
