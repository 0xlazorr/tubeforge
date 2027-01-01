from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from tubeforge.cli import main as cli_main
from tubeforge.models import VideoJob, list_jobs, load_job, make_job_id, save_job
from tubeforge.orchestrator import execute_stage
from tubeforge.youtube import build_youtube_metadata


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


if __name__ == "__main__":
    unittest.main()
