from __future__ import annotations

import html
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

from tubeforge.models import VideoJob

ALLOWED_MEDIA_HOST_SUFFIXES = ("pexels.com", "vimeo.com", "vimeocdn.com")
MAX_MEDIA_DOWNLOAD_BYTES = 100 * 1024 * 1024  # 100 MB safety cap

PALETTES = [
    ("#0f172a", "#1e3a8a", "#38bdf8"),
    ("#18181b", "#7f1d1d", "#f97316"),
    ("#0b132b", "#1c2541", "#5bc0be"),
    ("#1a1025", "#4c1d95", "#c084fc"),
    ("#0d1f1d", "#134e4a", "#34d399"),
    ("#1f1610", "#7c2d12", "#fbbf24"),
]


def _write_procedural_card(beat_idx: int, heading: str, query: str, width: int, height: int, out_svg: Path) -> Path:
    bg1, bg2, accent = PALETTES[(beat_idx - 1) % len(PALETTES)]
    safe_head = html.escape(heading, quote=True)
    safe_query = html.escape(query, quote=True)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#g)"/>
  <circle cx="{int(width * 0.82)}" cy="{int(height * 0.24)}" r="{int(min(width, height) * 0.24)}" fill="{accent}" opacity="0.16"/>
  <rect x="{int(width * 0.08)}" y="{int(height * 0.38)}" width="120" height="8" rx="4" fill="{accent}"/>
  <text x="{int(width * 0.08)}" y="{int(height * 0.47)}" fill="#ffffff" font-family="Arial, Helvetica, sans-serif" font-size="{int(min(width, height) * 0.06)}" font-weight="bold">{safe_head}</text>
  <text x="{int(width * 0.08)}" y="{int(height * 0.54)}" fill="#cbd5e1" font-family="Arial, Helvetica, sans-serif" font-size="{int(min(width, height) * 0.028)}">B-Roll Cue: {safe_query}</text>
</svg>
"""
    out_svg.write_text(svg, encoding="utf-8")
    return out_svg


def _download_pexels_clip(query: str, orientation: str, out_mp4: Path, api_key: str) -> bool:
    try:
        url = (
            "https://api.pexels.com/videos/search?"
            + urllib.parse.urlencode({"query": query, "orientation": orientation, "per_page": 3})
        )
        req = urllib.request.Request(url, headers={"Authorization": api_key, "User-Agent": "TubeForge/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        videos = payload.get("videos", [])
        if not videos:
            return False
        files = videos[0].get("video_files", [])
        mp4_files = [f for f in files if f.get("file_type") == "video/mp4" and f.get("link")]
        if not mp4_files:
            return False
        # Pick HD clip closest to 1280-1920px wide and enforce HTTPS + trusted host (SSRF protection)
        mp4_files.sort(key=lambda f: abs(int(f.get("width") or 1280) - 1280))
        dl_url = str(mp4_files[0]["link"])
        parsed_url = urllib.parse.urlparse(dl_url)
        host = (parsed_url.hostname or "").lower()
        if parsed_url.scheme != "https" or not any(
            host == suffix or host.endswith(f".{suffix}") for suffix in ALLOWED_MEDIA_HOST_SUFFIXES
        ):
            return False
        dl_req = urllib.request.Request(dl_url, headers={"User-Agent": "TubeForge/1.0"})
        with urllib.request.urlopen(dl_req, timeout=30) as dl_resp:
            data = dl_resp.read(MAX_MEDIA_DOWNLOAD_BYTES + 1)
            if len(data) > MAX_MEDIA_DOWNLOAD_BYTES:
                return False
            out_mp4.write_bytes(data)
        return out_mp4.exists() and out_mp4.stat().st_size > 1024
    except Exception:
        return False


def fetch_scene_media(job: VideoJob, job_dir: Path) -> str:
    """Download Pexels HD B-roll clips per beat when PEXELS_API_KEY is set, else generate crisp SVG scene cards."""
    media_dir = job_dir / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    api_key = os.environ.get("PEXELS_API_KEY")
    orientation = "portrait" if job.format == "shorts" else "landscape"
    width, height = (1080, 1920) if job.format == "shorts" else (1920, 1080)

    downloaded = 0
    for beat in job.beats:
        mp4_path = media_dir / f"beat_{beat.index:02d}.mp4"
        if api_key and _download_pexels_clip(beat.visual_query, orientation, mp4_path, api_key):
            beat.media_path = str(mp4_path)
            downloaded += 1
        else:
            svg_path = media_dir / f"beat_{beat.index:02d}.svg"
            _write_procedural_card(beat.index, beat.heading, beat.visual_query, width, height, svg_path)
            beat.media_path = str(svg_path)

    source = f"pexels ({downloaded}/{len(job.beats)} clips)" if downloaded else "procedural-cards"
    job.log(f"Prepared visual media for {len(job.beats)} beats using {source}.")
    return source
