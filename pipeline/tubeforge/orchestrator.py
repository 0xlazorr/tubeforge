from __future__ import annotations

from pathlib import Path

from tubeforge.captions import generate_captions
from tubeforge.media import fetch_scene_media
from tubeforge.models import PIPELINE_STAGES, VideoJob, job_dir_for, load_job, save_job
from tubeforge.script_gen import generate_script_and_seo
from tubeforge.thumbnail import generate_thumbnail
from tubeforge.tts import generate_voiceovers
from tubeforge.video import assemble_video
from tubeforge.youtube import upload_to_youtube


def execute_stage(
    job: VideoJob,
    stage: str,
    jobs_dir: str | Path | None = None,
    live_upload: bool = False,
) -> VideoJob:
    jdir = job_dir_for(job.id, jobs_dir)
    jdir.mkdir(parents=True, exist_ok=True)
    stages_to_run = list(PIPELINE_STAGES) if stage == "all" else [stage]

    job.status = "running"
    save_job(job, jobs_dir)

    for st in stages_to_run:
        if st not in PIPELINE_STAGES:
            raise ValueError(f"Unknown pipeline stage: {st}")

        # Skip regenerating script during "all" if beats already exist
        if stage == "all" and st == "script" and job.beats and job.stages.get("script") == "done":
            continue

        job.stages[st] = "running"
        save_job(job, jobs_dir)

        try:
            if st == "script":
                generate_script_and_seo(job)
            elif st == "voice":
                if not job.beats:
                    generate_script_and_seo(job)
                    job.stages["script"] = "done"
                generate_voiceovers(job, jdir)
            elif st == "captions":
                if not job.beats:
                    generate_script_and_seo(job)
                    job.stages["script"] = "done"
                generate_captions(job, jdir)
            elif st == "media":
                if not job.beats:
                    generate_script_and_seo(job)
                    job.stages["script"] = "done"
                fetch_scene_media(job, jdir)
            elif st == "video":
                assemble_video(job, jdir)
            elif st == "thumbnail":
                generate_thumbnail(job, jdir)
            elif st == "upload":
                upload_to_youtube(job, jdir, live=live_upload)

            job.stages[st] = "done"
            save_job(job, jobs_dir)
        except Exception as exc:
            job.stages[st] = "failed"
            job.status = "failed"
            job.log(f"Stage '{st}' failed: {exc}")
            save_job(job, jobs_dir)
            raise

    if job.publish.youtube_video_id:
        job.status = "published"
    elif all(job.stages.get(s) == "done" for s in ("script", "voice", "captions", "video", "thumbnail")):
        job.status = "ready"
    else:
        job.status = "draft"

    save_job(job, jobs_dir)
    return job


def run_job_by_id(
    job_id: str,
    stage: str = "all",
    jobs_dir: str | Path | None = None,
    live_upload: bool = False,
) -> VideoJob:
    job = load_job(job_id, jobs_dir)
    return execute_stage(job, stage=stage, jobs_dir=jobs_dir, live_upload=live_upload)
