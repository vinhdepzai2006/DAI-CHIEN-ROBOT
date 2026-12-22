"""Tiện ích chung cho vật phẩm / vũ khí."""


def price_text(data):
    price = data.get("price", 0)
    if price <= 0:
        return "Miễn phí"
    return f"{price} " + ("kim cương" if data.get("currency") == "gem" else "xu")
