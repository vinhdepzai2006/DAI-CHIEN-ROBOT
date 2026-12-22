"""Màn đang chơi: đợt địch, va chạm, HUD, thắng/thua."""
import random
from functools import lru_cache

import pygame
from PIL import Image

import config
import items
from characters import create_character
from core.scene_manager import Scene
from entities.boss import Boss
from entities.currency_drop import CurrencyDrop
from entities.enemy import Enemy
from entities.pixel_frost_effect import PixelFrostNova
from entities.robot import Robot
from levels.level_manager import LevelManager
from tracking.input_sources import ControlState, KeyboardInput, PoseInput, merge
from ui.button import Button
from ui.draw_utils import draw_panel, draw_text
from ui.hud import draw_boss_bar, draw_player_hud


@lru_cache(maxsize=1)
def _load_portal_frames():
    portal_dir = config.ASSETS_DIR / "images" / "Cong"
    frames = []
    for index in range(1, 9):
        with Image.open(str(portal_dir / f"ho_den_{index:02d}.png")) as image:
            rgba = image.convert("RGBA")
            alpha = rgba.getchannel("A")
            visible = alpha.point(lambda value: 255 if value > 8 else 0)
            bounds = visible.getbbox()
            if bounds:
                rgba = rgba.crop(bounds)
            frame_surface = pygame.image.frombytes(rgba.tobytes(), rgba.size, "RGBA")
            frames.append(frame_surface.convert_alpha())
    return tuple(frames)


@lru_cache(maxsize=4)
def _scaled_portal_frames(height):
    frames = []
    for frame in _load_portal_frames():
        width = max(1, round(frame.get_width() * height / frame.get_height()))
        frames.append(pygame.transform.smoothscale(frame, (width, height)))
    return tuple(frames)


