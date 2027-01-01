from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

from tubeforge.models import (
    PIPELINE_STAGES,
    PublishConfig,
    VideoJob,
    job_dir_for,
    list_jobs,
    load_job,
    make_job_id,
    save_job,
)
from tubeforge.orchestrator import execute_stage, run_job_by_id
from tubeforge.rules import audit_job, init_production_logs


def cmd_doctor(_args: argparse.Namespace) -> int:
    checks = {
        "python": sys.version.split()[0],
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "macos_say": bool(shutil.which("say")),
        "gemini_api_key": bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")),
        "pexels_api_key": bool(os.environ.get("PEXELS_API_KEY")),
        "youtube_oauth": bool(
            os.environ.get("YOUTUBE_CLIENT_ID")
            and os.environ.get("YOUTUBE_CLIENT_SECRET")
            and os.environ.get("YOUTUBE_REFRESH_TOKEN")
        ),
    }
    print(json.dumps({"tubeforge_doctor": checks}, indent=2))
    return 0


def cmd_create(args: argparse.Namespace) -> int:
    job = VideoJob(
        id=make_job_id(args.topic),
        topic=args.topic,
        niche=args.niche,
        format=args.format,
        tone=args.tone,
        voice_name=args.voice,
        publish=PublishConfig(
            privacy=args.privacy,
            publish_at=args.publish_at,
            dry_run=not args.live,
        ),
    )
    save_job(job, args.jobs_dir)
    if args.run_all:
        execute_stage(job, stage="all", jobs_dir=args.jobs_dir, live_upload=args.live)
    else:
        execute_stage(job, stage="script", jobs_dir=args.jobs_dir)

    print(
        json.dumps(
            {
                "id": job.id,
                "status": job.status,
                "title": job.seo.title,
                "beats": len(job.beats),
                "outputs": job.outputs.to_dict(),
            },
            indent=2,
        )
    )
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    job = run_job_by_id(
        args.job_id,
        stage=args.stage,
        jobs_dir=args.jobs_dir,
        live_upload=args.live,
    )
    print(
        json.dumps(
            {
                "id": job.id,
                "status": job.status,
                "stages": job.stages,
                "outputs": job.outputs.to_dict(),
            },
            indent=2,
        )
    )
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    jobs = list_jobs(args.jobs_dir)
    summary = [
        {
            "id": j.id,
            "format": j.format,
            "status": j.status,
            "title": j.seo.title or j.topic,
            "createdAt": j.created_at,
        }
        for j in jobs
    ]
    print(json.dumps({"jobs": summary}, indent=2))
    return 0


def cmd_upload(args: argparse.Namespace) -> int:
    job = load_job(args.job_id, args.jobs_dir)
    if args.privacy:
        job.publish.privacy = args.privacy
    if args.publish_at:
        job.publish.publish_at = args.publish_at
    save_job(job, args.jobs_dir)
    execute_stage(job, stage="upload", jobs_dir=args.jobs_dir, live_upload=args.live)
    print(
        json.dumps(
            {
                "id": job.id,
                "status": job.status,
                "publish": job.publish.to_dict(),
                "receipt": job.outputs.upload_receipt_path,
            },
            indent=2,
        )
    )
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    job = load_job(args.job_id, args.jobs_dir)
    report = audit_job(job)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


def cmd_init_logs(args: argparse.Namespace) -> int:
    jdir = job_dir_for(args.job_id, args.jobs_dir)
    created = init_production_logs(jdir / "logs")
    print(
        json.dumps(
            {
                "jobId": args.job_id,
                "logsDir": str(jdir / "logs"),
                "created": [p.name for p in created],
            },
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tubeforge",
        description="TubeForge — End-to-End YouTube Automation CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check toolchain & API credentials readiness")
    p_doc.set_defaults(func=cmd_doctor)

    p_create = sub.add_parser("create", help="Create a new YouTube video job")
    p_create.add_argument("topic", help="Video topic or prompt")
    p_create.add_argument("--niche", default="AI & Tech")
    p_create.add_argument("--format", choices=["long", "shorts"], default="long")
    p_create.add_argument("--tone", default="engaging documentary")
    p_create.add_argument("--voice", default="Kore")
    p_create.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    p_create.add_argument("--publish-at", default=None, help="ISO 8601 UTC publish timestamp")
    p_create.add_argument("--run-all", action="store_true", help="Run all pipeline stages immediately")
    p_create.add_argument("--live", action="store_true", help="Perform live YouTube upload")
    p_create.add_argument("--jobs-dir", default=None)
    p_create.set_defaults(func=cmd_create)

    p_run = sub.add_parser("run", help="Run one or all pipeline stages for a job")
    p_run.add_argument("job_id")
    p_run.add_argument("--stage", choices=["all", *PIPELINE_STAGES], default="all")
    p_run.add_argument("--live", action="store_true")
    p_run.add_argument("--jobs-dir", default=None)
    p_run.set_defaults(func=cmd_run)

    p_list = sub.add_parser("list", help="List all jobs")
    p_list.add_argument("--jobs-dir", default=None)
    p_list.set_defaults(func=cmd_list)

    p_up = sub.add_parser("upload", help="Upload or dry-run upload a job to YouTube")
    p_up.add_argument("job_id")
    p_up.add_argument("--privacy", choices=["private", "unlisted", "public"], default=None)
    p_up.add_argument("--publish-at", default=None)
    p_up.add_argument("--live", action="store_true")
    p_up.add_argument("--jobs-dir", default=None)
    p_up.set_defaults(func=cmd_upload)

    p_audit = sub.add_parser("audit", help="Run IP originality, privacy leak, and pacing rules audit")
    p_audit.add_argument("job_id")
    p_audit.add_argument("--jobs-dir", default=None)
    p_audit.set_defaults(func=cmd_audit)

    p_logs = sub.add_parser("init-logs", help="Initialize standard production/continuity/sound/credits/rights CSV logs")
    p_logs.add_argument("job_id")
    p_logs.add_argument("--jobs-dir", default=None)
    p_logs.set_defaults(func=cmd_init_logs)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
