from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from tubeforge.models import VideoJob, utc_now_iso
from tubeforge.rules import audit_job

ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")


def build_youtube_metadata(job: VideoJob) -> dict[str, Any]:
    """Construct a valid YouTube Data API v3 videos.insert payload."""
    description = job.seo.description.strip()
    if job.seo.chapters and "00:00" not in description:
        description = f"{description}\n\nChapters:\n" + "\n".join(job.seo.chapters)

    status: dict[str, Any] = {
        "privacyStatus": job.publish.privacy or "private",
        "selfDeclaredMadeForKids": bool(job.publish.made_for_kids),
    }
    if job.publish.publish_at:
        if not ISO_UTC_RE.fullmatch(job.publish.publish_at.strip()):
            raise ValueError(
                "publishAt must be a valid ISO-8601 timestamp (e.g. 2027-02-01T15:00:00Z)."
            )
        # YouTube requires privacyStatus="private" when scheduling publishAt
        status["privacyStatus"] = "private"
        status["publishAt"] = job.publish.publish_at.strip()

    return {
        "snippet": {
            "title": (job.seo.title or job.topic)[:100],
            "description": description[:5000],
            "tags": job.seo.tags[:30],
            "categoryId": str(job.publish.category_id or "28"),
        },
        "status": status,
    }


def upload_to_youtube(job: VideoJob, job_dir: Path, live: bool = False) -> Path:
    """Upload rendered MP4 + thumbnail via YouTube Data API v3, or write a validated dry-run receipt."""
    out_dir = job_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    receipt_path = out_dir / "youtube_upload_receipt.json"
    audit_report = audit_job(job)
    body = build_youtube_metadata(job)

    client_id = os.environ.get("YOUTUBE_CLIENT_ID")
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET")
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN")
    video_path = Path(job.outputs.video_path or "")

    if live and not audit_report["passed"]:
        raise RuntimeError(
            "Live YouTube upload blocked by TubeForge compliance audit "
            f"(IP Gate: {audit_report['ipGate']}, Privacy Gate: {audit_report['privacyGate']}). "
            "Run `tubeforge audit <job_id>` and resolve all violations first."
        )

    if not live or not (client_id and client_secret and refresh_token):
        reason = (
            "dry-run mode"
            if not live
            else "missing YOUTUBE_CLIENT_ID/SECRET/REFRESH_TOKEN"
        )
        receipt = {
            "mode": "dry_run",
            "reason": reason,
            "timestamp": utc_now_iso(),
            "complianceAudit": audit_report,
            "videoFile": video_path.name if video_path.name else None,
            "thumbnailFile": Path(job.outputs.thumbnail_path).name if job.outputs.thumbnail_path else None,
            "requestBody": body,
        }
        receipt_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        job.publish.dry_run = True
        job.outputs.upload_receipt_path = str(receipt_path)
        job.log(f"Validated YouTube upload payload ({reason}) -> {receipt_path.name}.")
        return receipt_path

    if not video_path.exists() or video_path.suffix.lower() != ".mp4":
        raise RuntimeError(
            f"Live YouTube upload requires a rendered .mp4 file; got {video_path}"
        )

    from google.oauth2.credentials import Credentials  # type: ignore
    from googleapiclient.discovery import build  # type: ignore
    from googleapiclient.http import MediaFileUpload  # type: ignore

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=[
            "https://www.googleapis.com/auth/youtube.upload",
            "https://www.googleapis.com/auth/youtube",
        ],
    )
    youtube = build("youtube", "v3", credentials=creds)

    media = MediaFileUpload(str(video_path), chunksize=8 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = request.next_chunk()

    video_id = str(response["id"])
    yt_url = f"https://www.youtube.com/watch?v={video_id}"

    thumb = Path(job.outputs.thumbnail_path or "")
    if thumb.exists() and thumb.suffix.lower() in {".png", ".jpg", ".jpeg"}:
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(str(thumb)),
        ).execute()

    receipt = {
        "mode": "live",
        "timestamp": utc_now_iso(),
        "videoId": video_id,
        "url": yt_url,
        "requestBody": body,
    }
    receipt_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    job.publish.dry_run = False
    job.publish.youtube_video_id = video_id
    job.publish.youtube_url = yt_url
    job.outputs.upload_receipt_path = str(receipt_path)
    job.log(f"Published video to YouTube: {yt_url}")
    return receipt_path
