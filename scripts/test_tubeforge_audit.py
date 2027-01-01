from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import tubeforge_audit as tfa

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestTubeForgeSkillsAndSecurity(unittest.TestCase):
    def test_validate_repository_skills(self) -> None:
        report = tfa.validate_skills(REPO_ROOT / "skills")
        self.assertTrue(report["passed"], f"Skill validation failed: {report['errors']}")
        self.assertGreaterEqual(len(report["skillsChecked"]), 5)

    def test_ip_gate_and_privacy_leak_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.md"
            clean.write_text(
                "Original hand-drawn 2D Japanese-style anime character walking across a rainy harbor bridge.",
                encoding="utf-8",
            )
            clean_res = tfa.audit_path(clean)
            self.assertTrue(clean_res["passed"])
            self.assertEqual(clean_res["ipGate"], "PASS")
            self.assertEqual(clean_res["privacyGate"], "PASS")

            dirty = Path(tmp) / "dirty.md"
            dirty.write_text(
                "Style like Pixar. Email creator@example.com or open /Users/someone/secret.txt with AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz1234",
                encoding="utf-8",
            )
            dirty_res = tfa.audit_path(dirty)
            self.assertFalse(dirty_res["passed"])
            self.assertEqual(dirty_res["ipGate"], "FAIL")
            self.assertEqual(dirty_res["privacyGate"], "FAIL")

    def test_init_project_and_path_traversal_protection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            proj = tfa.init_project("demo-channel-ep01", out)
            self.assertTrue((proj / "README.md").exists())
            self.assertTrue((proj / "characters.md").exists())
            self.assertTrue((proj / "style-bible.md").exists())
            for csv_name, header in tfa.CSV_SCHEMAS.items():
                self.assertEqual((proj / "logs" / csv_name).read_text(encoding="utf-8"), header)

            for bad_slug in ("../escape", "a/b", ".hidden", "Upper_Case", "space slug"):
                with self.assertRaises(ValueError):
                    tfa.init_project(bad_slug, out)

    def test_shot_fsm_tier0_and_two_strike_cap(self) -> None:
        tier0 = tfa.ShotFSM("S01", tier=0)
        tier0.transition("Still Drafted")
        tier0.transition("Still Approved")
        with self.assertRaises(ValueError):
            tier0.transition("Motion Generated (S1)")
        self.assertEqual(tier0.transition("Static Locked"), "Static Locked")

        hero = tfa.ShotFSM("S02", tier=2)
        hero.transition("Still Drafted")
        hero.transition("Still Approved")
        hero.transition("Motion Generated (S1)")
        hero.transition("Inspected (S1)")
        hero.transition("Motion Rejected (S1)", "sliding feet")
        self.assertEqual(hero.strikes, 1)
        hero.transition("Motion Generated (S2)", "static side view")
        hero.transition("Inspected (S2)")
        hero.transition("Static Locked", "2-strike fallback")
        self.assertEqual(hero.strikes, 2)


if __name__ == "__main__":
    unittest.main()
