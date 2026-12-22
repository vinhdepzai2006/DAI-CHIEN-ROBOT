"""Gom mọi nguồn điều khiển (bàn phím, pose tracking) về cùng một dạng ControlState,
để phần còn lại của game không cần biết người chơi đang dùng cách nào."""
import time
from dataclasses import dataclass

import pygame


@dataclass
class ControlState:
    move_x: float = 0.0
    jump: bool = False
    attack: bool = False
    skill1: bool = False
    skill2: bool = False
    form_skill1: bool = False
    form_skill2: bool = False
    form_skill3: bool = False
    joints: dict = None
    shield: bool = False        # bật khiên      (chỉ True đúng 1 khung khi bắt đầu cử chỉ)
    heal: bool = False          # hồi máu        (idem)
    transform: bool = False     # đổi dạng       (idem)
    gesture: str = None         # cử chỉ tay đang giữ, để hiển thị lên HUD


class KeyboardInput:
    """A/D, W, J điều khiển; K/L là kỹ năng nhân vật, U/I/O là chiêu theo dạng."""

    def get_state(self):
        k = pygame.key.get_pressed()
        move = int(bool(k[pygame.K_d] or k[pygame.K_RIGHT])) - int(bool(k[pygame.K_a] or k[pygame.K_LEFT]))
        return ControlState(
            move_x=float(move),
            jump=bool(k[pygame.K_w] or k[pygame.K_UP]),
            attack=bool(k[pygame.K_j] or k[pygame.K_SPACE]),
            skill1=bool(k[pygame.K_k]),
            skill2=bool(k[pygame.K_l]),
            form_skill1=bool(k[pygame.K_u]),
            form_skill2=bool(k[pygame.K_i]),
            form_skill3=bool(k[pygame.K_o]),
        )


class PoseInput:
    """Đọc cử chỉ tay từ HandController và đổi thành ControlState.
    - đi / bắn: True liên tục khi còn giữ cử chỉ
    - nhảy / khiên / hồi máu / đổi dạng: chỉ kích hoạt 1 lần khi VỪA làm cử chỉ (có thời gian chờ)"""
    COOLDOWN = {"heal": 1.5, "transform": 1.2, "jump": 0.0}
    JUMP_BUFFER = 0.25

    def __init__(self, controller):
        self.controller = controller
        self._prev = None
        self._shield_held = False
        self._last = {}
        self._jump_until = 0.0

    @property
    def status(self):
        return self.controller.status if self.controller else "Không có camera"

    def _pulse(self, name, pressed, now):
        if pressed and now - self._last.get(name, -99.0) >= self.COOLDOWN[name]:
            self._last[name] = now
            return True
        return False

    def get_state(self):
        data = self.controller.get_state() if self.controller else None
        gesture = data.get("gesture") if data else None
        rising = gesture != self._prev
        self._prev = gesture
        shield = bool(data and data.get("shield", gesture == "shield"))
        shield_pressed = shield and not self._shield_held
        self._shield_held = shield
        if not data:
            return ControlState()
        now = time.monotonic()
        if self._pulse("jump", rising and gesture == "jump", now):
            self._jump_until = now + self.JUMP_BUFFER
        return ControlState(
            move_x=data.get("move_x", 0.0), jump=now < self._jump_until, attack=data.get("attack", False),
            skill1=data.get("skill1", False), skill2=data.get("skill2", False),
            form_skill1=data.get("form_skill1", False),
            form_skill2=data.get("form_skill2", False),
            form_skill3=data.get("form_skill3", False), joints=data.get("joints"),
            shield=shield_pressed,
            heal=self._pulse("heal", rising and gesture == "heal", now),
            transform=self._pulse("transform", rising and gesture == "transform", now),
            gesture=gesture)


def merge(a, b):
    """Gộp hai nguồn: bàn phím (a) và pose (b). Có thể dùng cả hai cùng lúc."""
    return ControlState(
        move_x=a.move_x if abs(a.move_x) > 0.01 else b.move_x,
        jump=a.jump or b.jump, attack=a.attack or b.attack,
        skill1=a.skill1 or b.skill1, skill2=a.skill2 or b.skill2,
        form_skill1=a.form_skill1 or b.form_skill1,
        form_skill2=a.form_skill2 or b.form_skill2,
        form_skill3=a.form_skill3 or b.form_skill3,
        joints=b.joints or a.joints,
        shield=a.shield or b.shield, heal=a.heal or b.heal,
        transform=a.transform or b.transform, gesture=b.gesture or a.gesture)
