"""Vật phẩm hồi máu."""


def apply(robot, data):
    robot.heal(data["amount"])


def describe(data):
    return f"Hồi {data['amount']} máu"