class GameplayScene(Scene):
    PORTAL_HEIGHT = 360
    PORTAL_FRAME_DURATION = 0.08
    PORTAL_WORLD_X = 220
    FORM_TYPES = ("fist", "gun", "sword")
    FORM_BASE_WEAPONS = {
        "fist": "fist_basic",
        "sword": "sword_basic",
        "gun": "gun_basic",
    }

    def __init__(self, manager, level_id=1):
        super().__init__(manager)
        db, data = self.game.db, self.game.save.data
        self.level_id = level_id
        self.level = LevelManager(db).load(level_id)
        character = create_character(data["selected_character"], db)
        settings = data["settings"]
        character.max_hp = max(1, round(character.max_hp * settings["player_hp"] / 100))
        character.damage_dealt_mult *= settings["player_damage"] / 100
        self.weapon_id = data["equipped_weapon"] if data["equipped_weapon"] in db.weapons else "sword_basic"
        if db.weapons[self.weapon_id]["type"] not in self.FORM_TYPES:
            self.weapon_id = "sword_basic"
        self.weapon = db.weapons[self.weapon_id]
        owned_weapons = [
            weapon_id for weapon_id in data["owned_weapons"]
            if weapon_id in db.weapons
        ]
        self.form_weapon_ids = {}
        for form_type, base_weapon in self.FORM_BASE_WEAPONS.items():
            matching_weapons = [
                weapon_id for weapon_id in owned_weapons
                if db.weapons[weapon_id]["type"] == form_type
            ]
            self.form_weapon_ids[form_type] = (
                self.weapon_id
                if self.weapon["type"] == form_type
                else matching_weapons[0] if matching_weapons else base_weapon
            )
        self.player = Robot(character, self.weapon, x=240, ground_y=self.level.ground_y)
        self.player.world_width = self.level.world_width

        self.enemies, self.projectiles, self.beams, self.floaters = [], [], [], []
        self.currency_drops = []
        self.player_hit_effects = []
        self.enemy_hit_effects = []
        self.camera_x = 0.0
        self.keyboard = KeyboardInput()
        self.pose_input = None
        self.use_pose = data["settings"]["use_pose"]

        self.state = "playing"            # playing | paused | won | lost
        self.run_sfx_channel = None
        self.gatling_sfx_channel = None
        self._run_sfx_active = False
        self.t = 0.0
        self.wave_index = -1
        self.spawn_queue, self.spawn_timer, self.wave_delay = [], 0.0, 1.5
        self.banner, self.banner_t = "", 0.0
        self.coins_earned = 0
        self.gems_earned = 0
        self.prev = {
            "skill1": False,
            "skill2": False,
        }
        self.end_title, self.end_lines = "", []
        self.portal_t = 0.0
        self.portal_active = False

    # ---------- vòng đời ----------
    def on_enter(self):
        if self.use_pose:
            self.game.start_pose()      # camera đã chạy từ lúc mở game; gọi lại cũng không sao
            self.pose_input = PoseInput(self.game.pose)

    def on_exit(self):
        self._stop_gameplay_sfx()

    # ---------- sự kiện ----------
    def handle_event(self, event):
        if self.state != "playing":
            super().handle_event(event)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and self.state in ("playing", "paused"):
                self._set_paused(self.state == "playing")
            elif self.state == "playing":
                if event.key == pygame.K_h:
                    self.use_item("heal")
                elif event.key == pygame.K_t:
                    self.switch_weapon()

    def _set_paused(self, paused):
        self.state = "paused" if paused else "playing"
        if paused:
            self._stop_gameplay_sfx()
        self.buttons = []
        if paused:
            self.buttons = [
                Button((540, 280, 200, 56), "TIẾP TỤC", lambda: self._set_paused(False), 24, True),
                Button((540, 350, 200, 56), "VỀ MENU", lambda: self.manager.change("main_menu"), 24),
            ]

    def _stop_gameplay_sfx(self):
        self._stop_run_sfx()
        self._stop_gatling_sfx()
        self.game.audio.stop_sfx("Robot_Jump")

    def _stop_run_sfx(self):
        if self.run_sfx_channel is not None:
            self.run_sfx_channel.stop()
        self.run_sfx_channel = None
        self._run_sfx_active = False

    def play_gatling_sfx(self):
        if self.gatling_sfx_channel is not None and self.gatling_sfx_channel.get_busy():
            return
        self.gatling_sfx_channel = self.game.audio.play_sfx(
            "gatling_6_vien", loops=-1,
        )

    def _stop_gatling_sfx(self):
        if self.gatling_sfx_channel is not None:
            self.gatling_sfx_channel.stop()
        self.gatling_sfx_channel = None

    def _update_run_sfx(self, moved=True):
        player = self.player
        should_play = (
            self.state == "playing"
            and moved
            and player.on_ground
            and abs(player.vx) > 20
        )
        if should_play and not self._run_sfx_active:
            self.run_sfx_channel = self.game.audio.play_sfx("Robot_Run", loops=-1)
            self._run_sfx_active = True
        elif not should_play and self._run_sfx_active:
            self._stop_run_sfx()

    def switch_weapon(self):
        """Đổi lần lượt giữa ba dạng: đấm, kiếm và súng.
        Chỉ đổi trong màn đang chơi, không thay đổi vũ khí đã trang bị trong Kho đồ."""
        p, db = self.player, self.game.db
        current_form = self.weapon["type"]
        i = self.FORM_TYPES.index(current_form) if current_form in self.FORM_TYPES else 0
        next_form = self.FORM_TYPES[(i + 1) % len(self.FORM_TYPES)]
        self.weapon_id = self.form_weapon_ids[next_form]
        self.weapon = p.weapon = db.weapons[self.weapon_id]
        p.attack_cd = 0.0
        p.swing_t = 0.0
        p.pending_slash = None
        p.special_attack_animation = None
        p.special_attack_elapsed = 0.0
        p.pending_form_skill = None
        self._stop_gatling_sfx()
        self.floaters.append([f"Đổi dạng: {self.weapon['name']}", p.x, p.y - 190, 1.2, config.CYAN])

    def use_shield(self):
        """Bật khiên bằng kỹ năng Khiên của nhân vật."""
        p = self.player
        for i, skill in enumerate(p.char.skills):
            if skill.id != "shield":
                continue
            p.use_skill(i, self)
            return
        self.floaters.append(["Nhân vật này không có khiên", p.x, p.y - 190, 0.9, config.ORANGE])

    def use_item(self, kind):
        p, owned = self.player, self.game.save.data["consumables"]
        if kind == "heal" and p.hp >= p.max_hp:
            return
        order = sorted(self.game.db.consumables.items(), key=lambda kv: kv[1]["amount"])
        for cid, it in order:
            if it["type"] == kind and owned.get(cid, 0) > 0:
                owned[cid] -= 1
                items.use_consumable(p, it)
                self.floaters.append([f"+{it['amount']}", p.x, p.y - 190, 0.9, config.GREEN])
                self.game.save.save()
                return
        self.floaters.append(["Hết vật phẩm!", p.x, p.y - 190, 0.9, config.ORANGE])

    # ---------- điều khiển ----------
    def _controls(self):
        c = self.keyboard.get_state()
        if self.pose_input:
            c = merge(c, self.pose_input.get_state())
        return c

    # ---------- chiến đấu ----------
    def damage_enemy(self, enemy, amount):
        amount = int(amount)
        previous_hp = enemy.hp
        enemy.take_damage(amount)
        if enemy.hp < previous_hp:
            self._add_enemy_hit_effect(enemy)
        self.floaters.append([str(amount), enemy.x, enemy.rect.top, 0.7, config.WHITE])

    def _add_player_hit_effect(self, x=None, y=None):
        self.player_hit_effects.append(PixelFrostNova(
            self.player.x if x is None else x,
            self.player.y - 110 if y is None else y,
        ))

    def _add_enemy_hit_effect(self, enemy):
        bounds = enemy.rect
        self.enemy_hit_effects.append(
            PixelFrostNova(bounds.centerx, bounds.centery)
        )

    # ---------- đợt địch ----------
    def _spawn(self, etype):
        data = self.game.db.enemies[etype].copy()
        group = "boss" if data.get("boss") else "enemy"
        settings = self.game.save.data["settings"]
        data["hp"] = max(1, round(data["hp"] * settings[f"{group}_hp"] / 100))
        data["damage"] *= settings[f"{group}_damage"] / 100
        x = self.camera_x - 40 if random.random() < 0.5 else self.camera_x + config.WIDTH + 40
        cls = Boss if data.get("boss") else Enemy
        self.enemies.append(cls(
            etype,
            data,
            x,
            use_animated_sprite=self.level_id in (1, 2, 3, 4, 5) and not data.get("boss", False),
            level_id=self.level_id,
            ground_y=self.level.ground_y,
        ))

    def _update_camera(self, dt=1.0):
        max_camera_x = self.level.world_width - config.WIDTH
        target_x = max(0, min(self.player.x - config.WIDTH / 2, max_camera_x))
        self.camera_x += (target_x - self.camera_x) * min(1.0, dt * 8)
        self.camera_x = max(0, min(self.camera_x, max_camera_x))

    def _update_waves(self, dt):
        waves = self.level.waves
        if self.spawn_queue:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self._spawn(self.spawn_queue.pop(0))
                self.spawn_timer = 0.9
            return
        if self.enemies:
            return
        if self.wave_index + 1 >= len(waves):
            final_wave_has_boss = any(
                self.game.db.enemies[enemy["type"]].get("boss")
                for enemy in waves[-1]["enemies"]
            )
            if final_wave_has_boss:
                if not self.portal_active:
                    self.portal_active = True
                    self.portal_t = 0.0
                    self.banner = "ĐI VÀO CỔNG"
                    self.banner_t = 2.0
            else:
                self._finish(won=True)
            return
        self.wave_delay -= dt
        if self.wave_delay <= 0:
            self.wave_index += 1
            self.spawn_queue = [g["type"] for g in waves[self.wave_index]["enemies"] for _ in range(g["count"])]
            self.spawn_timer, self.wave_delay = 0.0, 2.0
            self.banner, self.banner_t = f"ĐỢT {self.wave_index + 1}/{len(waves)}", 1.8

    # ---------- cập nhật ----------
    def update(self, dt):
        self.portal_t += dt
        if self.state != "playing":
            self._stop_run_sfx()
            return
        self.t += dt
        p = self.player
        c = self._controls()
        previous_x = p.x
        p.apply_controls(c, dt)
        if c.transform:
            self.switch_weapon()
        if not c.attack:
            self._stop_gatling_sfx()
        if c.attack:
            p.try_attack(self)
        if c.skill1 and not self.prev["skill1"]:
            p.use_skill(0, self)
        if c.skill2 and not self.prev["skill2"]:
            p.use_skill(1, self)
        for index, control in enumerate(
            ("form_skill1", "form_skill2", "form_skill3")
        ):
            if getattr(c, control) and p.special_attack_animation is None:
                if p.use_form_skill(index, self):
                    break
        self.prev["skill1"] = c.skill1
        self.prev["skill2"] = c.skill2
        if c.shield:
            self.use_shield()
        if c.heal:
            self.use_item("heal")
        p.update(dt, self)
        self._update_run_sfx(moved=p.x != previous_x)
        self._update_camera(dt)

        self._update_waves(dt)
        if self.portal_active and self._portal_rect().colliderect(p.rect):
            self._enter_portal()
            return
        for e in self.enemies:
            e.update(dt, p, self.projectiles)
            if e.is_boss and e.laser_hits_player(p):
                previous_hp = p.hp
                p.take_damage(e.damage)
                if p.hp < previous_hp:
                    self._add_player_hit_effect()
            if e.rect.colliderect(p.rect) and e.touch_cd <= 0:
                previous_hp = p.hp
                p.take_damage(e.damage)
                if p.hp < previous_hp:
                    self._add_player_hit_effect()
                e.touch_cd = 1.0

        for pr in self.projectiles:
            pr.update(dt)
            if not pr.active:
                continue
            if pr.owner == "player":
                for e in self.enemies:
                    if pr.rect.colliderect(e.rect):
                        self.damage_enemy(e, pr.damage)
                        pr.life = 0
                        break
            elif pr.rect.colliderect(p.rect):
                previous_hp = p.hp
                p.take_damage(pr.damage)
                if p.hp < previous_hp:
                    self._add_player_hit_effect(pr.x, pr.y)
                pr.life = 0
        self.projectiles = [
            pr for pr in self.projectiles
            if pr.alive and self.camera_x - 60 < pr.x < self.camera_x + config.WIDTH + 60
        ]

        for e in self.enemies:
            if e.dead:
                if e.is_boss:
                    drop_count, currency = e.gems, "gem"
                    drop_value = 10
                else:
                    drop_count, currency = 1, "coin"
                    drop_value = e.coins
                for index in range(drop_count):
                    self.currency_drops.append(CurrencyDrop(
                        currency,
                        e.x,
                        e.rect.centery,
                        drop_value,
                        index,
                        drop_count,
                        ground_y=self.level.ground_y,
                    ))
        self.enemies = [e for e in self.enemies if not e.dead]

        for drop in self.currency_drops:
            drop.update(dt)
            if drop.rect.colliderect(p.rect):
                if drop.currency == "gem":
                    self.gems_earned += drop.value
                    label = "kim cương"
                    color = config.CYAN
                else:
                    self.coins_earned += drop.value
                    label = "xu"
                    color = config.ORANGE
                self.floaters.append([
                    f"+{drop.value} {label}", drop.x, drop.y - 12, 1.0, color
                ])
        self.currency_drops = [
            drop for drop in self.currency_drops if not drop.rect.colliderect(p.rect)
        ]

        for b in self.beams:
            b[3] -= dt
        self.beams = [b for b in self.beams if b[3] > 0]
        for effects in (self.player_hit_effects, self.enemy_hit_effects):
            for effect in effects:
                effect.update(dt)
            effects[:] = [effect for effect in effects if effect.alive]
        for f in self.floaters:
            f[2] -= 40 * dt
            f[3] -= dt
        self.floaters = [f for f in self.floaters if f[3] > 0]
        self.banner_t = max(0.0, self.banner_t - dt)

        if p.hp <= 0:
            self._finish(won=False)

    # ---------- kết thúc ----------
    def _portal_rect(self):
        return pygame.Rect(
            round(self.level.world_width - self.PORTAL_WORLD_X - 90),
            self.level.ground_y - self.PORTAL_HEIGHT,
            180,
            self.PORTAL_HEIGHT,
        )

    def _enter_portal(self):
        self._finish(won=True)

    def _finish(self, won):
        if self.state in ("won", "lost"):
            return
        save, db = self.game.save, self.game.db
        self.state = "won" if won else "lost"
        self._stop_gameplay_sfx()
        if won:
            reward = self.level.reward_coins + self.coins_earned
            gem_reward = self.level.reward_gems + self.gems_earned
            save.add(reward, "coin")
            save.add(gem_reward, "gem")
            first_time = self.level_id >= save.data["unlocked_level"]
            if first_time:
                save.data["xp"] += 100
            save.data["unlocked_level"] = max(save.data["unlocked_level"], min(self.level_id + 1, db.level_count))
            self.end_title = "CHIẾN THẮNG!"
            self.end_lines = [f"Thưởng: {reward} xu" + (f" + {gem_reward} kim cương" if gem_reward else "")]
        else:
            coin_return = self.coins_earned // 2
            gem_return = self.gems_earned // 2
            save.add(coin_return, "coin")
            save.add(gem_return, "gem")
            self.end_title = "THẤT BẠI"
            self.end_lines = [f"Nhận lại {coin_return} xu" + (f" + {gem_return} kim cương" if gem_return else "")]
        save.save()

        again = lambda: self.manager.change("story", level_id=self.level_id)
        self.buttons = []
        x = 340
        if won and self.level_id < db.level_count:
            self.buttons.append(Button((x, 400, 200, 56), "MÀN TIẾP", lambda: self.manager.change("story", level_id=self.level_id + 1), 22, True))
            x += 220
        self.buttons.append(Button((x, 400, 200, 56), "CHƠI LẠI", again, 22))
        self.buttons.append(Button((x + 220, 400, 200, 56), "VỀ MENU", lambda: self.manager.change("main_menu"), 22))

    def _draw_portal(self, surface):
        frames = _scaled_portal_frames(self.PORTAL_HEIGHT)
        frame_index = int(self.portal_t / self.PORTAL_FRAME_DURATION) % len(frames)
        frame = frames[frame_index]
        world_portal_x = self.level.world_width - self.PORTAL_WORLD_X
        portal_x = world_portal_x - self.camera_x
        surface.blit(
            frame,
            frame.get_rect(midbottom=(round(portal_x), self.level.ground_y + 20)),
        )

    # ---------- vẽ ----------
    def draw(self, surface):
        self.level.draw_background(surface, self.t, self.camera_x)
        for e in self.enemies:
            e.draw(surface, self.camera_x)
        for drop in self.currency_drops:
            drop.draw(surface, self.camera_x)
        damage_effects = self.player_hit_effects + self.enemy_hit_effects
        for effect in damage_effects:
            effect.draw(surface, "back", self.camera_x)
        self.player.draw(surface, camera_x=self.camera_x)
        for effect in damage_effects:
            effect.draw(surface, "front", self.camera_x)
        for e in self.enemies:
            if e.is_boss:
                e.draw_laser(surface, self.camera_x)
        for pr in self.projectiles:
            pr.draw(surface, self.camera_x)
        for x0, y, x1, life in self.beams:
            pygame.draw.line(surface, (255, 90, 90), (x0 - self.camera_x, y), (x1 - self.camera_x, y), 14)
            pygame.draw.line(surface, (255, 255, 255), (x0 - self.camera_x, y), (x1 - self.camera_x, y), 4)
        for text, x, y, life, color in self.floaters:
            draw_text(surface, text, 24, color, (x - self.camera_x, y), "center", True)

        wave_text = f"Đợt {max(self.wave_index + 1, 1)}/{len(self.level.waves)}  |  Còn {len(self.enemies) + len(self.spawn_queue)} địch"
        draw_player_hud(surface, self.player, self.weapon["name"], self.level.name, wave_text, self.coins_earned)
        for e in self.enemies:
            if e.is_boss:
                draw_boss_bar(surface, e)
                break
        if self.banner_t > 0:
            draw_text(surface, self.banner, 70, config.WHITE, (config.WIDTH // 2, 250), "center", True)

        if self.state != "playing":
            overlay = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            surface.blit(overlay, (0, 0))
            title = "TẠM DỪNG" if self.state == "paused" else self.end_title
            draw_text(surface, title, 64, config.ORANGE if self.state != "lost" else config.RED, (config.WIDTH // 2, 190), "center", True)
            for i, line in enumerate(self.end_lines):
                draw_text(surface, line, 26, config.WHITE, (config.WIDTH // 2, 270 + i * 36), "center")
            self.draw_buttons(surface)
        elif self.portal_active:
            self._draw_portal(surface)
