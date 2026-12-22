import math

import pygame

import config
from entities.mech_renderer import RIGS, draw_mech
from entities.projectile import Projectile
from entities.shield_effect import draw_shield
from entities.robot_renderer import (
    ax07_special_animation_effect_frame,
    ax07_special_animation_duration,
    ax07_special_animation_frame,
    AX07_SLASH_FRAMES,
    draw_ax07_gatling_sprite,
    draw_ax07_special_sprite,
    draw_ax07_sword_sprite,
    draw_character_sprite,
    draw_robot,
    make_pose,
)


class Robot:
    """Robot của người chơi: di chuyển, tấn công, kỹ năng, nhận sát thương."""
    SWING_TIME = 0.2
    AX07_RUN_FRAMES = ("Chay_1.png", "Chay_2.png", "Chay_3.png", "Chay_4.png")
    AX07_IDLE_FRAME = "Dung_yen.png"
    AX07_JUMP_FRAME = "Nhay.png"
    AX07_PUNCH_FRAMES = ("Dam_01.png", "Dam_02.png", "Dam_03.png", "Dam_04.png")
    AX07_SWORD_IDLE_FRAME = "AX07_BaoKiem/BaoKiem/robot/0.png"
    AX07_DRAW_HEIGHT = 230
    AX07_SWORD_FRAME_TIME = 0.1
    AX07_SWORD_ATTACK_FRAME_COUNT = len(AX07_SLASH_FRAMES)
    SLASH_TIME = 0.30
    AX07_GATLING_FRAME_TIME = 0.05
    AX07_GATLING_MOVE_FRAME_TIME = 0.08
    AX07_GATLING_SHOT_COUNT = 6
    AX07_GATLING_SHOT_INTERVAL = 0.08
    AX07_GATLING_SHOT_LIFETIME = 0.64
    AX07_GATLING_SHOT_Y_OFFSETS = (0, -2, 1, 0, 2, -1)
    AX07_GATLING_STANDING_MUZZLE_OFFSET = (90, 130)
    AX07_GATLING_RUNNING_MUZZLE_OFFSET = (106, 115)
    AX07_FORM_SKILLS = {
        "fist": (
            {
                "animation": "thien_quang",
                "name": "Thiên Quang",
                "damage": 75,
                "range": 520,
            },
            None,
            None,
        ),
        "gun": (
            {
                "animation": "cau_plasma",
                "name": "Cầu Plasma",
                "damage": 90,
                "range": 840,
            },
            None,
            None,
        ),
        "sword": (
            {
                "animation": "bao_kiem",
                "name": "Bão Kiếm",
                "damage": 55,
                "range": 240,
            },
            {
                "animation": "loi_kiem",
                "name": "Lôi Kiếm",
                "damage": 80,
                "range": 640,
            },
            {
                "animation": "rong_uon_luon",
                "name": "Rồng Uốn Lượn",
                "damage": 100,
                "range": 840,
            },
        ),
    }

    def __init__(self, character, weapon, x, ground_y=config.GROUND_Y):
        self.char = character
        self.weapon = weapon
        self.x, self.y = float(x), float(ground_y)
        self.ground_y = ground_y
        self.world_width = config.WIDTH
        self.vx = self.vy = 0.0
        self.facing = 1
        self.on_ground = True
        self.max_hp = self.hp = character.max_hp
        self.attack_cd = self.swing_t = 0.0
        self.pending_slash = None
        self.invuln = 0.0
        self.shield_t = self.overdrive_t = 0.0
        self.shield_flash = 0.0
        self.pose_joints = None
        self.anim_t = 0.0
        self.jump_anim_t = 0.0
        self.attack_held = False
        self.special_attack_animation = None
        self.special_attack_elapsed = 0.0
        self.special_attack_range = 0
        self.pending_form_skill = None

    @property
    def rect(self):
        if self.char.id == "ax07":
            from entities.robot_renderer import _scaled_character_sprite

            sprite = _scaled_character_sprite(
                "ax07",
                (
                    self.AX07_SWORD_IDLE_FRAME
                    if self.weapon["type"] == "sword"
                    else self.AX07_IDLE_FRAME
                ),
                self.AX07_DRAW_HEIGHT, self.facing,
            )
            if sprite is not None:
                return sprite.get_rect(
                    midbottom=(round(self.x), round(self.y))
                )
        return pygame.Rect(int(self.x - 28), int(self.y - 170), 56, 170)

    def damage_mult(self):
        return self.char.damage_dealt_mult * (2.0 if self.overdrive_t > 0 else 1.0)

    @property
    def form_skills(self):
        if self.char.id != "ax07":
            return (None, None, None)
        return self.AX07_FORM_SKILLS[self.weapon["type"]]

    # ---- điều khiển ----
    def apply_controls(self, c, dt):
        self.pose_joints = c.joints
        self.attack_held = c.attack
        if abs(c.move_x) > 0.05:
            self.facing = 1 if c.move_x > 0 else -1
        self.vx = c.move_x * self.char.speed
        if c.jump and self.on_ground:
            self.jump_anim_t = 0.0
            self.vy = -config.JUMP_SPEED
            self.on_ground = False

    def try_attack(self, scene):
        if self.attack_cd > 0:
            return
        w = self.weapon
        slash = self.char.id == "ax07" and w["type"] == "sword"
        if slash and self.special_attack_animation:
            return
        self.attack_cd = w["cooldown"] * self.char.cooldown_mult
        self.swing_t = self.SLASH_TIME if slash else self.SWING_TIME
        dmg = w["damage"] * self.damage_mult()
        if slash:
            self.pending_slash = dmg
            return
        if w["type"] in ("fist", "sword"):
            if w["type"] == "fist":
                scene.game.audio.play_sfx("Robot_Jump")
            reach = w.get("range", 110 if w["type"] == "sword" else 76)
            self._hit_melee(scene, reach, dmg)
        else:
            uses_gatling = self.char.id == "ax07" and w["type"] == "gun"
            moving = self.on_ground and abs(self.vx) > 20
            muzzle_x, muzzle_y = (
                self.AX07_GATLING_RUNNING_MUZZLE_OFFSET
                if moving else self.AX07_GATLING_STANDING_MUZZLE_OFFSET
            )
            speed = self.facing * w.get("projectile_speed", 900)
            color = tuple(w.get("color", (0, 220, 255)))
            if uses_gatling:
                for index, y_offset in enumerate(self.AX07_GATLING_SHOT_Y_OFFSETS):
                    scene.projectiles.append(Projectile(
                        self.x + self.facing * (muzzle_x - 2),
                        self.y - muzzle_y + y_offset,
                        speed, 0, dmg / self.AX07_GATLING_SHOT_COUNT, "player",
                        color, life=self.AX07_GATLING_SHOT_LIFETIME,
                        sprite="ax07_gatling_bullet", sprite_width=48,
                        delay=index * self.AX07_GATLING_SHOT_INTERVAL,
                        follow_target=self, follow_facing=self.facing,
                        follow_offset=(muzzle_x - 2, -muzzle_y + y_offset),
                    ))
                scene.play_gatling_sfx()
            else:
                scene.projectiles.append(Projectile(
                    self.x + self.facing * 50, self.y - 105,
                    speed, 0, dmg, "player", color,
                ))

    def _hit_melee(self, scene, reach, damage):
        x0 = self.x + 10 if self.facing > 0 else self.x - 10 - reach
        hit = pygame.Rect(int(x0), int(self.y - 160), int(reach), 140)
        for enemy in scene.enemies:
            if hit.colliderect(enemy.rect):
                scene.damage_enemy(enemy, damage)

    def use_form_skill(self, index, scene):
        if not 0 <= index < 3:
            return False
        skill = self.form_skills[index]
        if skill is None:
            return False
        self.special_attack_animation = skill["animation"]
        self.pending_slash = None
        self.special_attack_elapsed = 0.0
        reach = skill["range"]
        self.special_attack_range = reach
        if skill["animation"] == "thien_quang":
            x0 = self.x + 35 if self.facing > 0 else self.x - reach - 35
            hit = pygame.Rect(round(x0), round(self.y - 175), round(reach), 45)
        else:
            x0 = self.x + 10 if self.facing > 0 else self.x - reach - 10
            hit = pygame.Rect(round(x0), round(self.y - 225), round(reach), 210)
        damage = skill["damage"] * self.damage_mult()
        self.pending_form_skill = (hit, damage)
        return True

    def use_skill(self, index, scene):
        if index >= len(self.char.skills):
            return False
        skill = self.char.skills[index]
        skill.activate(self, scene)
        return True

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def take_damage(self, amount):
        if self.invuln > 0:
            if self.shield_t > 0 and self.shield_flash <= 0:
                self.shield_flash = 0.24
            return
        self.hp -= max(1, int(amount * self.char.damage_taken_mult))
        self.invuln = 0.6

    # ---- cập nhật ----
    def update(self, dt, scene=None):
        self.anim_t += dt
        if self.special_attack_animation:
            self.special_attack_elapsed += dt
            if self.pending_form_skill is not None and scene is not None:
                effect_frame = ax07_special_animation_effect_frame(
                    self.special_attack_animation
                )
                if ax07_special_animation_frame(
                    self.special_attack_animation, self.special_attack_elapsed,
                ) >= effect_frame:
                    hit, damage = self.pending_form_skill
                    self.pending_form_skill = None
                    for enemy in scene.enemies:
                        if hit.colliderect(enemy.rect):
                            scene.damage_enemy(enemy, damage)
            if self.special_attack_elapsed >= ax07_special_animation_duration(
                self.special_attack_animation
            ):
                self.special_attack_animation = None
                self.special_attack_elapsed = 0.0
                self.pending_form_skill = None
        if self.on_ground:
            self.jump_anim_t = 0.0
        else:
            self.jump_anim_t += dt
        for name in ("attack_cd", "swing_t", "invuln", "shield_t", "shield_flash", "overdrive_t"):
            setattr(self, name, max(0.0, getattr(self, name) - dt))
        # Contact starts on the third pose, as the sword swings forward.
        if self.pending_slash is not None and self.swing_t <= self.SLASH_TIME * 0.6:
            if scene is not None:
                self._hit_melee(scene, self.weapon.get("range", 110), self.pending_slash)
            self.pending_slash = None
        self.vy += config.GRAVITY * dt
        self.x = max(40.0, min(self.world_width - 40.0, self.x + self.vx * dt))
        self.y += self.vy * dt
        if self.y >= self.ground_y:
            self.y, self.vy, self.on_ground = float(self.ground_y), 0.0, True

    # ---- vẽ ----
    def draw(self, surface, hip=None, scale=1.0, force_idle=False, camera_x=0):
        self._draw_body(surface, hip, scale, force_idle, camera_x)
        if self.shield_t > 0:
            center = (self.x - camera_x, self.y - (115 if self.char.id == "ax07" else 106) * scale)
            draw_shield(surface, center, 138 * scale,
                        self.shield_t, self.shield_flash)

    def _draw_body(self, surface, hip, scale, force_idle, camera_x):
        screen_x = self.x - camera_x
        if self.char.id in RIGS and (force_idle or not self.pose_joints):
            action = "idle"
            if not force_idle:
                if not self.on_ground:
                    action = "jump"
                elif abs(self.vx) > 20:
                    action = "run"
            progress = 1 - self.swing_t / self.SWING_TIME if self.swing_t and not force_idle else None
            hand = draw_mech(
                surface, self.char.id, (screen_x, self.y), 212 * scale, self.anim_t,
                self.facing, action, self.jump_anim_t * config.GRAVITY / (2 * config.JUMP_SPEED),
                progress, self.weapon["type"], self.overdrive_t > 0 and int(self.anim_t * 10) % 2,
            )
            if self.weapon["type"] != "fist":
                self._draw_weapon(surface, hand, scale)
            return
        if hip is None:
            hip = (screen_x, self.y - 80)
        else:
            hip = (hip[0] - camera_x, hip[1])
        if self.char.id == "ax07":
            moving = abs(self.vx) > 20 and self.on_ground
            animation = self.special_attack_animation
            if animation:
                frame_index = ax07_special_animation_frame(
                    animation, self.special_attack_elapsed,
                )
                draw_ax07_special_sprite(
                    surface, animation, frame_index, (screen_x, self.y),
                    self.AX07_DRAW_HEIGHT * scale, self.facing,
                    reach=round(self.special_attack_range * scale),
                )
                return
            if self.weapon["type"] == "gun":
                firing = self.attack_held or self.swing_t > 0
                if not self.on_ground:
                    action = "jump"
                    if self.jump_anim_t < self.AX07_GATLING_MOVE_FRAME_TIME:
                        frame_index = 0
                    elif self.vy < -config.JUMP_SPEED * 0.15:
                        frame_index = 1
                    elif self.vy > config.JUMP_SPEED * 0.15:
                        frame_index = 3
                    else:
                        frame_index = 2
                elif moving:
                    action = "run_fire" if firing else "run"
                    frame_index = int(
                        self.anim_t / self.AX07_GATLING_MOVE_FRAME_TIME
                    ) % 8
                else:
                    action = "fire"
                    frame_index = (
                        int(self.anim_t / self.AX07_GATLING_FRAME_TIME) % 8
                        if firing else 0
                    )
                draw_ax07_gatling_sprite(
                    surface, action, frame_index, (screen_x, self.y),
                    self.AX07_DRAW_HEIGHT * scale, self.facing,
                )
                return
            if self.weapon["type"] == "sword":
                if self.swing_t > 0:
                    progress = 1 - self.swing_t / self.SLASH_TIME
                    frame_index = min(
                        self.AX07_SWORD_ATTACK_FRAME_COUNT - 1,
                        int(progress * self.AX07_SWORD_ATTACK_FRAME_COUNT),
                    )
                    draw_ax07_sword_sprite(
                        surface, "attack", frame_index, (screen_x, self.y),
                        self.AX07_DRAW_HEIGHT * scale, self.facing,
                    )
                elif not self.on_ground:
                    jump_duration = 2 * config.JUMP_SPEED / config.GRAVITY
                    frame_index = min(3, int(self.jump_anim_t / jump_duration * 4))
                    draw_ax07_sword_sprite(
                        surface, "jump", frame_index, (screen_x, self.y),
                        self.AX07_DRAW_HEIGHT * scale, self.facing,
                    )
                elif moving:
                    frame_index = int(self.anim_t / self.AX07_SWORD_FRAME_TIME) % 4
                    draw_ax07_sword_sprite(
                        surface, "run", frame_index, (screen_x, self.y),
                        self.AX07_DRAW_HEIGHT * scale, self.facing,
                    )
                else:
                    draw_character_sprite(
                        surface, "ax07", self.AX07_SWORD_IDLE_FRAME,
                        (screen_x, self.y), self.AX07_DRAW_HEIGHT * scale,
                        self.facing,
                    )
                return
            if not self.on_ground:
                frame = self.AX07_JUMP_FRAME
            elif self.swing_t > 0:
                progress = 1 - self.swing_t / self.SWING_TIME
                frame_index = min(
                    len(self.AX07_PUNCH_FRAMES) - 1,
                    int(progress * len(self.AX07_PUNCH_FRAMES)),
                )
                frame = self.AX07_PUNCH_FRAMES[frame_index]
            elif moving:
                frame = self.AX07_RUN_FRAMES[int(self.anim_t * 10) % len(self.AX07_RUN_FRAMES)]
            else:
                frame = self.AX07_IDLE_FRAME
            if draw_character_sprite(
                surface, "ax07", frame, (screen_x, self.y),
                self.AX07_DRAW_HEIGHT * scale, self.facing,
            ):
                return

        pose = self.pose_joints
        if pose and not force_idle:
            joints, render_facing = pose, 1
        else:
            joints = make_pose(self.anim_t, moving=abs(self.vx) > 20 and self.on_ground,
                               airborne=not self.on_ground, attack=self.swing_t > 0)
            render_facing = self.facing
        color = (255, 255, 255) if self.overdrive_t > 0 and int(self.anim_t * 10) % 2 else self.char.color
        pts = draw_robot(surface, hip, joints, color, scale=scale, facing=render_facing)
        self._draw_weapon(surface, pts["r_hand"], scale)

    def _draw_weapon(self, surface, hand, scale):
        w, f = self.weapon, self.facing
        hx, hy = hand
        color = tuple(w.get("color", (0, 220, 255)))
        if w["type"] == "sword":
            prog = 1 - self.swing_t / self.SWING_TIME if self.swing_t > 0 else 0
            ang = math.radians(30 + 100 * prog)
            length = w.get("range", 110) * 0.8 * scale
            end = (hx + math.sin(ang) * length * f, hy - math.cos(ang) * length)
            pygame.draw.line(surface, color, (hx, hy), end, 9)
            pygame.draw.line(surface, (255, 255, 255), (hx, hy), end, 3)
        else:
            r = pygame.Rect(int(hx if f > 0 else hx - 38 * scale), int(hy - 6 * scale), int(38 * scale), int(12 * scale))
            pygame.draw.rect(surface, (60, 70, 90), r, border_radius=3)
            pygame.draw.rect(surface, color, r, 2, border_radius=3)
            if self.swing_t > 0:
                tip = (r.right if f > 0 else r.left, r.centery)
                pygame.draw.circle(surface, color, tip, 8)
