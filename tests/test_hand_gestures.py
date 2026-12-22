"""Kiểm tra nhận diện cử chỉ tay (dùng toạ độ bàn tay thật đo từ 7 ảnh mẫu, không cần camera)."""
import json
import math
import os
import sys
import time
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("DCR_NO_CAMERA", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tracking.hand_controller import gesture_to_state  # noqa: E402
from tracking.hand_gestures import GestureFilter, classify, classify_controls, classify_hand  # noqa: E402
from tracking.input_sources import PoseInput  # noqa: E402

FIX = json.loads((Path(__file__).parent / "fixtures" / "hand_gestures.json").read_text())


def hands(name):
    return [[tuple(p) for p in h] for h in FIX[name]]


def place_hand(hand, angle, center, mirror=False):
    palm_center = tuple(
        sum(hand[index][axis] for index in (0, 5, 9, 13, 17)) / 5
        for axis in (0, 1)
    )
    cosine, sine = math.cos(angle), math.sin(angle)
    placed = []
    for x, y in hand:
        x -= palm_center[0]
        y -= palm_center[1]
        if mirror:
            x = -x
        placed.append((
            center[0] + x * cosine - y * sine,
            center[1] + x * sine + y * cosine,
        ))
    return placed


class GestureTest(unittest.TestCase):
    def test_each_sample_photo(self):
        for name in ("attack", "right", "left", "transform"):
            self.assertEqual(classify(hands(name)), name, name)
        for name in ("heal", "jump"):
            self.assertEqual(classify_hand(hands(name)[0]), name)
            self.assertIsNone(classify(hands(name)))

    def test_shield_requires_closed_hand(self):
        palm = hands("shield")[0]
        self.assertIsNone(classify([palm]))
        self.assertIsNone(classify([palm, palm]))
        fingers_together = [(x * 0.48, y) for x, y in palm]
        self.assertEqual(classify([fingers_together]), "shield")
        fist = hands("attack")[0]
        fist[4] = fist[9]
        self.assertEqual(classify([fist]), "shield")
        for action in ("attack", "right", "left"):
            other = hands(action)[0]
            for pair in ([fist, other], [other, fist]):
                self.assertEqual(classify_controls(pair), (action, True))
        other = hands("right")[0]
        other[4] = other[9]
        self.assertEqual(classify_controls([other, fist]), ("move_right", True))

    def test_no_hand(self):
        self.assertIsNone(classify([]))

    def test_filter_needs_stable_frames(self):
        f = GestureFilter(confirm=3, release=5)
        self.assertIsNone(f.update("attack"))
        self.assertIsNone(f.update("attack"))
        self.assertEqual(f.update("attack"), "attack")
        self.assertEqual(f.update(None), "attack")          # mất tay 1 khung -> vẫn giữ
        self.assertEqual(f.update("attack"), "attack")
        for _ in range(4):
            self.assertEqual(f.update(None), "attack")
        self.assertIsNone(f.update(None))                     # mất 5 khung liên tiếp -> thả

    def test_gesture_to_state(self):
        self.assertEqual(gesture_to_state("right")["move_x"], 1.0)
        self.assertEqual(gesture_to_state("left")["move_x"], -1.0)
        self.assertTrue(gesture_to_state("left")["attack"])
        self.assertFalse(gesture_to_state("shield")["attack"])

    def test_one_and_two_finger_gestures_control_camera_movement(self):
        hand = hands("right")[0]
        hand[4] = hand[9]  # Fold thumb against the palm.
        for direction, move in (("move_right", 1.0), ("move_left", -1.0)):
            if direction == "move_left":
                hand[12] = tuple(a + 1.4 * (b - a) for a, b in zip(hand[0], hand[10]))
            for mirror in (False, True):
                gesture = classify([place_hand(hand, 0.3, (150, 150), mirror)])
                self.assertEqual(gesture, direction)
                state = gesture_to_state(gesture)
                self.assertEqual((state["move_x"], state["attack"]), (move, False))
        self.assertTrue(gesture_to_state(classify(hands("attack")))["attack"])

    def test_thumb_out_still_allows_moving_attacks(self):
        self.assertEqual(classify(hands("right")), "right")
        self.assertEqual(classify(hands("left")), "left")
        self.assertEqual(gesture_to_state("right")["move_x"], 1.0)
        self.assertEqual(gesture_to_state("left")["move_x"], -1.0)

    def test_two_hand_form_skill_gestures_map_to_skill_slots(self):
        # Mirror the pointing sample and vary the middle finger and arch.
        point = hands("right")[0]
        point[8] = (1200, 1070)
        vee = point.copy()
        vee[12] = (1210, 1590)
        arch = hands("transform")
        for hand in arch:
            hand[6] = (hand[6][0], hand[8][1] + 35)
        pairs = [
            [p, [(2640 - x, y) for x, y in p]] for p in (point, vee)
        ] + [arch]
        for slot, pair in enumerate(pairs, start=1):
            for sample in (pair, pair[::-1], [[(x / 4, y / 4) for x, y in h] for h in pair]):
                gesture = classify(sample)
                self.assertEqual(gesture, f"form_skill{slot}")
                state = gesture_to_state(gesture, 2)
                self.assertEqual((state["attack"], state["move_x"]), (False, 0))
                self.assertEqual([state[f"form_skill{i}"] for i in (1, 2, 3)],
                                 [i == slot for i in (1, 2, 3)])
        self.assertIsNone(classify([pairs[0][0], pairs[1][1]]))
        self.assertEqual(classify(hands("transform")), "transform")

    def test_two_hand_support_and_jump_attack(self):
        for name, expected in (("attack", "jump"), ("heal", "heal")):
            hand = hands(name)[0]
            pair = [hand, [(3500 - x, y) for x, y in hand]]
            gesture = classify(pair)
            self.assertEqual(gesture, expected)
            controller = FakeController()
            controller.gesture = gesture
            pose = PoseInput(controller)
            state = pose.get_state()
            self.assertTrue(getattr(state, expected))
            self.assertEqual(state.attack, expected == "jump")
            self.assertEqual(state.move_x, 0)
            if expected != "jump":
                self.assertFalse(getattr(pose.get_state(), expected))
        self.assertIsNone(classify([hands("attack")[0], hands("shield")[0]]))


class FakeController:
    status = "Đang theo dõi"

    def __init__(self):
        self.gesture = None

    def get_state(self):
        return gesture_to_state(self.gesture)


class PoseInputTest(unittest.TestCase):
    def test_shield_press_is_independent_of_attack_and_direction(self):
        from unittest.mock import Mock, patch
        camera = Mock()
        pose = PoseInput(camera)
        for t, direction, closed, expected in (
            (0, "right", False, False), (1, "right", True, True),
            (3, "left", True, False), (4, "left", False, False), (5, "left", True, True),
        ):
            camera.get_state.return_value = gesture_to_state(direction, 2, closed)
            with patch("tracking.input_sources.time.monotonic", return_value=t):
                state = pose.get_state()
            self.assertEqual(state.shield, expected)
            self.assertTrue(state.attack)
            self.assertEqual(state.move_x, 1 if direction == "right" else -1)

    def test_pulses_fire_once_per_gesture(self):
        c = FakeController()
        pi = PoseInput(c)
        for name, flag in (("heal", "heal"), ("shield", "shield"), ("transform", "transform")):
            c.gesture = None
            pi.get_state()
            c.gesture = name
            self.assertTrue(getattr(pi.get_state(), flag), name)
            self.assertFalse(getattr(pi.get_state(), flag), name + " giữ tay không được lặp lại")

    def test_form_skill_gestures_reach_the_matching_control_slots(self):
        c = FakeController()
        pi = PoseInput(c)
        for slot in range(1, 4):
            c.gesture = None
            pi.get_state()
            c.gesture = f"form_skill{slot}"
            state = pi.get_state()
            self.assertTrue(getattr(state, f"form_skill{slot}"))

    def test_move_and_attack_are_continuous(self):
        c = FakeController()
        pi = PoseInput(c)
        c.gesture = "right"
        for _ in range(3):
            s = pi.get_state()
            self.assertEqual((s.move_x, s.attack), (1.0, True))

    def test_jump_has_short_buffer(self):
        c = FakeController()
        pi = PoseInput(c)
        c.gesture = "jump"
        self.assertTrue(pi.get_state().jump)
        time.sleep(PoseInput.JUMP_BUFFER + 0.05)
        self.assertFalse(pi.get_state().jump)


class GameplayActionsTest(unittest.TestCase):
    def _scene(self):
        import tempfile

        import config
        config.SAVE_PATH = Path(tempfile.mkdtemp()) / "save.json"
        from core.game import Game
        g = Game()
        g.scenes.change("gameplay", level_id=1)
        return g, g.scenes.current

    def test_camera_controls_reach_sword_skills_and_jump_attack(self):
        g, scene = self._scene()
        camera = FakeController()
        scene.pose_input = PoseInput(camera)
        player = scene.player
        for slot, animation in enumerate(("bao_kiem", "loi_kiem", "rong_uon_luon"), 1):
            while player.special_attack_animation:
                player.update(0.05, scene)
            camera.gesture = f"form_skill{slot}"
            scene.update(0.016)
            self.assertEqual(player.special_attack_animation, animation)
            self.assertEqual(player.vx, 0)
            self.assertFalse(player.attack_held)
        scene.switch_weapon()
        camera.gesture = "jump"
        scene.update(0.016)
        self.assertLess(player.vy, 0)
        self.assertGreater(player.swing_t, 0)
        g.running = False

    def test_transform_cycles_weapons(self):
        g, s = self._scene()
        before = s.weapon_id
        forms = set()
        for _ in range(len(s.FORM_TYPES)):
            s.switch_weapon()
            self.assertIs(s.player.weapon, s.weapon)
            forms.add(s.weapon["type"])
        self.assertEqual(s.weapon_id, before)
        self.assertEqual(forms, set(s.FORM_TYPES))
        g.running = False

    def test_camera_shield_during_moving_attack(self):
        from unittest.mock import Mock
        g, scene = self._scene()
        fist = hands("attack")[0]
        fist[4] = fist[9]
        primary, closed = classify_controls([fist, hands("right")[0]])
        camera = Mock()
        camera.get_state.return_value = gesture_to_state(primary, 2, closed)
        scene.pose_input = PoseInput(camera)
        scene.update(0.016)
        self.assertGreater(scene.player.shield_t, 0)
        self.assertGreater(scene.player.vx, 0)
        self.assertGreater(scene.player.swing_t, 0)
        g.running = False

    def test_shield_and_heal_actions(self):
        g, s = self._scene()
        s.use_shield()
        self.assertGreater(s.player.shield_t, 0)
        s.player.hp = 10
        s.use_item("heal")
        self.assertGreater(s.player.hp, 10)
        g.running = False


if __name__ == "__main__":
    unittest.main()
