from __future__ import annotations

from pathlib import Path

from tubeforge.models import VideoJob


def _fmt_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    hrs, rem = divmod(ms, 3600_000)
    mins, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def _fmt_ass_time(seconds: float) -> str:
    cs = int(round(max(0.0, seconds) * 100))
    hrs, rem = divmod(cs, 3600_00)
    mins, rem = divmod(rem, 60_00)
    secs, centis = divmod(rem, 100)
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def _split_chunks(text: str, max_words: int) -> list[str]:
    words = text.strip().split()
    if not words:
        return []
    return [
        " ".join(words[i : i + max_words])
        for i in range(0, len(words), max_words)
    ]


def generate_captions(job: VideoJob, job_dir: Path, gap_sec: float = 0.25) -> tuple[Path, Path]:
    """Generate synced .srt and styled .ass subtitles + exact YouTube chapter timestamps."""
    cap_dir = job_dir / "captions"
    cap_dir.mkdir(parents=True, exist_ok=True)
    srt_path = cap_dir / "subtitles.srt"
    ass_path = cap_dir / "subtitles.ass"

    is_shorts = job.format == "shorts"
    play_x, play_y = (1080, 1920) if is_shorts else (1920, 1080)
    max_words = 5 if is_shorts else 9
    font_size = 74 if is_shorts else 54
    margin_v = 340 if is_shorts else 72

    srt_entries: list[str] = []
    ass_events: list[str] = []
    chapters: list[str] = []

    cursor = 0.0
    cue_idx = 1

    for beat in job.beats:
        mm, ss = divmod(int(cursor), 60)
        chapters.append(f"{mm:02d}:{ss:02d} {beat.heading}")

        dur = float(beat.duration_sec or beat.target_seconds or 8.0)
        chunks = _split_chunks(beat.narration, max_words=max_words)
        if not chunks:
            cursor += dur + gap_sec
            continue

        total_words = sum(len(c.split()) for c in chunks)
        local_t = cursor
        for chunk in chunks:
            weight = len(chunk.split()) / float(max(1, total_words))
            seg_dur = max(0.4, dur * weight)
            t0 = local_t
            t1 = min(cursor + dur, local_t + seg_dur)

            srt_entries.append(
                f"{cue_idx}\n{_fmt_srt_time(t0)} --> {_fmt_srt_time(t1)}\n{chunk}\n"
            )
            ass_text = chunk.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
            ass_events.append(
                f"Dialogue: 0,{_fmt_ass_time(t0)},{_fmt_ass_time(t1)},Default,,0,0,0,,{ass_text}"
            )
            cue_idx += 1
            local_t = t1

        cursor += dur + gap_sec

    srt_path.write_text("\n".join(srt_entries), encoding="utf-8")

    ass_header = "\n".join(
        [
            "[Script Info]",
            "ScriptType: v4.00+",
            f"PlayResX: {play_x}",
            f"PlayResY: {play_y}",
            "ScaledBorderAndShadow: yes",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            f"Style: Default,Arial,{font_size},&H00FFFFFF,&H0000D7FF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,{margin_v},1",
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
            *ass_events,
            "",
        ]
    )
    ass_path.write_text(ass_header, encoding="utf-8")

    job.seo.chapters = chapters
    job.outputs.srt_path = str(srt_path)
    job.outputs.ass_path = str(ass_path)
    job.log(f"Generated {cue_idx - 1} synced subtitle cues (.srt & .ass) and {len(chapters)} chapters.")
    return srt_path, ass_path
