"""Chạy thử không cần màn hình: mở từng scene, vẽ, bấm nút, chơi tự động hết 5 màn.
Chạy:  python -m unittest discover tests"""
import os
import random
import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame  # noqa: E402

import config  # noqa: E402
from tracking.input_sources import ControlState  # noqa: E402
from ui.button import Button, HotspotButton  # noqa: E402


def make_game():
    config.SAVE_PATH = Path(tempfile.mkdtemp()) / "save.json"
    from core.game import Game
    return Game()


class SmokeTest(unittest.TestCase):
    def test_story_opens_with_game_and_advances_into_main_menu(self):
        from scenes.story_scene import STORY, StoryScene

        g = make_game()
        with patch.object(g, "clock", Mock(tick=Mock(return_value=0))), \
                patch(
                    "pygame.event.get",
                    return_value=[pygame.event.Event(pygame.QUIT)],
                ), patch("pygame.quit"):
            g.run()

        self.assertIsInstance(g.scenes.current, StoryScene)
        scene = g.scenes.current
        scene.draw(g.screen)
        for _ in range(len(STORY)):
            scene.handle_event(
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
            )

        self.assertEqual(g.scenes.current.__class__.__name__, "MainMenuScene")

    def test_story_skip_button_enters_main_menu(self):
        g = make_game()
        g.scenes.change("story")
        skip_button = g.scenes.current.buttons[0]

        g.scenes.current.handle_event(
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                pos=skip_button.rect.center,
                button=1,
            )
        )

        self.assertEqual(g.scenes.current.__class__.__name__, "MainMenuScene")

        g.scenes.change("story", level_id=3)
        skip_button = g.scenes.current.buttons[0]
        g.scenes.current.handle_event(
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                pos=skip_button.rect.center,
                button=1,
            )
        )
        self.assertEqual(g.scenes.current.__class__.__name__, "GameplayScene")
        self.assertEqual(g.scenes.current.level_id, 3)

    def test_each_level_has_a_briefing_before_gameplay(self):
        from scenes.story_scene import LEVEL_STORIES, StoryScene

        g = make_game()
        g.save.data["unlocked_level"] = 5
        for level_id in range(1, 6):
            g.scenes.change("level_select")
            g.scenes.current.buttons[level_id - 1].callback()
            scene = g.scenes.current

            self.assertIsInstance(scene, StoryScene)
            self.assertEqual(scene.level_id, level_id)
            self.assertGreater(len(LEVEL_STORIES[level_id]), 0)
            scene.draw(g.screen)
            for _ in range(len(scene.story)):
                scene.handle_event(
                    pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
                )

            self.assertEqual(g.scenes.current.level_id, level_id)
            self.assertEqual(g.scenes.current.__class__.__name__, "GameplayScene")

    def test_winning_level_routes_next_button_through_briefing(self):
        from scenes.story_scene import StoryScene

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        g.scenes.current._finish(won=True)
        g.scenes.current.buttons[0].callback()

        self.assertIsInstance(g.scenes.current, StoryScene)
        self.assertEqual(g.scenes.current.level_id, 2)

    def test_main_menu_starts_background_music(self):
        g = make_game()
        with patch.object(g.audio, "play_music") as play_music:
            g.scenes.change("main_menu")
        play_music.assert_called_once_with("Nhac_Nen")
        g.running = False

    def test_main_menu_uses_menu_background_image(self):
        g = make_game()
        g.scenes.change("main_menu")
        scene = g.scenes.current

        self.assertIsNotNone(scene.lobby)
        self.assertEqual(len(scene.buttons), 8)
        image_centers = (
            (1420, 337), (1420, 468), (1420, 568), (1420, 667),
            (1400, 767), (140, 879), (1613, 75), (1613, 152),
        )
        for button, (image_x, image_y) in zip(scene.buttons, image_centers):
            point = (
                round(image_x * config.WIDTH / 1672),
                round(image_y * config.HEIGHT / 941),
            )
            self.assertTrue(button.rect.collidepoint(point))
        scene.draw(g.screen)

        g.running = False

    def test_currency_values_use_background_slots_without_extra_frames(self):
        from ui import draw_utils

        with patch("ui.draw_utils.draw_panel") as draw_panel, \
                patch("ui.draw_utils.draw_coin") as draw_coin, \
                patch("ui.draw_utils.draw_gem") as draw_gem, \
                patch("ui.draw_utils.draw_text") as draw_text:
            draw_utils.draw_currency(
                pygame.Surface((config.WIDTH, config.HEIGHT)),
                {"coins": 1082, "gems": 20},
            )

        draw_panel.assert_not_called()
        draw_coin.assert_not_called()
        draw_gem.assert_not_called()
        self.assertEqual([call.args[1] for call in draw_text.call_args_list], ["1,082", "20"])
        self.assertEqual(
            draw_text.call_args_list[0].args[4][0],
            draw_text.call_args_list[1].args[4][0],
        )

    def test_level_select_uses_custom_background_and_scaled_buttons(self):
        g = make_game()
        g.scenes.change("level_select")
        scene = g.scenes.current
        self.assertEqual(len(scene.buttons), 9)

        with patch("scenes.level_select.draw_level_select_background") as draw_background:
            scene.draw(g.screen)
        draw_background.assert_called_once_with(g.screen)

        first_play = scene.buttons[0]
        self.assertTrue(first_play.rect.collidepoint(
            (round(210 * config.WIDTH / 1672), round(660 * config.HEIGHT / 941))
        ))

        g.save.data["unlocked_level"] = 3
        g.scenes.change("level_select")
        scene = g.scenes.current
        self.assertTrue(all(isinstance(button, HotspotButton) for button in scene.buttons[3:5]))
        g.save.data["unlocked_level"] = 5
        g.scenes.change("level_select")
        scene = g.scenes.current
        self.assertTrue(all(
            isinstance(button, Button)
            for button in scene.buttons[:5]
        ))
        g.running = False

    def test_settings_background_and_controls_work(self):
        g = make_game()
        g.scenes.change("settings")
        scene = g.scenes.current
        self.assertEqual(len(scene.buttons), 9)

        with patch("scenes.settings_scene.draw_settings_background") as draw_background:
            scene.draw(g.screen)
        draw_background.assert_called_once_with(g.screen)

        plus_music = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, pos=scene.buttons[3].rect.center, button=1
        )
        scene.buttons[3].handle_event(plus_music)
        self.assertEqual(g.save.data["settings"]["music"], 0.8)

        with patch.object(g, "apply_display") as apply_display:
            fullscreen = pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, pos=scene.buttons[1].rect.center, button=1
            )
            scene.buttons[1].handle_event(fullscreen)
        apply_display.assert_called_once_with()
        self.assertTrue(g.save.data["settings"]["fullscreen"])

        g.save.data["xp"] = 100
        for _ in range(2):
            reset = pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, pos=scene.buttons[6].rect.center, button=1
            )
            scene.buttons[6].handle_event(reset)
        self.assertEqual(g.save.data["xp"], 0)
        g.running = False

    def test_combat_settings_persist_and_scale_each_group(self):
        from core.save_manager import COMBAT_DEFAULTS, SaveManager

        g = make_game()
        g.scenes.change("settings")
        scene = g.scenes.current

        def click(index):
            pos = scene.buttons[index].rect.center
            scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))

        click(-1)
        scene.draw(g.screen)
        for index in (1, 2, 4, 7, 9, 9, 10, 10):
            click(index)
        g.save = SaveManager(g.save.path)
        g.scenes.change("gameplay", level_id=1)
        battle = g.scenes.current
        base = g.db.characters[g.save.data["selected_character"]]["hp"]
        self.assertEqual(battle.player.hp, round(base * 1.1))
        self.assertAlmostEqual(battle.player.damage_mult(), 0.9)
        for kind, hp, damage in (("scout", 36, 8.8), ("boss_guardian", 600, 16)):
            battle._spawn(kind)
            enemy = battle.enemies[-1]
            self.assertEqual((enemy.hp, enemy.max_hp), (hp, hp))
            self.assertAlmostEqual(enemy.damage, damage)
        self.assertEqual(g.db.enemies["scout"]["hp"], 40)
        g.scenes.change("settings")
        scene = g.scenes.current
        g.save.data["xp"] = 123
        click(-1)
        click(-2)
        self.assertEqual(g.save.data["xp"], 123)
        for key in COMBAT_DEFAULTS:
            self.assertEqual(scene.s[key], 100)
        click(-1)
        self.assertFalse(scene.combat)

    def test_hotspot_buttons_have_no_hover_overlay(self):
        button = HotspotButton((10, 10, 20, 20), None)
        surface = pygame.Surface((40, 40))
        surface.fill((10, 20, 30))

        with patch("pygame.mouse.get_pos", return_value=(15, 15)):
            button.draw(surface)

        self.assertEqual(surface.get_at((15, 15)), (10, 20, 30, 255))

    def test_inventory_uses_its_background_image(self):
        g = make_game()
        g.scenes.change("inventory")
        scene = g.scenes.current

        with patch("scenes.list_scene.draw_inventory_background") as draw_background:
            scene.draw(g.screen)

        draw_background.assert_called_once_with(g.screen)
        g.running = False

    def test_inventory_draws_ax07_with_requested_sprite(self):
        g = make_game()
        g.scenes.change("inventory")
        scene = g.scenes.current

        with patch("scenes.list_scene.draw_character_sprite", return_value=True) as draw_sprite:
            scene._draw_inventory(g.screen)

        self.assertEqual(draw_sprite.call_args.args[1:3], ("ax07", "dung_thang_01.png"))
        g.running = False

    def test_ax07_sprite_idle_and_run_animation(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "fist_basic"
        g.scenes.change("main_menu")
        g.scenes.current.draw(g.screen)

        g.scenes.change("gameplay", level_id=1)
        player = g.scenes.current.player
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        player.x, player.y = 400, 500
        player.draw(surface)
        idle = pygame.image.tostring(surface, "RGBA")

        frames = []
        player.vx = 100
        for index in range(4):
            surface.fill((0, 0, 0, 0))
            player.anim_t = (index + 0.1) / 10
            player.draw(surface)
            frames.append(pygame.image.tostring(surface, "RGBA"))

        self.assertEqual(len(set(frames)), 4)
        self.assertNotEqual(frames[0], idle)
        g.running = False

    def test_ax07_uses_jump_sprite_while_airborne(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "fist_basic"
        g.scenes.change("gameplay", level_id=1)
        player = g.scenes.current.player
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        from entities.robot_renderer import _scaled_character_sprite

        sprite = _scaled_character_sprite(
            "ax07", "Dung_yen.png", player.AX07_DRAW_HEIGHT, 1
        )
        self.assertEqual(pygame.mask.from_surface(sprite).get_bounding_rects()[0].bottom,
                         sprite.get_height())
        self.assertEqual(player.rect.bottom, player.ground_y)

        with patch("entities.robot.draw_character_sprite", return_value=True) as draw_sprite:
            player.on_ground = False
            player.draw(surface)
            self.assertEqual(draw_sprite.call_args.args[2], "Nhay.png")

            player.on_ground = True
            player.vx = 100
            player.draw(surface)
            self.assertIn(draw_sprite.call_args.args[2], player.AX07_RUN_FRAMES)

        g.running = False

    def test_ax07_uses_all_punch_frames_during_attack(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "fist_basic"
        g.scenes.change("gameplay", level_id=1)
        player = g.scenes.current.player
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)

        with patch("entities.robot.draw_character_sprite", return_value=True) as draw_sprite:
            for index, expected in enumerate(player.AX07_PUNCH_FRAMES):
                progress = (index + 0.5) / len(player.AX07_PUNCH_FRAMES)
                player.swing_t = player.SWING_TIME * (1 - progress)
                player.draw(surface)
                self.assertEqual(draw_sprite.call_args.args[2], expected)

        g.running = False

    def test_ax07_sword_form_uses_its_idle_run_jump_and_slash_sprites(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "sword_basic"
        g.scenes.change("gameplay", level_id=1)
        player = g.scenes.current.player
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        sword_idle = "AX07_BaoKiem/BaoKiem/robot/0.png"

        with (
            patch("entities.robot.draw_character_sprite", return_value=True) as draw_character,
            patch("entities.robot.draw_ax07_sword_sprite") as draw_sword,
        ):
            player.draw(surface)
            self.assertEqual(draw_character.call_args.args[2], sword_idle)

            player.vx = 100
            for index in range(4):
                player.anim_t = (index + 0.5) * player.AX07_SWORD_FRAME_TIME
                player.draw(surface)
                self.assertEqual(draw_sword.call_args.args[1:3], ("run", index))

            player.on_ground = False
            jump_frame_time = 2 * config.JUMP_SPEED / config.GRAVITY / 4
            for index in range(4):
                player.jump_anim_t = (index + 0.5) * jump_frame_time
                player.draw(surface)
                self.assertEqual(draw_sword.call_args.args[1:3], ("jump", index))

            player.on_ground = True
            for index in range(player.AX07_SWORD_ATTACK_FRAME_COUNT):
                progress = (index + 0.5) / player.AX07_SWORD_ATTACK_FRAME_COUNT
                player.swing_t = player.SLASH_TIME * (1 - progress)
                player.draw(surface)
                self.assertEqual(draw_sword.call_args.args[1:3], ("attack", index))

        from entities.robot_renderer import _load_ax07_sword_frames

        run_frames = _load_ax07_sword_frames("run")
        self.assertEqual(len(run_frames), 4)
        self.assertTrue(all(frame.get_size() == (362, 362) for frame in run_frames))
        player.vx = 0
        for index in range(player.AX07_SWORD_ATTACK_FRAME_COUNT):
            progress = (index + 0.5) / player.AX07_SWORD_ATTACK_FRAME_COUNT
            player.swing_t = player.SLASH_TIME * (1 - progress)
            surface.fill((0, 0, 0, 0))
            player.draw(surface)
            self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        self.assertEqual(player.rect.bottom, player.ground_y)
        g.running = False

    def test_ax07_gun_uses_gatling_robot_and_bullet_sprites(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "gun_basic"
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        player = scene.player
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)

        with patch.object(scene, "play_gatling_sfx") as play_gatling_sfx:
            player.try_attack(scene)
        play_gatling_sfx.assert_called_once_with()
        self.assertEqual(len(scene.projectiles), player.AX07_GATLING_SHOT_COUNT)
        projectiles = scene.projectiles
        self.assertTrue(all(
            projectile.sprite == "ax07_gatling_bullet"
            for projectile in projectiles
        ))
        self.assertEqual(
            [projectile.delay for projectile in projectiles],
            [index * player.AX07_GATLING_SHOT_INTERVAL for index in range(6)],
        )
        self.assertAlmostEqual(
            sum(projectile.damage for projectile in projectiles),
            player.weapon["damage"] * player.damage_mult(),
        )
        projectile = projectiles[0]
        self.assertEqual(projectile.x, player.x + 88)
        self.assertEqual(projectile.y, player.y - 130)
        projectile.draw(surface)
        bounds = surface.get_bounding_rect()
        self.assertGreater(bounds.width, 0)
        self.assertGreater(bounds.height, 0)

        delayed = projectiles[1]
        start_x = delayed.x
        delayed_surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        delayed.draw(delayed_surface)
        self.assertEqual(delayed_surface.get_bounding_rect().width, 0)
        delayed.update(0.04)
        self.assertFalse(delayed.active)
        self.assertEqual(delayed.x, start_x)
        delayed.update(0.05)
        self.assertTrue(delayed.active)
        self.assertAlmostEqual(delayed.x, start_x + player.weapon["projectile_speed"] * 0.01)

        surface.fill((0, 0, 0, 0))
        player.attack_held = True
        player.anim_t = player.AX07_GATLING_FRAME_TIME * 3
        player.draw(surface)
        bounds = surface.get_bounding_rect()
        self.assertGreater(bounds.width, 0)
        self.assertGreater(bounds.height, 0)
        g.running = False

    def test_ax07_form_skills_do_not_replace_normal_attacks(self):
        from types import SimpleNamespace
        from entities.robot_renderer import ax07_special_animation_effect_delay

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        player = scene.player
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        forms = (
            ("fist_basic", "thien_quang", pygame.Rect(400, 440, 60, 40), 0),
            ("sword_basic", "bao_kiem", pygame.Rect(400, 450, 60, 150), 0),
            ("sword_basic", "loi_kiem", pygame.Rect(400, 450, 60, 150), 1),
            ("sword_basic", "rong_uon_luon", pygame.Rect(400, 450, 60, 150), 2),
            ("gun_basic", "cau_plasma", pygame.Rect(400, 450, 60, 150), 0),
        )

        for weapon_id, animation, skill_enemy_rect, skill_index in forms:
            weapon = g.db.weapons[weapon_id]
            player.weapon = weapon
            player.attack_cd = 0
            normal_enemy = SimpleNamespace(rect=pygame.Rect(280, 460, 45, 80))
            scene.enemies = [normal_enemy]
            with patch.object(scene, "damage_enemy") as damage_enemy:
                player.try_attack(scene)
                if weapon["type"] == "sword":
                    damage_enemy.assert_not_called()
                    player.update(0.13, scene)
                    player.update(0.05, scene)
                if weapon["type"] == "gun":
                    damage_enemy.assert_not_called()
                    self.assertEqual(len(scene.projectiles), player.AX07_GATLING_SHOT_COUNT)
                    scene.projectiles.clear()
                else:
                    damage_enemy.assert_called_once_with(
                        normal_enemy, weapon["damage"] * player.damage_mult(),
                    )
            self.assertIsNone(player.special_attack_animation)

            enemy = SimpleNamespace(rect=skill_enemy_rect)
            scene.enemies = [enemy]
            with patch.object(scene, "damage_enemy") as damage_enemy:
                self.assertTrue(player.use_form_skill(skill_index, scene))
                damage_enemy.assert_not_called()
                effect_delay = ax07_special_animation_effect_delay(animation)
                player.update(effect_delay - 0.02, scene)
                damage_enemy.assert_not_called()
                player.update(0.03, scene)
                damage_enemy.assert_called_once_with(
                    enemy, player.form_skills[skill_index]["damage"] * player.damage_mult(),
                )
            self.assertEqual(player.special_attack_animation, animation)

            surface.fill((0, 0, 0, 0))
            player.draw(surface)
            self.assertGreater(surface.get_bounding_rect().width, 0)
            player.special_attack_animation = None
            player.pending_form_skill = None

        player.weapon = g.db.weapons["gun_basic"]
        self.assertEqual(player.form_skills[0]["animation"], "cau_plasma")
        self.assertIsNone(player.form_skills[1])
        self.assertIsNone(player.form_skills[2])

        self.assertTrue(player.use_skill(0, scene))

        g.running = False

    def test_ax07_sword_skills_reach_distant_enemies_in_both_directions(self):
        from types import SimpleNamespace
        from entities.robot_renderer import ax07_special_animation_duration

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        player = scene.player
        player.weapon = g.db.weapons["sword_basic"]
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)

        for slot, reach, damage in ((1, 640, 80), (2, 840, 100)):
            for facing in (1, -1):
                with self.subTest(slot=slot, facing=facing):
                    player.facing = facing
                    player.x = 200 if facing > 0 else config.WIDTH - 200
                    edge = player.x + facing * (10 + reach)
                    inside = pygame.Rect(0, player.y - 140, 40, 120)
                    inside.centerx = edge - facing * 20
                    enemy = SimpleNamespace(rect=inside)
                    outside = SimpleNamespace(rect=inside.move(facing * 40, 0))
                    scene.enemies = [enemy, outside]

                    surface.fill((0, 0, 0, 0))
                    with patch.object(scene, "damage_enemy") as hit:
                        self.assertTrue(player.use_form_skill(slot, scene))
                        duration = ax07_special_animation_duration(player.special_attack_animation)
                        # Superpose the frames to measure the farthest visible effect.
                        for _ in range(int(duration * 30) + 1):
                            player.update(1 / 30, scene)
                            player.draw(surface)
                        hit.assert_called_once_with(enemy, damage)
                    bounds = surface.get_bounding_rect()
                    self.assertTrue(bounds.colliderect(inside))
                    self.assertFalse(bounds.colliderect(outside.rect))
        g.running = False

    def test_held_skill_repeats_after_animation_without_energy_or_dash(self):
        g = make_game()
        g.scenes.change("gameplay")
        scene = g.scenes.current
        player = scene.player
        self.assertFalse(hasattr(player, "energy"))
        self.assertNotIn("energy_cell", g.db.consumables)
        for char in g.db.characters.values():
            self.assertNotIn("dash", char["skills"])
        self.assertTrue(player.use_skill(0, scene))
        self.assertTrue(player.use_skill(0, scene))
        with patch.object(scene, "_controls", return_value=ControlState(form_skill1=True)), \
                patch.object(player, "use_form_skill", wraps=player.use_form_skill) as cast:
            scene.update(0.02)
            scene.update(0.02)
            self.assertEqual(cast.call_count, 1)
            for _ in range(120):
                scene.update(0.05)
                if cast.call_count == 2:
                    break
            self.assertEqual(cast.call_count, 2)

    def test_hud_hides_energy_and_skill_costs(self):
        from ui.hud import draw_player_hud

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        player = g.scenes.current.player

        with patch("ui.hud.draw_bar") as draw_bar, patch("ui.hud.draw_text") as draw_text:
            draw_player_hud(
                g.screen, player, "Kiếm", "Màn 1", "Đợt 1", 0,
            )

        self.assertEqual(draw_bar.call_count, 1)
        rendered_text = [call.args[1] for call in draw_text.call_args_list]
        self.assertFalse(any(
            text.endswith(" NL") and text[:-3].isdigit()
            for text in rendered_text
        ))
        self.assertFalse(any("năng lượng" in text.lower() for text in rendered_text))
        g.running = False

    def test_u_i_o_activate_form_skills_for_current_form(self):
        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        player = scene.player
        scene.weapon_id = "fist_basic"
        scene.weapon = player.weapon = g.db.weapons["fist_basic"]

        controls = iter((
            ControlState(form_skill1=True),
            ControlState(form_skill1=False),
            ControlState(form_skill1=True),
            ControlState(form_skill2=True),
            ControlState(form_skill2=False),
            ControlState(form_skill3=True),
        ))
        with patch.object(scene, "_controls", side_effect=lambda: next(controls)):
            scene.update(0.01)
            self.assertEqual(player.special_attack_animation, "thien_quang")

            player.special_attack_animation = None
            player.special_attack_elapsed = 0
            player.pending_form_skill = None
            scene.switch_weapon()
            scene.switch_weapon()
            self.assertEqual(scene.weapon["type"], "sword")

            scene.update(0.01)
            scene.update(0.01)
            self.assertEqual(player.special_attack_animation, "bao_kiem")

            player.special_attack_animation = None
            player.special_attack_elapsed = 0
            player.pending_form_skill = None
            scene.update(0.01)
            self.assertEqual(player.special_attack_animation, "loi_kiem")

            player.special_attack_animation = None
            player.special_attack_elapsed = 0
            player.pending_form_skill = None
            scene.update(0.01)
            scene.update(0.01)
            self.assertEqual(player.special_attack_animation, "rong_uon_luon")

        g.running = False

    def test_keyboard_maps_u_i_o_to_three_skill_slots(self):
        from tracking.input_sources import KeyboardInput

        keys = defaultdict(bool, {
            pygame.K_u: True,
            pygame.K_i: True,
            pygame.K_o: True,
            pygame.K_k: True,
            pygame.K_l: True,
        })
        with patch("tracking.input_sources.pygame.key.get_pressed", return_value=keys):
            controls = KeyboardInput().get_state()

        self.assertTrue(controls.form_skill1)
        self.assertTrue(controls.form_skill2)
        self.assertTrue(controls.form_skill3)
        self.assertTrue(controls.skill1)
        self.assertTrue(controls.skill2)

    def test_ax07_gun_keeps_run_and_jump_sprite_animations(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "gun_basic"
        g.scenes.change("gameplay", level_id=1)
        player = g.scenes.current.player
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)

        with patch("entities.robot.draw_ax07_gatling_sprite", return_value=True) as draw_gatling:
            player.vx = 100
            player.draw(surface)
            self.assertEqual(draw_gatling.call_args.args[1:3], ("run", 0))

            draw_gatling.reset_mock()
            player.attack_held = True
            player.anim_t = player.AX07_GATLING_MOVE_FRAME_TIME * 3
            player.draw(surface)
            self.assertEqual(draw_gatling.call_args.args[1:3], ("run_fire", 3))

            draw_gatling.reset_mock()
            player.on_ground = False
            player.jump_anim_t = 0.02
            player.draw(surface)
            self.assertEqual(draw_gatling.call_args.args[1:3], ("jump", 0))

            player.jump_anim_t = 0.2
            player.vy = -300
            player.draw(surface)
            self.assertEqual(draw_gatling.call_args.args[1:3], ("jump", 1))

            player.vy = 0
            player.draw(surface)
            self.assertEqual(draw_gatling.call_args.args[1:3], ("jump", 2))

            player.vy = 300
            player.draw(surface)
            self.assertEqual(draw_gatling.call_args.args[1:3], ("jump", 3))

        player.on_ground = True
        player.vx = 100
        player.draw(surface)
        self.assertGreater(surface.get_bounding_rect().width, 0)

        g.running = False

    def test_ax07_run_sound_loops_only_while_running(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        channel = Mock()

        with patch.object(g.audio, "play_sfx", return_value=channel) as play_sfx:
            scene.player.vx = 100
            scene._update_run_sfx()
            play_sfx.assert_called_once_with("Robot_Run", loops=-1)

            scene.player.vx = 0
            scene._update_run_sfx()
            channel.stop.assert_called_once()
            self.assertIsNone(scene.run_sfx_channel)

        g.running = False

    def test_movement_audio_stops_in_air_and_resumes_on_landing(self):
        g = make_game()
        g.save.data["selected_character"] = "blaze"
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        controls = ControlState(move_x=1)
        steps = Mock()
        with patch.object(scene, "_controls", return_value=controls), \
                patch.object(g.audio, "play_sfx", return_value=steps) as play:
            scene.update(0.02)
            scene.update(0.02)
            play.assert_called_once_with("Robot_Run", loops=-1)

            controls.jump = True
            play.reset_mock()
            for _ in range(10):
                scene.update(0.02)
            steps.stop.assert_called_once()
            play.assert_not_called()

            controls.jump = False
            play.reset_mock()
            for _ in range(32):
                scene.update(0.02)
            self.assertTrue(scene.player.on_ground)
            play.assert_called_once_with("Robot_Run", loops=-1)

            scene.player.x = scene.player.world_width - 40
            scene.update(0.02)
            self.assertIsNone(scene.run_sfx_channel)
            play.assert_called_once_with("Robot_Run", loops=-1)

    def test_punch_sound_plays_on_fist_attack_and_stops_on_pause(self):
        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        scene.weapon_id = "fist_basic"
        scene.weapon = scene.player.weapon = g.db.weapons["fist_basic"]
        sound = Mock()
        with patch.object(scene, "_controls", return_value=ControlState(attack=True)), \
                patch("core.audio_manager.pygame.mixer.Sound", return_value=sound) as load:
            scene.update(0.02)
            load.assert_called_once_with(str(config.ASSETS_DIR / "audio/sfx/Robot_Jump.wav"))
            sound.play.assert_called_once_with(loops=0)
            scene._set_paused(True)
            sound.stop.assert_called_once()

    def test_audio_manager_reloads_replaced_sound_with_same_name(self):
        from core.audio_manager import AudioManager

        with tempfile.TemporaryDirectory() as temp_dir:
            audio_dir = Path(temp_dir) / "audio" / "sfx"
            audio_dir.mkdir(parents=True)
            (audio_dir / "gatling_6_vien.wav").write_bytes(b"old wav")
            sound_path = audio_dir / "gatling_6_vien.mp3"
            sound_path.write_bytes(b"old sound")
            sounds = [Mock(), Mock()]

            with patch("core.audio_manager.config.ASSETS_DIR", Path(temp_dir)), \
                    patch("core.audio_manager.pygame.mixer.Sound", side_effect=sounds) as load_sound:
                audio = AudioManager()
                audio.play_sfx("gatling_6_vien")
                sound_path.write_bytes(b"replacement sound")
                audio.play_sfx("gatling_6_vien")

            self.assertEqual(load_sound.call_count, 2)
            self.assertTrue(all(
                call.args[0].endswith("gatling_6_vien.mp3")
                for call in load_sound.call_args_list
            ))

    def test_ax07_run_fire_gatling_shots_follow_the_moving_muzzle(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "gun_basic"
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        player = scene.player
        player.vx = 100

        with patch.object(scene, "play_gatling_sfx"):
            player.try_attack(scene)

        first, delayed = scene.projectiles[:2]
        self.assertAlmostEqual(
            first.x,
            player.x + player.AX07_GATLING_RUNNING_MUZZLE_OFFSET[0] - 2,
        )
        self.assertAlmostEqual(
            first.y,
            player.y - player.AX07_GATLING_RUNNING_MUZZLE_OFFSET[1],
        )

        player.x += 24
        delayed.update(0.04)
        self.assertFalse(delayed.active)
        self.assertAlmostEqual(
            delayed.x,
            player.x + player.AX07_GATLING_RUNNING_MUZZLE_OFFSET[0] - 2,
        )
        delayed.update(0.05)
        self.assertTrue(delayed.active)
        self.assertAlmostEqual(
            delayed.x,
            player.x + player.AX07_GATLING_RUNNING_MUZZLE_OFFSET[0] - 2
            + player.weapon["projectile_speed"] * 0.01,
        )
        g.running = False

    def test_level_one_parallax_camera_tracks_player(self):
        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        self.assertEqual(scene.player.world_width, config.WIDTH * 3)

        scene.player.x = config.WIDTH + 100
        scene._update_camera()
        self.assertEqual(scene.camera_x, scene.player.x - config.WIDTH // 2)

        left_view = pygame.Surface((config.WIDTH, config.HEIGHT))
        right_view = pygame.Surface((config.WIDTH, config.HEIGHT))
        scene.level.draw_background(left_view, 0, 0)
        scene.level.draw_background(right_view, 0, scene.camera_x)
        self.assertTrue(
            any(
                left_view.get_at((x, y)) != right_view.get_at((x, y))
                for x in range(0, config.WIDTH, 32)
                for y in range(0, config.HEIGHT, 32)
            )
        )

        scene.player.x = scene.player.world_width - 40
        scene._update_camera()
        self.assertEqual(scene.camera_x, scene.player.world_width - config.WIDTH)
        g.running = False

    def test_levels_two_to_five_use_their_parallax_backgrounds(self):
        g = make_game()
        for level_id in (2, 3, 4, 5):
            g.scenes.change("gameplay", level_id=level_id)
            scene = g.scenes.current
            self.assertEqual(scene.player.world_width, config.WIDTH * 3)
            self.assertEqual(len(scene.level._background_layers), 5)

            left_view = pygame.Surface((config.WIDTH, config.HEIGHT))
            right_view = pygame.Surface((config.WIDTH, config.HEIGHT))
            scene.level.draw_background(left_view, 0, 0)
            scene.level.draw_background(right_view, 0, scene.level.world_width - config.WIDTH)
            self.assertTrue(
                any(
                    left_view.get_at((x, y)) != right_view.get_at((x, y))
                    for x in range(0, config.WIDTH, 32)
                    for y in range(0, config.HEIGHT, 32)
                )
            )
        g.running = False

    def test_level_one_enemies_use_animated_quai_vat_sprite(self):
        from entities.enemy import _load_quai_vat_frames
        from entities.projectile import _load_small_enemy_shot_frames

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        scene._spawn("scout")
        enemy = scene.enemies[-1]
        self.assertTrue(enemy.use_animated_sprite)
        self.assertFalse(enemy.ranged)
        enemy.x = config.WIDTH // 2

        frames, durations = _load_quai_vat_frames()
        self.assertEqual(len(frames), 9)
        self.assertEqual(len(durations), 9)
        self.assertTrue(all(duration > 0 for duration in durations))

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        enemy.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        for wave in scene.level.waves[1:3]:
            ranged_types = {
                group["type"] for group in wave["enemies"]
                if g.db.enemies[group["type"]]["ranged"]
            }
            melee_types = {
                group["type"] for group in wave["enemies"]
                if not g.db.enemies[group["type"]]["ranged"]
            }
            self.assertTrue(ranged_types)
            self.assertTrue(melee_types)

        scene._spawn("gunner")
        gunner = scene.enemies[-1]
        self.assertTrue(gunner.ranged)
        gunner.x = scene.player.x + 450
        gunner.update(1.0, scene.player, scene.projectiles)
        self.assertEqual(len(scene.projectiles), 1)
        self.assertEqual(scene.projectiles[0].sprite, "small_enemy")
        shot_frames = _load_small_enemy_shot_frames()
        self.assertEqual(len(shot_frames), 8)
        surface.fill((0, 0, 0, 0))
        scene.projectiles[0].draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        g.scenes.change("gameplay", level_id=2)
        scene = g.scenes.current
        scene._spawn("scout")
        g.running = False

    def test_level_two_enemy_uses_separate_projectile_and_hit_effect(self):
        from entities.projectile import Projectile
        from entities.projectile import _load_level2_enemy_shot_frames
        from entities.enemy import _load_level2_enemy_sprites

        g = make_game()
        g.scenes.change("gameplay", level_id=2)
        scene = g.scenes.current
        scene._spawn("gunner")
        gunner = scene.enemies[-1]
        gunner.x = scene.player.x + 450
        gunner.update(1.0, scene.player, scene.projectiles)

        self.assertEqual(len(scene.projectiles), 1)
        self.assertEqual(scene.projectiles[0].sprite, "level2_enemy")
        self.assertEqual(len(_load_level2_enemy_shot_frames()), 4)
        idle, moving, attack = _load_level2_enemy_sprites()
        self.assertEqual(len(moving), 8)
        self.assertEqual(len(attack), 6)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        scene.projectiles[0].draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        scene.enemies.clear()
        scene.projectiles.clear()
        scene._spawn("scout")
        melee_enemy = scene.enemies[-1]
        scene.player.hp -= 1
        melee_enemy.x = scene.player.x
        melee_enemy.touch_cd = 0
        scene.player.invuln = 0
        scene.update(0)
        self.assertEqual(len(scene.player_hit_effects), 1)
        self.assertGreater(melee_enemy.attack_t, 0)

        scene.enemies.clear()
        scene.projectiles.clear()
        scene.player_hit_effects.clear()
        scene.player.hp = scene.player.max_hp
        scene.player.invuln = 0
        scene.projectiles.append(Projectile(
            scene.player.x, scene.player.y - 80, 0, 0, 10, "enemy"
        ))
        scene.update(1 / 60)
        self.assertLess(scene.player.hp, scene.player.max_hp)
        self.assertEqual(len(scene.player_hit_effects), 1)
        g.running = False

    def test_level_two_enemies_use_idle_moving_and_attack_sprites(self):
        from entities.enemy import _load_level2_enemy_sprites, _scaled_level2_enemy_sprites

        g = make_game()
        g.scenes.change("gameplay", level_id=2)
        scene = g.scenes.current
        scene._spawn("scout")
        enemy = scene.enemies[-1]
        idle, moving, attack = _load_level2_enemy_sprites()

        self.assertTrue(enemy.use_animated_sprite)
        self.assertEqual(enemy.level_id, 2)
        self.assertEqual(len(moving), 8)
        self.assertEqual(len(attack), 6)
        self.assertGreater(idle.get_width(), idle.get_height())
        self.assertTrue(all(frame.get_width() > 0 for frame in moving))
        self.assertEqual(enemy.rect.height, 120)
        idle_scaled, moving_scaled, attack_scaled = _scaled_level2_enemy_sprites(
            enemy.LEVEL2_SPRITE_HEIGHT * enemy.scale,
            enemy.facing,
        )
        self.assertTrue(all(frame.get_height() == 120 for frame in moving_scaled))
        self.assertTrue(all(frame.get_height() == 120 for frame in attack_scaled))
        self.assertTrue(all(frame.get_size() == idle_scaled.get_size() for frame in moving_scaled))
        self.assertTrue(all(frame.get_size() == idle_scaled.get_size() for frame in attack_scaled))
        idle_mask = pygame.mask.from_surface(idle_scaled, 8).get_bounding_rects()[0]
        for frame in moving_scaled:
            moving_mask = pygame.mask.from_surface(frame, 8).get_bounding_rects()[0]
            self.assertLessEqual(abs(moving_mask.width - idle_mask.width), 1)
            self.assertLessEqual(abs(moving_mask.height - idle_mask.height), 1)
        for frame in _scaled_level2_enemy_sprites(
            enemy.LEVEL2_SPRITE_HEIGHT * enemy.scale,
            enemy.facing,
        )[1]:
            rects = pygame.mask.from_surface(frame, 8).get_bounding_rects()
            self.assertTrue(rects)
            self.assertEqual(max(rect.bottom for rect in rects), frame.get_height())

        enemy.moving = False
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        enemy.draw(surface)
        idle_pixels = pygame.image.tobytes(surface, "RGBA")

        enemy.moving = True
        surface.fill((0, 0, 0, 0))
        enemy.draw(surface)
        moving_pixels = pygame.image.tobytes(surface, "RGBA")
        self.assertNotEqual(idle_pixels, moving_pixels)
        g.running = False

    def test_level_three_entities_use_ground_and_enemy_animations(self):
        from entities.enemy import _load_level2_enemy_sprites

        g = make_game()
        g.scenes.change("gameplay", level_id=3)
        scene = g.scenes.current
        self.assertEqual(scene.level.ground_y, 500)
        self.assertEqual(scene.player.y, 500)

        scene._spawn("scout")
        scout = scene.enemies[-1]
        self.assertTrue(scout.use_animated_sprite)
        self.assertEqual(scout.y, 500)
        self.assertEqual(len(_load_level2_enemy_sprites()[1]), 8)
        self.assertEqual(len(_load_level2_enemy_sprites()[2]), 6)

        scene._spawn("gunner")
        gunner = scene.enemies[-1]
        gunner.x = scene.player.x + 450
        gunner.update(1.0, scene.player, scene.projectiles)
        self.assertEqual(scene.projectiles[-1].sprite, "level2_enemy")

        scene._spawn("boss_guardian")
        boss = scene.enemies[-1]
        self.assertEqual(boss.y, 500)
        self.assertEqual(boss.rect.bottom, 500)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        scout.draw(surface)
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        g.running = False

    def test_level_one_ends_with_large_animated_boss(self):
        from entities.boss import _load_boss_frames

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        self.assertEqual(
            scene.level.waves[-1]["enemies"],
            [{"type": "boss_guardian", "count": 1}],
        )

        scene._spawn("boss_guardian")
        boss = scene.enemies[-1]
        boss.x = config.WIDTH // 2
        frames, durations = _load_boss_frames()
        self.assertEqual(len(frames), 9)
        self.assertEqual(len(durations), 9)
        self.assertEqual(boss.rect.height, 384)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        shots = []
        boss.shoot(scene.player, shots)
        self.assertEqual(len(shots), 3)
        self.assertTrue(all(shot.sprite == "boss" for shot in shots))
        self.assertEqual({shot.vy for shot in shots}, {-140, 0, 140})
        surface.fill((0, 0, 0, 0))
        shots[1].draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        g.running = False

    def test_level_two_boss_uses_movement_attack_and_drill_frames(self):
        from entities.boss import (
            _load_level2_boss_frames,
            _load_level2_stomp_effect,
            _load_level2_stomp_frames,
        )

        g = make_game()
        g.scenes.change("gameplay", level_id=2)
        scene = g.scenes.current
        self.assertEqual(
            scene.level.waves[-1]["enemies"],
            [{"type": "boss_titan", "count": 1}],
        )

        scene._spawn("boss_titan")
        boss = scene.enemies[-1]
        boss.x = config.WIDTH // 2
        movement, attack, drill = _load_level2_boss_frames()
        self.assertEqual(len(movement), 6)
        self.assertEqual(len(attack), 6)
        self.assertEqual(len(drill), 6)
        self.assertEqual(len(_load_level2_stomp_frames()), 6)
        self.assertGreater(_load_level2_stomp_effect().get_width(), 1000)
        self.assertEqual(boss.rect.height, 230)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        shots = []
        boss.shoot(scene.player, shots)
        self.assertEqual(len(shots), 1)
        self.assertEqual(shots[0].sprite, "boss_drill")
        self.assertEqual(shots[0].sprite_width, 180)
        self.assertEqual(shots[0].radius, 90)
        self.assertEqual(shots[0].y, boss.y - boss.LEVEL2_MUZZLE_Y)
        self.assertEqual(abs(shots[0].vx), boss.LEVEL2_DRILL_SPEED)
        self.assertEqual(shots[0].rect.width, 180)
        self.assertEqual(shots[0].rect.height, 68)
        self.assertGreater(boss.attack_t, 0)
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        surface.fill((0, 0, 0, 0))
        shots[0].draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        boss.stomp_t = 0
        scene.player.x = boss.x + 200
        boss.update(0, scene.player, scene.projectiles)
        self.assertGreater(boss.stomp_phase_t, 0)
        boss.update(0.66, scene.player, scene.projectiles)
        self.assertTrue(boss.laser_hits_player(scene.player))
        self.assertFalse(boss.laser_hits_player(scene.player))
        boss.draw(surface)
        boss.draw_laser(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        g.running = False

    def test_level_three_boss_visible_feet_stay_on_player_ground(self):
        g = make_game()
        g.scenes.change("gameplay", level_id=3)
        scene = g.scenes.current
        scene._spawn("boss_guardian")
        boss = scene.enemies[-1]
        boss.x = 680
        surface = pygame.Surface(g.screen.get_size(), pygame.SRCALPHA)
        for facing in (1, -1):
            boss.facing = facing
            for phase, count in (("idle", 8), ("fire", 6)):
                boss.laser_phase = phase
                for i in range(count):
                    boss.anim_t = (i + 0.5) / 10
                    boss.laser_phase_t = (i + 0.5) * boss.LASER_FIRE_DURATION / count
                    surface.fill((0, 0, 0, 0))
                    boss.draw(surface, camera_x=80)
                    self.assertEqual(surface.get_bounding_rect(min_alpha=100).bottom,
                                     scene.player.rect.bottom)

    def test_shop_mechs_animate_in_game(self):
        g = make_game()
        surface = pygame.Surface((520, 380), pygame.SRCALPHA)
        g.save.data["equipped_weapon"] = "fist_basic"
        for key in ("blaze", "volt", "titan", "shade"):
            g.save.data["selected_character"] = key
            g.scenes.change("gameplay", level_id=3)
            robot = g.scenes.current.player
            robot.x, robot.y = 340, 330
            def frame():
                surface.fill((0, 0, 0, 0))
                robot.draw(surface, camera_x=80)
                bounds = surface.get_bounding_rect(min_alpha=100)
                self.assertGreater(bounds.height, 110)
                if robot.on_ground:
                    self.assertEqual(bounds.bottom, robot.y)
                return pygame.image.tobytes(surface, "RGBA")

            idle = frame()
            robot.anim_t = 0.55
            self.assertNotEqual(idle, frame())
            robot.vx = 220
            run = frame()
            robot.anim_t = 0.15
            self.assertNotEqual(run, frame())
            robot.on_ground = False
            jump = frame()
            robot.jump_anim_t = 0.36
            self.assertNotEqual(jump, frame())
            robot.on_ground = True
            robot.vx = 0
            robot.try_attack(g.scenes.current)
            windup = frame()
            robot.swing_t *= 0.6
            self.assertNotEqual(windup, frame())
            self.assertGreater(surface.get_bounding_rect().right, 300)
            robot.facing = -1
            frame()
            self.assertLess(surface.get_bounding_rect().left, 220)

    def test_level_three_boss_uses_movement_frames(self):
        from entities.boss import _load_level3_boss_frames, _load_level3_laser_frames

        g = make_game()
        g.scenes.change("gameplay", level_id=3)
        scene = g.scenes.current
        scene._spawn("boss_guardian")
        boss = scene.enemies[-1]
        boss.x = config.WIDTH // 2

        frames = _load_level3_boss_frames()
        attack_frames, beam_frames = _load_level3_laser_frames()
        self.assertEqual(len(frames), 8)
        self.assertEqual(len(attack_frames), 6)
        self.assertEqual(len(beam_frames), 4)
        self.assertEqual(boss.rect.height, 384)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        boss.anim_t = 0.8
        surface.fill((0, 0, 0, 0))
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        boss._start_laser(scene.player)
        boss.update(boss.LASER_CHARGE_DURATION, scene.player, scene.projectiles)
        surface.fill((0, 0, 0, 0))
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        boss.update(boss.LASER_WINDUP_DURATION, scene.player, scene.projectiles)
        surface.fill((0, 0, 0, 0))
        boss.draw_laser(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        g.running = False

    def test_player_damage_uses_pixel_frost_nova_effect(self):
        g = make_game()
        g.scenes.change("gameplay", level_id=5)
        scene = g.scenes.current

        scene._add_player_hit_effect(500, 500)
        self.assertEqual(len(scene.player_hit_effects), 1)
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        effect = scene.player_hit_effects[0]
        effect.draw(surface, "back")
        effect.draw(surface, "front")
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        effect.update(effect.duration)
        self.assertFalse(effect.alive)
        surface.fill((0, 0, 0, 0))
        scene.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        g.running = False

    def test_shield_animates_blocks_hits_and_expires(self):
        from characters.skills.shield import Shield

        g = make_game()
        g.scenes.change("gameplay")
        scene = g.scenes.current
        player = scene.player
        surface = pygame.Surface(g.screen.get_size(), pygame.SRCALPHA)

        def render():
            surface.fill((0, 0, 0, 0))
            player.draw(surface, camera_x=50)
            return pygame.image.tobytes(surface, "RGBA")

        original = render()
        hp = player.hp
        Shield().activate(player, scene)
        shielded = render()
        self.assertNotEqual(original, shielded)
        player.take_damage(25)
        self.assertEqual(player.hp, hp)
        self.assertNotEqual(shielded, render())
        for _ in range(3):
            scene.switch_weapon()
            player.update(0.1, scene)
            render()
            self.assertGreater(surface.get_at((round(player.x - 50), round(player.y - 253))).a, 0)
        player.update(2.8, scene)
        self.assertEqual(player.shield_t, 0)
        self.assertEqual(render(), original)
        player.take_damage(25)
        self.assertLess(player.hp, hp)
        g.running = False

    def test_ax07_stays_visible_when_damaged(self):
        g = make_game()
        g.save.data["selected_character"] = "ax07"
        g.save.data["equipped_weapon"] = "gun_basic"
        g.scenes.change("gameplay", level_id=1)
        player = g.scenes.current.player
        player.take_damage(5)
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)

        with patch("entities.robot.draw_ax07_gatling_sprite", return_value=True) as draw_gatling:
            player.anim_t = 0
            player.draw(surface)
            player.anim_t = 0.05
            player.draw(surface)

        self.assertEqual(draw_gatling.call_count, 2)
        g.running = False

    def test_level_five_entities_and_currency_use_same_ground(self):
        from entities.currency_drop import CurrencyDrop
        from entities.boss import (
            _load_level5_boss_frames,
            _load_level5_ultimate_frames,
        )

        g = make_game()
        g.scenes.change("gameplay", level_id=5)
        scene = g.scenes.current
        self.assertEqual(scene.level.ground_y, 545)
        self.assertEqual(scene.player.y, 545)

        scene._spawn("scout")
        enemy = scene.enemies[-1]
        self.assertEqual(enemy.y, 545)

        scene._spawn("boss_titan")
        boss = scene.enemies[-1]
        self.assertEqual(boss.y, 545)
        idle, movement = _load_level5_boss_frames()
        self.assertTrue(pygame.mask.from_surface(idle).count() > 0)
        self.assertEqual(len(movement), 8)
        ultimate = _load_level5_ultimate_frames()
        self.assertEqual(len(ultimate), 3)
        self.assertTrue(all(pygame.mask.from_surface(frame).count() > 100 for frame in ultimate))

        boss.hp = boss.max_hp * 0.5
        boss.update(0, scene.player, scene.projectiles)
        self.assertEqual(boss.laser_phase, "charge")
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        boss.draw_laser(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        drop = CurrencyDrop("coin", 400, 300, 10, ground_y=scene.level.ground_y)
        for _ in range(120):
            drop.update(1 / 60)
        self.assertAlmostEqual(drop.y, scene.level.ground_y - 18)
        g.running = False

    def test_level_five_enemies_use_lv5_idle_and_movement_sprites(self):
        from entities.enemy import (
            _load_level5_gif_attack_frames,
            _load_level5_attack_effect_frames,
            _load_level5_enemy_sprites,
            _scaled_level5_gif_attack_frames,
            _scaled_level5_enemy_sprites,
        )
        from entities.projectile import _load_level5_enemy_shot_frames

        g = make_game()
        g.scenes.change("gameplay", level_id=5)
        scene = g.scenes.current

        idle, moving, attack = _load_level5_enemy_sprites()
        self.assertGreater(idle.get_width(), 0)
        self.assertEqual(len(moving), 8)
        self.assertEqual(len(attack), 8)
        attack_images = [pygame.image.tostring(frame, "RGBA") for frame in attack]
        self.assertEqual(len(set(attack_images)), 8)
        gif_frames, gif_durations = _load_level5_gif_attack_frames()
        self.assertEqual(len(gif_frames), 6)
        self.assertEqual(len(gif_durations), 6)
        scaled_frames, _ = _scaled_level5_gif_attack_frames(210, 1)
        self.assertTrue(all(frame.get_height() == 210 for frame in scaled_frames))
        self.assertTrue(all(pygame.mask.from_surface(frame).count() > 0 for frame in scaled_frames))
        idle_scaled, _, _ = _scaled_level5_enemy_sprites(210, 1)
        self.assertTrue(all(frame.get_width() <= idle_scaled.get_width() for frame in scaled_frames))

        scene._spawn("scout")
        enemy = scene.enemies[-1]
        self.assertTrue(enemy.use_animated_sprite)
        enemy.moving = True
        enemy.x = scene.player.x + 500
        enemy.update(0.1, scene.player, scene.projectiles)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        enemy.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        scene._spawn("gunner")
        gunner = scene.enemies[-1]
        gunner.x = scene.player.x + 450
        gunner.update(1.0, scene.player, scene.projectiles)
        self.assertEqual(len(scene.projectiles), 1)
        self.assertEqual(scene.projectiles[-1].sprite, "level5_enemy")
        shot_frames = _load_level5_enemy_shot_frames()
        self.assertEqual(len(shot_frames), 4)
        shot_images = [pygame.image.tostring(frame, "RGBA") for frame in shot_frames]
        self.assertGreater(len(set(shot_images)), 0)
        self.assertTrue(all(
            pygame.mask.from_surface(frame).count() > 100
            for frame in shot_frames
        ))
        self.assertTrue(all(frame.get_height() == 256 for frame in shot_frames))
        from entities.projectile import _projectile_sprite
        right_projectile = _projectile_sprite("level5_enemy", 112, 0, 0)
        left_projectile = _projectile_sprite("level5_enemy", 112, 0, 180)
        self.assertTrue(pygame.mask.from_surface(right_projectile).count() > 100)
        self.assertTrue(pygame.mask.from_surface(left_projectile).count() > 100)
        projectile = scene.projectiles[-1]
        self.assertGreater(projectile.rect.height, 0)
        self.assertEqual(projectile.sprite_width, 112)

        before = len(scene.projectiles)
        scene._spawn("boss_guardian")
        boss = scene.enemies[-1]
        boss.shoot(scene.player, scene.projectiles)
        boss_projectiles = scene.projectiles[before:]
        self.assertEqual(len(boss_projectiles), 3)
        self.assertTrue(all(pr.sprite == "level5_enemy" for pr in boss_projectiles))
        self.assertTrue(all(pr.rect.width > 0 and pr.rect.height > 0 for pr in boss_projectiles))

        scene._spawn("brute")
        melee = scene.enemies[-1]
        melee.x = scene.player.x + 60
        melee.attack_t = melee.LEVEL5_ATTACK_DURATION
        melee.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)
        g.running = False

    def test_level_four_entities_use_all_lv4_animation_states(self):
        from entities.boss import _load_level4_boss_frames
        from entities.boss import _load_level4_laser_frames, _load_level4_ultimate_frames
        from entities.enemy import (
            _load_level4_enemy_sprites,
            _load_level4_gif_attack_frames,
            _scaled_level4_gif_attack_frames,
        )
        from entities.projectile import (
            _load_level4_boss_shot_frames,
            _load_level4_enemy_shot_frames,
        )

        g = make_game()
        g.scenes.change("gameplay", level_id=4)
        scene = g.scenes.current
        self.assertEqual(scene.level.ground_y, 550)
        self.assertEqual(scene.player.y, 550)

        idle, moving, attack = _load_level4_enemy_sprites()
        self.assertEqual(len(idle), 1)
        self.assertEqual(len(moving), 8)
        self.assertEqual(len(attack), 8)
        self.assertTrue(all(pygame.mask.from_surface(frame).count() > 0 for frame in attack))
        self.assertEqual(len(_load_level4_enemy_shot_frames()), 6)
        self.assertEqual(len(_load_level4_boss_shot_frames()), 6)
        attack_frames, attack_durations = _load_level4_gif_attack_frames()
        self.assertEqual(len(attack_frames), 6)
        self.assertEqual(len(attack_durations), 6)
        scaled_attack, _ = _scaled_level4_gif_attack_frames(210, 1)
        self.assertTrue(all(frame.get_height() == 210 for frame in scaled_attack))
        idle_frames_scaled, _, _ = __import__(
            "entities.enemy", fromlist=["_scaled_level4_enemy_sprites"]
        )._scaled_level4_enemy_sprites(210, 1)
        idle_scaled = idle_frames_scaled[0]
        idle_mask = pygame.mask.from_surface(idle_scaled).get_bounding_rects()[0]
        for frame in scaled_attack:
            attack_mask = pygame.mask.from_surface(frame).get_bounding_rects()[0]
            self.assertGreater(attack_mask.height, idle_mask.height * 0.45)

        boss_idle, boss_moving, boss_attack, boss_ultimate = _load_level4_boss_frames()
        self.assertEqual(len(boss_idle), 1)
        self.assertEqual(len(boss_moving), 8)
        self.assertEqual(len(boss_attack), 8)
        self.assertEqual(len(boss_ultimate), 3)
        self.assertEqual(len(_load_level4_ultimate_frames()), 3)
        self.assertEqual(len(_load_level4_laser_frames()), 3)

        scene._spawn("gunner")
        enemy = scene.enemies[-1]
        enemy.moving = True
        enemy.shoot(scene.player, scene.projectiles)
        enemy.draw(g.screen)
        self.assertEqual(enemy.attack_t, 0)
        self.assertEqual(scene.projectiles[-1].sprite, "level4_enemy")

        scene._spawn("brute")
        melee_enemy = scene.enemies[-1]
        melee_enemy.x = scene.player.x
        melee_enemy.touch_cd = 0
        melee_enemy.attack_t = 0
        ground_y = melee_enemy.y
        melee_enemy.update(0, scene.player, scene.projectiles)
        self.assertGreater(melee_enemy.attack_t, 0)
        self.assertEqual(melee_enemy.y, ground_y)
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        melee_enemy.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        scene._spawn("boss_titan")
        boss = scene.enemies[-1]
        boss.x = config.WIDTH // 2
        self.assertEqual(boss.rect.height, round(190 * boss.scale))
        boss.moving = True
        boss.draw(g.screen)
        boss.shoot(scene.player, scene.projectiles)
        self.assertGreater(boss.attack_t, 0)
        self.assertEqual(scene.projectiles[-1].sprite, "level4_boss")
        chest_x, chest_y = boss.chest_position
        direction = 1 if scene.player.x > boss.x else -1
        self.assertAlmostEqual(scene.projectiles[-1].x, chest_x + direction * 18 * boss.scale)
        self.assertAlmostEqual(scene.projectiles[-1].y, chest_y)

        boss.hp = boss.max_hp * 0.5
        boss.update(0, scene.player, scene.projectiles)
        self.assertNotEqual(boss.laser_phase, "idle")
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        boss.draw(surface)
        boss.draw_laser(surface)
        g.running = False

    def test_guardian_laser_uses_both_health_thresholds_and_stays_queued(self):
        from entities.boss import (
            _load_laser_charge_frames,
            _load_laser_full_beam,
            _load_laser_windup_frames,
            _scaled_laser_charge_frames,
        )

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        scene._spawn("boss_guardian")
        boss = scene.enemies[-1]
        boss.x = scene.player.x + 450
        boss.hp = boss.max_hp * 0.5
        boss.update(0, scene.player, scene.projectiles)
        self.assertEqual(boss.laser_phase, "charge")
        self.assertTrue(boss.laser_50_triggered)

        self.assertEqual(len(_load_laser_charge_frames()), 12)
        self.assertEqual(len(_load_laser_windup_frames()), 4)
        self.assertGreater(_load_laser_full_beam().get_width(), 1000)
        chest_x, chest_y = boss.chest_position
        self.assertEqual(chest_x, boss.x)
        self.assertAlmostEqual(chest_y, boss.y - boss.rect.height * 0.52)
        charge_frames = _scaled_laser_charge_frames(
            round(boss.rect.height * boss.LASER_CHARGE_CORE_SCALE)
        )
        self.assertLess(charge_frames[0].get_height(), boss.rect.height * 0.4)

        beam_surface = pygame.Surface((1400, 200), pygame.SRCALPHA)
        for facing, ratio in (
            (1, boss.LASER_WINDUP_MUZZLE_RATIO),
            (-1, boss.LASER_WINDUP_MUZZLE_RATIO),
            (1, boss.LASER_FULL_MUZZLE_RATIO),
            (-1, boss.LASER_FULL_MUZZLE_RATIO),
        ):
            rect = boss._laser_image_rect(beam_surface, (chest_x, chest_y), 100, facing, ratio)
            source_x = ratio if facing > 0 else 1 - ratio
            emitter_x = rect.left + round(beam_surface.get_width() * source_x)
            self.assertAlmostEqual(emitter_x, chest_x - 100, delta=1)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        boss.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        boss.hp = boss.max_hp * 0.25
        boss.update(boss.LASER_CHARGE_DURATION, scene.player, scene.projectiles)
        self.assertEqual(boss.laser_phase, "windup")
        boss.draw_laser(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        boss.update(boss.LASER_WINDUP_DURATION, scene.player, scene.projectiles)
        self.assertEqual(boss.laser_phase, "fire")
        self.assertTrue(boss.laser_25_triggered)
        self.assertTrue(boss.laser_pending)
        self.assertTrue(boss.laser_hits_player(scene.player))
        surface.fill((0, 0, 0, 0))
        boss.draw_laser(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        boss.update(boss.LASER_FIRE_DURATION + boss.LASER_RECOVERY_DURATION + 0.01,
                    scene.player, scene.projectiles)
        self.assertEqual(boss.laser_phase, "charge")
        self.assertFalse(boss.laser_pending)
        g.running = False

    def test_enemy_melee_and_projectile_hits_play_effects(self):
        from entities.projectile import Projectile

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        scene._spawn("scout")
        enemy = scene.enemies[-1]
        enemy.x = scene.player.x + 20
        scene.player.hp = scene.player.max_hp
        scene.player.invuln = 0

        scene.update(1 / 60)
        self.assertLess(scene.player.hp, scene.player.max_hp)
        self.assertEqual(len(scene.player_hit_effects), 1)

        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        scene.draw(surface)
        self.assertGreater(pygame.mask.from_surface(surface).count(), 0)

        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        scene.projectiles.append(Projectile(
            scene.player.x, scene.player.y - 80, 0, 0, 8, "enemy"
        ))
        scene.player.invuln = 0
        scene.update(1 / 60)
        self.assertLess(scene.player.hp, scene.player.max_hp)
        self.assertEqual(len(scene.player_hit_effects), 1)
        g.running = False

    def test_level_four_currency_drops_use_level_ground(self):
        from entities.currency_drop import CurrencyDrop

        g = make_game()
        g.scenes.change("gameplay", level_id=4)
        scene = g.scenes.current
        drop = CurrencyDrop("coin", 400, 300, 10, ground_y=scene.level.ground_y)

        for _ in range(120):
            drop.update(1 / 60)

        self.assertAlmostEqual(drop.y, scene.level.ground_y - 18)
        g.running = False

    def test_enemy_and_boss_drop_collectible_currency(self):
        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current

        scene._spawn("gunner")
        enemy = scene.enemies[-1]
        enemy.x = scene.player.x + 300
        enemy.hp = 1
        scene.damage_enemy(enemy, 1)
        self.assertEqual(len(scene.enemy_hit_effects), 1)
        scene.update(0)

        self.assertEqual(len(scene.currency_drops), 1)
        self.assertEqual(scene.currency_drops[0].currency, "coin")
        self.assertEqual(scene.currency_drops[0].value, 10)
        self.assertEqual(scene.coins_earned, 0)
        scene.draw(g.screen)

        scene.player.x = scene.currency_drops[0].x
        scene.currency_drops[0].x = scene.player.x
        scene.currency_drops[0].y = scene.player.y - 18
        scene.update(0)
        self.assertEqual(scene.coins_earned, 10)
        self.assertEqual(scene.currency_drops, [])

        scene._spawn("boss_guardian")
        boss = scene.enemies[-1]
        boss.x = scene.player.x + 400
        boss.hp = 1
        scene.damage_enemy(boss, 1)
        self.assertEqual(len(scene.enemy_hit_effects), 2)
        scene.update(0)

        self.assertEqual(len(scene.currency_drops), 5)
        self.assertTrue(all(drop.currency == "gem" for drop in scene.currency_drops))
        self.assertTrue(all(drop.value == 10 for drop in scene.currency_drops))

        for drop in scene.currency_drops:
            drop.x = scene.player.x
            drop.y = scene.player.y - 18
        scene.update(0)
        self.assertEqual(scene.gems_earned, 50)
        self.assertEqual(scene.currency_drops, [])

        coins_before = g.save.balance("coin")
        gems_before = g.save.balance("gem")
        scene._finish(won=True)
        self.assertEqual(g.save.balance("coin"), coins_before + 210)
        self.assertEqual(g.save.balance("gem"), gems_before + 50)
        g.running = False

    def test_enemy_and_boss_sprites_do_not_flash_white_when_hit(self):
        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        surface_size = (config.WIDTH, config.HEIGHT)

        for enemy_type in ("scout", "boss_guardian"):
            scene._spawn(enemy_type)
            target = scene.enemies[-1]
            target.x = 500
            before = pygame.Surface(surface_size, pygame.SRCALPHA)
            target.draw(before, scene.camera_x)
            bounds = target.rect.move(-round(scene.camera_x), 0).clip(before.get_rect())

            target.take_damage(1)
            after = pygame.Surface(surface_size, pygame.SRCALPHA)
            target.draw(after, scene.camera_x)
            self.assertEqual(
                pygame.image.tobytes(before.subsurface(bounds), "RGBA"),
                pygame.image.tobytes(after.subsurface(bounds), "RGBA"),
            )
            self.assertFalse(hasattr(target, "flash"))

        g.running = False

    def test_winning_level_draws_portal_and_enters_next_level(self):
        from scenes.gameplay_scene import _load_portal_frames

        g = make_game()
        g.scenes.change("gameplay", level_id=1)
        scene = g.scenes.current
        frames = _load_portal_frames()

        self.assertEqual(len(frames), 8)
        self.assertTrue(all(frame.get_width() > 0 for frame in frames))
        self.assertTrue(all(frame.get_height() > 0 for frame in frames))

        scene.wave_index = len(scene.level.waves) - 1
        scene.update(0)
        self.assertTrue(scene.portal_active)
        self.assertEqual(scene.state, "playing")
        scene.camera_x = scene.level.world_width - config.WIDTH
        surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        scene.draw(surface)
        first_frame = surface.copy()

        scene.update(scene.PORTAL_FRAME_DURATION)
        surface.fill((0, 0, 0, 0))
        scene.draw(surface)
        second_frame = surface.copy()

        self.assertNotEqual(
            pygame.image.tobytes(first_frame, "RGBA"),
            pygame.image.tobytes(second_frame, "RGBA"),
        )

        scene.player.x = scene._portal_rect().centerx
        scene.update(0)
        self.assertIsInstance(g.scenes.current, type(scene))
        self.assertEqual(g.scenes.current.state, "won")
        self.assertEqual(g.save.data["unlocked_level"], 2)
        g.running = False

    def test_all_scenes_draw_and_buttons_work(self):
        g = make_game()
        for name in ("main_menu", "level_select", "inventory", "shop", "settings", "tutorial"):
            g.scenes.change(name)
            for _ in range(3):
                g.scenes.current.update(0.016)
                g.scenes.current.draw(g.screen)
            for b in list(g.scenes.current.buttons):
                g.scenes.change(name)
                b.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=b.rect.center, button=1))
                if g.scenes.current is not None:
                    g.scenes.current.draw(g.screen)
        g.running = False

    def test_hand_pointer_navigates_and_requires_release(self):
        g = make_game()
        g.scenes.change("main_menu")
        pointer = g.hand_pointer
        now = 10.0

        def aim(button, gap):
            nonlocal now
            now += 0.03
            x, y = button.rect.center
            sample = (0.12 + 0.76 * x / config.WIDTH, 0.12 + 0.76 * y / config.HEIGHT, gap, now)
            with patch("ui.hand_pointer.time.monotonic", return_value=now):
                pointer.update(g.scenes.current, sample)
                pointer.update(g.scenes.current, sample)

        settings = g.scenes.current.buttons[3]
        aim(settings, 0.9)
        pointer.draw(g.screen, g.scenes.current)
        aim(settings, 0.15)
        self.assertEqual(g.scenes.current.__class__.__name__, "MainMenuScene")
        aim(settings, 0.15)
        scene = g.scenes.current
        self.assertEqual(scene.__class__.__name__, "SettingsScene")
        plus = scene.buttons[3]
        for _ in range(10):
            aim(plus, 1.0)
        for _ in range(6):
            aim(plus, 0.2)
        self.assertEqual(scene.s["music"], 0.8)
        pointer.update(scene, None)
        self.assertIsNone(pointer.pos)
        for _ in range(3):
            aim(plus, 0.1)
        self.assertEqual(scene.s["music"], 0.8)
        g.scenes.change("gameplay")
        battle = g.scenes.current
        battle._set_paused(True)
        resume = battle.buttons[0]
        for gap in (1.0, 0.2, 0.2):
            aim(resume, gap)
        self.assertEqual(battle.state, "playing")
        aim(resume, 1.0)
        self.assertIsNone(pointer.pos)

    def test_camera_panel_draws(self):
        from ui.hud import draw_pose_panel

        class FakePose:
            status = "Đang theo dõi"
            def get_preview(self): return (bytes(320 * 240 * 3), (320, 240))
            def get_state(self): return {"move_x": 0.5, "jump": True, "attack": False, "skill1": False, "skill2": True}

        g = make_game()
        class ErrPose(FakePose):
            status = "Lỗi: Không mở được camera nào. Hãy đóng các app đang dùng camera"
            def get_preview(self): return None
            def get_state(self): return None
        for pose in (FakePose(), ErrPose()):
            for width in (None, 256, 384):
                draw_pose_panel(g.screen, pose, width)
        g.running = False

    def test_shop_buy_and_equip(self):
        g = make_game()
        g.scenes.change("shop")
        shop = g.scenes.current
        shop.set_tab("weapons")
        coins = g.save.data["coins"]
        next(row for row in shop.rows if row["title"] == "Kiếm Plasma")["on_click"]()
        self.assertIn("sword_plasma", g.save.data["owned_weapons"])
        self.assertEqual(g.save.data["coins"], coins - 600)
        shop.set_tab("characters")
        shop.rows[2]["on_click"]()          # volt 2000 xu, không đủ
        self.assertNotIn("volt", g.save.data["owned_characters"])

    def test_shop_preview_checkout_and_inventory(self):
        from ui.shop import ACTION, TAB_RECTS

        g = make_game()
        g.scenes.change("shop")
        scene = g.scenes.current

        def click(rect):
            event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=rect.center, button=1)
            self.assertTrue(scene.handle_event(event))
            g.scenes.current.draw(g.screen)

        for tab in TAB_RECTS:
            click(tab)
            for card in scene.cards:
                self.assertTrue(g.screen.get_rect().contains(card))
                self.assertFalse(card.colliderect(ACTION))
                click(card)
        self.assertEqual(g.save.data["coins"], 1000)
        self.assertEqual(g.save.data["gems"], 20)

        # Shade costs 60 gems. A failed purchase must leave the wallet unchanged.
        self.assertEqual(scene.rows[scene.selected]["id"], "shade")
        click(ACTION)
        self.assertNotIn("shade", g.save.data["owned_characters"])
        self.assertEqual(g.save.data["gems"], 20)
        self.assertIn("40 kim cương", scene.message)
        g.save.add(40, "gem")
        click(ACTION)
        self.assertEqual(g.save.data["gems"], 0)
        self.assertTrue(scene.rows[scene.selected]["owned"])
        click(ACTION)
        self.assertEqual(g.scenes.current.tab, "characters")
        self.assertIn("Shade", g.scenes.current.rows[-1]["title"])

    def test_shop_repeated_consumables_and_back(self):
        from core.save_manager import SaveManager
        from ui.shop import ACTION, BACK

        g = make_game()
        g.scenes.change("shop")
        scene = g.scenes.current
        scene.set_tab("items")
        for rect in (scene.cards[1], ACTION, ACTION):
            scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=rect.center, button=1))
        self.assertEqual(scene.rows[scene.selected]["count"], 2)
        saved = SaveManager().data
        self.assertEqual(saved["coins"], 500)
        self.assertEqual(saved["consumables"]["heal_large"], 2)
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=BACK.center, button=1))
        self.assertEqual(g.scenes.current.__class__.__name__, "MainMenuScene")

    def test_play_every_level_to_the_end(self):
        random.seed(1)
        g = make_game()
        g.save.data["owned_characters"] = ["ax07", "titan"]
        g.save.data["selected_character"] = "titan"
        g.save.data["consumables"]["heal_large"] = 50
        for lid in range(1, g.db.level_count + 1):
            g.scenes.change("gameplay", level_id=lid)
            sc = g.scenes.current
            frame = {"n": 0}

            def controls(sc=sc, frame=frame):
                frame["n"] += 1
                target = min(sc.enemies, key=lambda e: abs(e.x - sc.player.x)) if sc.enemies else None
                mv = 0.0
                if target is not None:
                    direction = 1.0 if target.x > sc.player.x else -1.0
                    # Turn to hit nearby enemies even when they cross behind Titan.
                    if abs(target.x - sc.player.x) > 90 or sc.player.facing != direction:
                        mv = direction
                if frame["n"] % 90 == 0:
                    sc.use_item("heal")
                return ControlState(move_x=mv, attack=True, skill1=frame["n"] % 40 == 0, skill2=frame["n"] % 55 == 0, jump=frame["n"] % 200 == 0)

            sc._controls = controls
            for i in range(60 * 240):
                sc.update(1 / 60)
                if i % 30 == 0:
                    sc.draw(g.screen)
                if sc.state in ("won", "lost"):
                    break
                if sc.portal_active:
                    sc.player.x = sc._portal_rect().centerx
                    sc.update(0)
                    break
            if sc.portal_active:
                self.assertEqual(sc.state, "won")
                expected_unlocked = min(lid + 1, g.db.level_count)
                self.assertEqual(g.save.data["unlocked_level"], expected_unlocked)
            else:
                self.assertIn(sc.state, ("won", "lost"), f"màn {lid} không kết thúc")
            sc.draw(g.screen)
            if sc.state == "lost":
                g.save.data["unlocked_level"] = lid + 1  # vẫn thử tiếp màn sau
        g.running = False


if __name__ == "__main__":
    unittest.main()
