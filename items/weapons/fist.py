"""Đấm: sát thương cận chiến theo vùng phía trước."""


def describe(data):
    return f"Đấm | Sát thương {data['damage']} | Tầm {data.get('range', 76)} | Hồi {data['cooldown']}s"
