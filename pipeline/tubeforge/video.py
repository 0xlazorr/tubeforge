from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from tubeforge.models import VideoJob


def build_ffmpeg_plan(job: VideoJob, job_dir: Path) -> dict[str, object]:
    """Build deterministic FFmpeg segment & final assembly commands for 16:9 or 9:16 video output."""
    out_dir = job_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    width, height = (1080, 1920) if job.format == "shorts" else (1920, 1080)
    final_mp4 = out_dir / f"{job.id}.mp4"
    voice_wav = job.outputs.voiceover_path or str(job_dir / "audio" / "voiceover_master.wav")
    ass_path = job.outputs.ass_path

    segment_cmds: list[list[str]] = []
    segment_files: list[str] = []
    colors = ["0x0f172a", "0x1e293b", "0x172554", "0x3b0764", "0x134e4a", "0x431407"]

    for beat in job.beats:
        dur = max(1.0, float(beat.duration_sec or beat.target_seconds or 8.0) + 0.25)
        seg_out = out_dir / f"seg_{beat.index:02d}.mp4"
        segment_files.append(str(seg_out))
        media = beat.media_path or ""
        if media.endswith(".mp4") and Path(media).exists():
            cmd = [
                "ffmpeg",
                "-y",
                "-stream_loop",
                "-1",
                "-i",
                media,
                "-t",
                f"{dur:.3f}",
                "-vf",
                f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps=30,format=yuv420p",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "21",
                str(seg_out),
            ]
        else:
            bg = colors[(beat.index - 1) % len(colors)]
            cmd = [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color=c={bg}:s={width}x{height}:r=30:d={dur:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                str(seg_out),
            ]
        segment_cmds.append(cmd)

    concat_list = out_dir / "concat.txt"
    final_cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_list),
        "-i",
        voice_wav,
    ]
    if ass_path and Path(ass_path).exists():
        escaped_ass = ass_path.replace("\\", "/").replace(":", "\\:")
        final_cmd.extend(["-vf", f"ass='{escaped_ass}'"])
    final_cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(final_mp4),
        ]
    )

    return {
        "width": width,
        "height": height,
        "concatListPath": str(concat_list),
        "segmentFiles": segment_files,
        "segmentCommands": segment_cmds,
        "finalCommand": final_cmd,
        "finalMp4": str(final_mp4),
    }


def assemble_video(job: VideoJob, job_dir: Path) -> Path:
    """Assemble final H.264/AAC MP4 with FFmpeg (or write a runnable render_plan.json if FFmpeg is absent)."""
    plan = build_ffmpeg_plan(job, job_dir)
    out_dir = job_dir / "output"
    plan_path = out_dir / "render_plan.json"
    plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")

    concat_path = Path(str(plan["concatListPath"]))
    seg_files = list(plan["segmentFiles"])  # type: ignore[arg-type]
    concat_path.write_text(
        "\n".join(f"file '{sf}'" for sf in seg_files) + "\n", encoding="utf-8"
    )

    if not shutil.which("ffmpeg"):
        job.outputs.video_path = str(plan_path)
        job.log(
            "FFmpeg not found on PATH; exported runnable FFmpeg render plan to output/render_plan.json."
        )
        return plan_path

    for cmd in plan["segmentCommands"]:  # type: ignore[attr-defined]
        subprocess.run(cmd, check=True, capture_output=True)

    subprocess.run(plan["finalCommand"], check=True, capture_output=True)  # type: ignore[arg-type]
    final_mp4 = Path(str(plan["finalMp4"]))
    job.outputs.video_path = str(final_mp4)
    job.log(f"Rendered final video ({plan['width']}x{plan['height']}) to {final_mp4.name}.")
    return final_mp4
