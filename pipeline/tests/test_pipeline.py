from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from tubeforge.cli import main as cli_main
from tubeforge.models import SceneBeat, VideoJob, job_dir_for, list_jobs, load_job, make_job_id, save_job
from tubeforge.orchestrator import execute_stage
from tubeforge.rules import CSV_SCHEMAS, ShotFSM, audit_job, init_production_logs
from tubeforge.thumbnail import generate_thumbnail
from tubeforge.youtube import build_youtube_metadata, upload_to_youtube


class TestTubeForgePipeline(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_env = {
            k: os.environ.pop(k, None)
            for k in (
                "GEMINI_API_KEY",
                "GOOGLE_API_KEY",
                "PEXELS_API_KEY",
                "YOUTUBE_CLIENT_ID",
                "YOUTUBE_CLIENT_SECRET",
                "YOUTUBE_REFRESH_TOKEN",
            )
        }

    def tearDown(self) -> None:
        for k, v in self._orig_env.items():
            if v is not None:
                os.environ[k] = v

    def test_end_to_end_long_form_pipeline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jobs_dir = Path(tmp)
            job = VideoJob(
                id=make_job_id("5 AI Automation Workflows"),
                topic="5 AI Automation Workflows",
                niche="AI Productivity",
                format="long",
            )
            save_job(job, jobs_dir)

            done_job = execute_stage(job, stage="all", jobs_dir=jobs_dir, live_upload=False)

            self.assertEqual(done_job.status, "ready")
            self.assertEqual(len(done_job.beats), 6)
            for st in ("script", "voice", "captions", "media", "video", "thumbnail", "upload"):
                self.assertEqual(done_job.stages[st], "done")

            self.assertTrue(Path(str(done_job.outputs.voiceover_path)).exists())
            self.assertTrue(Path(str(done_job.outputs.srt_path)).exists())
            self.assertTrue(Path(str(done_job.outputs.ass_path)).exists())
            self.assertTrue(Path(str(done_job.outputs.thumbnail_path)).exists())
            self.assertTrue(Path(str(done_job.outputs.upload_receipt_path)).exists())

            srt_text = Path(str(done_job.outputs.srt_path)).read_text(encoding="utf-8")
            self.assertIn("00:00:00,000 -->", srt_text)

            receipt = json.loads(
                Path(str(done_job.outputs.upload_receipt_path)).read_text(encoding="utf-8")
            )
            self.assertEqual(receipt["mode"], "dry_run")
            self.assertTrue(receipt["complianceAudit"]["passed"])
            self.assertIn("snippet", receipt["requestBody"])

    def test_shorts_cli_and_scheduled_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rc = cli_main(
                [
                    "create",
                    "Hidden YouTube Retention Trick",
                    "--format",
                    "shorts",
                    "--publish-at",
                    "2027-06-01T14:00:00Z",
                    "--privacy",
                    "public",
                    "--run-all",
                    "--jobs-dir",
                    tmp,
                ]
            )
            self.assertEqual(rc, 0)
            jobs = list_jobs(tmp)
            self.assertEqual(len(jobs), 1)
            reloaded = load_job(jobs[0].id, tmp)
            self.assertEqual(reloaded.format, "shorts")
            self.assertEqual(len(reloaded.beats), 4)

            meta = build_youtube_metadata(reloaded)
            # Scheduling publishAt must enforce privacyStatus='private' per YouTube API spec
            self.assertEqual(meta["status"]["privacyStatus"], "private")
            self.assertEqual(meta["status"]["publishAt"], "2027-06-01T14:00:00Z")

            # CLI audit and CSV log initialization must pass
            self.assertEqual(cli_main(["audit", reloaded.id, "--jobs-dir", tmp]), 0)
            self.assertEqual(cli_main(["init-logs", reloaded.id, "--jobs-dir", tmp]), 0)
            logs_dir = Path(tmp) / reloaded.id / "logs"
            for name, header in CSV_SCHEMAS.items():
                self.assertEqual((logs_dir / name).read_text(encoding="utf-8"), header)

    def test_ip_gate_privacy_guard_and_live_upload_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jobs_dir = Path(tmp)
            job = VideoJob(
                id="audit-test-01",
                topic="How Pixar builds animated worlds",
                niche="Animation",
                beats=[
                    SceneBeat(
                        index=1,
                        heading="Intro",
                        narration="Contact creator@example.com or open /Users/private/secret.txt",
                        visual_query="studio desk",
                    )
                ],
            )
            save_job(job, jobs_dir)
            report = audit_job(job)
            self.assertFalse(report["passed"])
            self.assertEqual(report["ipGate"], "FAIL")
            self.assertEqual(report["privacyGate"], "FAIL")

            with self.assertRaises(RuntimeError):
                upload_to_youtube(job, Path(tmp) / job.id, live=True)

    def test_shot_fsm_tier0_and_two_strike_cap(self) -> None:
        tier0 = ShotFSM("S01", tier=0)
        tier0.transition("Still Drafted")
        tier0.transition("Still Approved")
        with self.assertRaises(ValueError):
            tier0.transition("Motion Generated (S1)")
        self.assertEqual(tier0.transition("Static Locked"), "Static Locked")

        hero = ShotFSM("S02", tier=2)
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

    def test_security_path_traversal_and_svg_escaping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for bad_id in ("../escape", "a/b", ".hidden", "bad id", "x" * 100):
                with self.assertRaises(ValueError):
                    job_dir_for(bad_id, tmp)

            job = VideoJob(
                id="xss-check-01",
                topic='Top <script>alert("x")</script> & Hooks',
                niche='Tech & "AI"',
            )
            job.seo.thumbnail_headline = '<script>bad</script> & "quote"'
            generate_thumbnail(job, Path(tmp) / job.id)
            svg = (Path(tmp) / job.id / "thumbnail" / "thumbnail.svg").read_text(encoding="utf-8")
            self.assertNotIn("<script>", svg)
            self.assertIn("&lt;SCRIPT&gt;", svg)

            init_production_logs(Path(tmp) / job.id / "logs")
            self.assertTrue((Path(tmp) / job.id / "logs" / "rights.csv").exists())


if __name__ == "__main__":
    unittest.main()
