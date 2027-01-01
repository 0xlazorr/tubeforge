from __future__ import annotations

import base64
import math
import os
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from tubeforge.models import SceneBeat, VideoJob

SAMPLE_RATE = 24000


def measure_wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate() or SAMPLE_RATE
        return round(frames / float(rate), 3)


def _write_fallback_wav(text: str, out_path: Path) -> float:
    """Deterministic speech-paced WAV fallback so offline tests and demos work with zero dependencies."""
    word_count = max(4, len(text.split()))
    duration = max(2.2, min(14.0, word_count / 2.6))
    n_samples = int(duration * SAMPLE_RATE)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        buf = bytearray()
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            # Subtle soft cadence envelope matching syllable timing
            env = 0.08 * (0.5 + 0.5 * math.sin(2.0 * math.pi * 3.2 * t))
            fade = min(1.0, t / 0.08, max(0.0, (duration - t) / 0.08))
            sample = int(32767 * env * fade * math.sin(2.0 * math.pi * 220.0 * t))
            buf.extend(struct.pack("<h", sample))
        wf.writeframes(bytes(buf))
    return measure_wav_duration(out_path)


def _synthesize_gemini_tts(beat: SceneBeat, voice_name: str, out_path: Path) -> bool:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return False
    try:
        from google import genai  # type: ignore

        client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
        interaction = client.interactions.create(
            model="gemini-3.8-flash-tts",
            input=[
                {
                    "type": "user_input",
                    "content": [
                        {
                            "type": "text",
                            "text": beat.narration,
                            "annotations": [
                                {
                                    "type": "speech_metadata",
                                    "style": beat.voice_style or "clear and engaging",
                                }
                            ],
                        }
                    ],
                }
            ],
            response_format={"type": "audio"},
            generation_config={"speech_config": [{"voice": voice_name or "Kore"}]},
        )
        if interaction.output_audio and interaction.output_audio.data:
            out_path.write_bytes(base64.b64decode(interaction.output_audio.data))
            return out_path.exists() and out_path.stat().st_size > 44
    except Exception:
        return False
    return False


def _synthesize_macos_say(beat: SceneBeat, out_path: Path) -> bool:
    if not shutil.which("say"):
        return False
    try:
        res = subprocess.run(
            [
                "say",
                "--data-format=LEI16@24000",
                "--channels=1",
                "--file-format=WAVE",
                "-o",
                str(out_path),
                beat.narration,
            ],
            capture_output=True,
            timeout=30,
            check=False,
        )
        return res.returncode == 0 and out_path.exists() and out_path.stat().st_size > 100
    except Exception:
        return False


def _concat_wavs(wav_paths: list[Path], out_path: Path, gap_sec: float = 0.25) -> float:
    """Concatenate mono/stereo PCM WAVs cleanly into one master voiceover WAV."""
    if not wav_paths:
        return 0.0

    with wave.open(str(wav_paths[0]), "rb") as first:
        params = first.getparams()
        nchannels = params.nchannels
        sampwidth = params.sampwidth
        framerate = params.framerate

    silence_frames = b"\x00" * (int(framerate * gap_sec) * nchannels * sampwidth)
    with wave.open(str(out_path), "wb") as out_wf:
        out_wf.setnchannels(nchannels)
        out_wf.setsampwidth(sampwidth)
        out_wf.setframerate(framerate)
        for idx, wp in enumerate(wav_paths):
            with wave.open(str(wp), "rb") as in_wf:
                out_wf.writeframes(in_wf.readframes(in_wf.getnframes()))
            if idx < len(wav_paths) - 1:
                out_wf.writeframes(silence_frames)

    return measure_wav_duration(out_path)


def generate_voiceovers(job: VideoJob, job_dir: Path, prefer_local_say: bool = False) -> str:
    """Synthesize each scene beat's voiceover and stitch a single master voiceover WAV."""
    audio_dir = job_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    clip_paths: list[Path] = []
    backend_used = "fallback-wav"

    for beat in job.beats:
        clip_path = audio_dir / f"beat_{beat.index:02d}.wav"
        ok = False
        if not prefer_local_say and _synthesize_gemini_tts(beat, job.voice_name, clip_path):
            backend_used = "gemini-3.8-flash-tts"
            ok = True
        elif _synthesize_macos_say(beat, clip_path):
            backend_used = "macos-say"
            ok = True

        if not ok:
            _write_fallback_wav(beat.narration, clip_path)

        dur = measure_wav_duration(clip_path)
        beat.audio_path = str(clip_path)
        beat.duration_sec = dur
        clip_paths.append(clip_path)

    master_wav = audio_dir / "voiceover_master.wav"
    total_dur = _concat_wavs(clip_paths, master_wav, gap_sec=0.25)
    job.outputs.voiceover_path = str(master_wav)
    job.log(
        f"Synthesized {len(clip_paths)} voice clips ({total_dur:.2f}s total) using {backend_used}."
    )
    return backend_used
