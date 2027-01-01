from __future__ import annotations

import json
import os
import re
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PIPELINE_STAGES = (
    "script",
    "voice",
    "captions",
    "media",
    "video",
    "thumbnail",
    "upload",
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_job_id(topic: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:28]
    return f"{slug or 'video'}-{secrets.token_hex(3)}"


def default_stages() -> dict[str, str]:
    return {stage: "pending" for stage in PIPELINE_STAGES}


@dataclass
class SceneBeat:
    index: int
    heading: str
    narration: str
    visual_query: str
    voice_style: str = "clear, engaging narration"
    target_seconds: int = 12
    audio_path: str | None = None
    media_path: str | None = None
    duration_sec: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "heading": self.heading,
            "narration": self.narration,
            "visualQuery": self.visual_query,
            "voiceStyle": self.voice_style,
            "targetSeconds": self.target_seconds,
            "audioPath": self.audio_path,
            "mediaPath": self.media_path,
            "durationSec": self.duration_sec,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SceneBeat:
        return cls(
            index=int(data.get("index", 1)),
            heading=str(data.get("heading", "Scene")),
            narration=str(data.get("narration", "")),
            visual_query=str(data.get("visualQuery", data.get("visual_query", ""))),
            voice_style=str(data.get("voiceStyle", data.get("voice_style", "clear narration"))),
            target_seconds=int(data.get("targetSeconds", data.get("target_seconds", 12))),
            audio_path=data.get("audioPath", data.get("audio_path")),
            media_path=data.get("mediaPath", data.get("media_path")),
            duration_sec=data.get("durationSec", data.get("duration_sec")),
        )


@dataclass
class SeoPackage:
    title: str = ""
    alt_titles: list[str] = field(default_factory=list)
    hook_text: str = ""
    description: str = ""
    tags: list[str] = field(default_factory=list)
    chapters: list[str] = field(default_factory=list)
    thumbnail_headline: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "altTitles": self.alt_titles,
            "hookText": self.hook_text,
            "description": self.description,
            "tags": self.tags,
            "chapters": self.chapters,
            "thumbnailHeadline": self.thumbnail_headline,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SeoPackage:
        return cls(
            title=str(data.get("title", "")),
            alt_titles=list(data.get("altTitles", data.get("alt_titles", []))),
            hook_text=str(data.get("hookText", data.get("hook_text", ""))),
            description=str(data.get("description", "")),
            tags=list(data.get("tags", [])),
            chapters=list(data.get("chapters", [])),
            thumbnail_headline=str(
                data.get("thumbnailHeadline", data.get("thumbnail_headline", ""))
            ),
        )


@dataclass
class PublishConfig:
    privacy: str = "private"
    category_id: str = "28"
    publish_at: str | None = None
    made_for_kids: bool = False
    dry_run: bool = True
    youtube_video_id: str | None = None
    youtube_url: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "privacy": self.privacy,
            "categoryId": self.category_id,
            "publishAt": self.publish_at,
            "madeForKids": self.made_for_kids,
            "dryRun": self.dry_run,
            "youtubeVideoId": self.youtube_video_id,
            "youtubeUrl": self.youtube_url,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PublishConfig:
        return cls(
            privacy=str(data.get("privacy", "private")),
            category_id=str(data.get("categoryId", data.get("category_id", "28"))),
            publish_at=data.get("publishAt", data.get("publish_at")),
            made_for_kids=bool(data.get("madeForKids", data.get("made_for_kids", False))),
            dry_run=bool(data.get("dryRun", data.get("dry_run", True))),
            youtube_video_id=data.get("youtubeVideoId", data.get("youtube_video_id")),
            youtube_url=data.get("youtubeUrl", data.get("youtube_url")),
        )


@dataclass
class JobOutputs:
    voiceover_path: str | None = None
    srt_path: str | None = None
    ass_path: str | None = None
    video_path: str | None = None
    thumbnail_path: str | None = None
    upload_receipt_path: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "voiceoverPath": self.voiceover_path,
            "srtPath": self.srt_path,
            "assPath": self.ass_path,
            "videoPath": self.video_path,
            "thumbnailPath": self.thumbnail_path,
            "uploadReceiptPath": self.upload_receipt_path,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> JobOutputs:
        return cls(
            voiceover_path=data.get("voiceoverPath", data.get("voiceover_path")),
            srt_path=data.get("srtPath", data.get("srt_path")),
            ass_path=data.get("assPath", data.get("ass_path")),
            video_path=data.get("videoPath", data.get("video_path")),
            thumbnail_path=data.get("thumbnailPath", data.get("thumbnail_path")),
            upload_receipt_path=data.get(
                "uploadReceiptPath", data.get("upload_receipt_path")
            ),
        )


@dataclass
class VideoJob:
    id: str
    topic: str
    niche: str = "AI & Tech"
    format: str = "long"
    tone: str = "engaging documentary"
    voice_name: str = "Kore"
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)
    status: str = "draft"
    stages: dict[str, str] = field(default_factory=default_stages)
    seo: SeoPackage = field(default_factory=SeoPackage)
    beats: list[SceneBeat] = field(default_factory=list)
    publish: PublishConfig = field(default_factory=PublishConfig)
    outputs: JobOutputs = field(default_factory=JobOutputs)
    logs: list[str] = field(default_factory=list)

    def log(self, message: str) -> None:
        self.logs.append(f"[{utc_now_iso()}] {message}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "topic": self.topic,
            "niche": self.niche,
            "format": self.format,
            "tone": self.tone,
            "voiceName": self.voice_name,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at,
            "status": self.status,
            "stages": {**default_stages(), **self.stages},
            "seo": self.seo.to_dict(),
            "beats": [b.to_dict() for b in self.beats],
            "publish": self.publish.to_dict(),
            "outputs": self.outputs.to_dict(),
            "logs": self.logs,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VideoJob:
        return cls(
            id=str(data["id"]),
            topic=str(data.get("topic", "")),
            niche=str(data.get("niche", "AI & Tech")),
            format=str(data.get("format", "long")),
            tone=str(data.get("tone", "engaging documentary")),
            voice_name=str(data.get("voiceName", data.get("voice_name", "Kore"))),
            created_at=str(data.get("createdAt", data.get("created_at", utc_now_iso()))),
            updated_at=str(data.get("updatedAt", data.get("updated_at", utc_now_iso()))),
            status=str(data.get("status", "draft")),
            stages={**default_stages(), **dict(data.get("stages", {}))},
            seo=SeoPackage.from_dict(data.get("seo", {})),
            beats=[SceneBeat.from_dict(b) for b in data.get("beats", [])],
            publish=PublishConfig.from_dict(data.get("publish", {})),
            outputs=JobOutputs.from_dict(data.get("outputs", {})),
            logs=list(data.get("logs", [])),
        )


def resolve_jobs_dir(jobs_dir: str | Path | None = None) -> Path:
    if jobs_dir is not None:
        return Path(jobs_dir).expanduser().resolve()
    env_dir = os.environ.get("TUBEFORGE_JOBS_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return (Path.cwd() / "jobs").resolve()


def job_dir_for(job_id: str, jobs_dir: str | Path | None = None) -> Path:
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", job_id):
        raise ValueError(f"Invalid job ID: {job_id!r}")
    root = resolve_jobs_dir(jobs_dir)
    target = (root / job_id).resolve()
    if target.parent != root:
        raise ValueError(f"Path containment violation for job ID: {job_id!r}")
    return target


def save_job(job: VideoJob, jobs_dir: str | Path | None = None) -> Path:
    jdir = job_dir_for(job.id, jobs_dir)
    jdir.mkdir(parents=True, exist_ok=True)
    job.updated_at = utc_now_iso()
    fp = jdir / "job.json"
    tmp = jdir / "job.json.tmp"
    tmp.write_text(json.dumps(job.to_dict(), indent=2), encoding="utf-8")
    tmp.replace(fp)
    return fp


def load_job(job_id: str, jobs_dir: str | Path | None = None) -> VideoJob:
    fp = job_dir_for(job_id, jobs_dir) / "job.json"
    if not fp.exists():
        raise FileNotFoundError(f"Job not found: {fp}")
    return VideoJob.from_dict(json.loads(fp.read_text(encoding="utf-8")))


def list_jobs(jobs_dir: str | Path | None = None) -> list[VideoJob]:
    root = resolve_jobs_dir(jobs_dir)
    if not root.exists():
        return []
    items: list[VideoJob] = []
    for child in root.iterdir():
        fp = child / "job.json"
        if child.is_dir() and fp.exists():
            try:
                items.append(VideoJob.from_dict(json.loads(fp.read_text(encoding="utf-8"))))
            except Exception:
                continue
    items.sort(key=lambda j: j.created_at, reverse=True)
    return items
