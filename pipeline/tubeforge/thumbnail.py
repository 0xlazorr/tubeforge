from __future__ import annotations

from pathlib import Path

from tubeforge.models import VideoJob


def _wrap_headline(text: str, max_chars: int = 16) -> list[str]:
    words = text.upper().split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:3] or ["YOUTUBE AUTOMATION"]


def generate_thumbnail(job: VideoJob, job_dir: Path) -> Path:
    """Create a 1280x720 high-CTR YouTube thumbnail (PNG via Pillow if installed, plus crisp SVG)."""
    thumb_dir = job_dir / "thumbnail"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    headline = job.seo.thumbnail_headline or job.topic
    lines = _wrap_headline(headline)

    svg_path = thumb_dir / "thumbnail.svg"
    safe_niche = job.niche.upper().replace("&", "&amp;").replace("<", "&lt;")
    tspan_xml = []
    start_y = 285 if len(lines) == 3 else 335
    for idx, line in enumerate(lines):
        safe_line = line.replace("&", "&amp;").replace("<", "&lt;")
        fill = "#facc15" if idx == len(lines) - 1 else "#ffffff"
        tspan_xml.append(
            f'<text x="86" y="{start_y + idx * 124}" fill="{fill}" font-family="Arial Black, Impact, sans-serif" font-size="108" font-weight="900">{safe_line}</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090d1a"/>
      <stop offset="55%" stop-color="#1e1b4b"/>
      <stop offset="100%" stop-color="#7f1d1d"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="720" fill="url(#bg)"/>
  <circle cx="1060" cy="180" r="240" fill="#ef4444" opacity="0.22"/>
  <circle cx="1020" cy="560" r="190" fill="#06b6d4" opacity="0.18"/>
  <rect x="86" y="92" width="320" height="48" rx="10" fill="#ef4444"/>
  <text x="108" y="125" fill="#ffffff" font-family="Arial, sans-serif" font-size="26" font-weight="700">{safe_niche[:20]}</text>
  {"".join(tspan_xml)}
  <rect x="0" y="698" width="1280" height="22" fill="#facc15"/>
</svg>
"""
    svg_path.write_text(svg, encoding="utf-8")

    # Also render a 1280x720 PNG using Pillow when installed (required by YouTube thumbnails API)
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore

        img = Image.new("RGB", (1280, 720), (14, 18, 34))
        draw = ImageDraw.Draw(img)
        draw.rectangle([(0, 0), (1280, 720)], fill=(15, 23, 48))
        draw.rectangle([(80, 90), (420, 142)], fill=(239, 68, 68))
        font_sm = ImageFont.load_default()
        draw.text((100, 108), job.niche.upper()[:24], fill=(255, 255, 255), font=font_sm)
        for idx, line in enumerate(lines):
            draw.text(
                (86, 240 + idx * 110),
                line,
                fill=(250, 204, 21) if idx == len(lines) - 1 else (255, 255, 255),
                font=font_sm,
            )
        draw.rectangle([(0, 696), (1280, 720)], fill=(250, 204, 21))
        png_path = thumb_dir / "thumbnail.png"
        img.save(png_path, format="PNG")
        job.outputs.thumbnail_path = str(png_path)
        job.log(f"Generated 1280x720 PNG thumbnail at {png_path.name}.")
        return png_path
    except Exception:
        job.outputs.thumbnail_path = str(svg_path)
        job.log(f"Generated 1280x720 SVG thumbnail at {svg_path.name}.")
        return svg_path
