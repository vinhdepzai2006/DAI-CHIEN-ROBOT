"""Kiểm tra dữ liệu JSON hợp lệ và logic ánh xạ pose (không cần camera)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from characters.skills import SKILLS  # noqa: E402
from core.database import Database  # noqa: E402
from core.save_manager import SaveManager  # noqa: E402
from tracking.pose_smoother import PoseSmoother  # noqa: E402
from tracking.pose_to_robot import PoseToRobot  # noqa: E402


def fake_landmarks(hip_x=320, hip_y=300, wrists_up=False, arms_out=False):
    lm = {
        "nose": (hip_x, hip_y - 190, 1), "l_shoulder": (hip_x - 40, hip_y - 140, 1), "r_shoulder": (hip_x + 40, hip_y - 140, 1),
        "l_elbow": (hip_x - 50, hip_y - 90, 1), "r_elbow": (hip_x + 50, hip_y - 90, 1),
        "l_wrist": (hip_x - 55, hip_y - 40, 1), "r_wrist": (hip_x + 55, hip_y - 40, 1),
        "l_hip": (hip_x - 25, hip_y, 1), "r_hip": (hip_x + 25, hip_y, 1),
        "l_knee": (hip_x - 25, hip_y + 90, 1), "r_knee": (hip_x + 25, hip_y + 90, 1),
        "l_ankle": (hip_x - 25, hip_y + 180, 1), "r_ankle": (hip_x + 25, hip_y + 180, 1),
    }
    if wrists_up:
        lm["l_wrist"] = (hip_x - 30, hip_y - 260, 1)
        lm["r_wrist"] = (hip_x + 30, hip_y - 260, 1)
    if arms_out:
        lm["l_wrist"] = (hip_x - 240, hip_y - 140, 1)
        lm["r_wrist"] = (hip_x + 240, hip_y - 140, 1)
    return lm


class DataTest(unittest.TestCase):
    def test_data_is_consistent(self):
        db = Database()
        self.assertEqual(db.level_count, 5)
        self.assertGreaterEqual(len(db.characters), 4)
        for ch in db.characters.values():
            for s in ch["skills"]:
                self.assertIn(s, SKILLS)
        for lv in db.levels:
            for wave in lv["waves"]:
                for g in wave["enemies"]:
                    self.assertIn(g["type"], db.enemies)

    def test_existing_saves_migrate_to_three_forms(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            save_path = Path(temp_dir) / "save.json"
            save_path.write_text(
                json.dumps({
                    "owned_weapons": [
                        "sword_basic", "gun_basic", "ax07_bao_kiem",
                        "ax07_thien_quang",
                    ],
                    "equipped_weapon": "ax07_thien_quang",
                }),
                encoding="utf-8",
            )

            save = SaveManager(save_path)

            self.assertIn("fist_basic", save.data["owned_weapons"])
            self.assertNotIn("ax07_bao_kiem", save.data["owned_weapons"])
            self.assertNotIn("ax07_thien_quang", save.data["owned_weapons"])
            self.assertEqual(save.data["equipped_weapon"], "sword_basic")
            persisted = json.loads(save_path.read_text(encoding="utf-8"))
            self.assertIn("fist_basic", persisted["owned_weapons"])
            self.assertNotIn("ax07_bao_kiem", persisted["owned_weapons"])
            self.assertNotIn("ax07_thien_quang", persisted["owned_weapons"])


class PoseTest(unittest.TestCase):
    def setUp(self):
        self.m = PoseToRobot(config.IDLE_POSE, config.ROBOT_TORSO)

    def test_idle_pose(self):
        r = self.m.map(fake_landmarks(), 640, 480)
        self.assertAlmostEqual(r["move_x"], 0.0)
        self.assertFalse(any([r["jump"], r["attack"], r["skill1"]]))
        self.assertAlmostEqual(r["joints"]["neck"][1], -config.ROBOT_TORSO, delta=1)

    def test_move_jump_attack_skill(self):
        self.m.map(fake_landmarks(), 640, 480)       # căn vị trí gốc ở giữa
        self.assertGreater(self.m.map(fake_landmarks(hip_x=560), 640, 480)["move_x"], 0.5)
        self.assertLess(self.m.map(fake_landmarks(hip_x=80), 640, 480)["move_x"], -0.5)
        self.m.map(fake_landmarks(), 640, 480)
        self.assertTrue(self.m.map(fake_landmarks(hip_y=240), 640, 480)["jump"])
        self.assertTrue(PoseToRobot(config.IDLE_POSE).map(fake_landmarks(arms_out=True), 640, 480)["attack"])
        self.assertTrue(PoseToRobot(config.IDLE_POSE).map(fake_landmarks(wrists_up=True), 640, 480)["skill1"])

    def test_smoother(self):
        s = PoseSmoother(0.5)
        s.update({"a": (0, 0, 1)})
        self.assertEqual(s.update({"a": (10, 0, 1)})["a"][0], 5)


if __name__ == "__main__":
    unittest.main()
