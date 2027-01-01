---
name: youtube-automation-pipeline
description: End-to-end YouTube production automation workflow covering TTS voiceover prep, frame-accurate SRT/ASS captions, royalty-free B-roll sourcing, FFmpeg 16:9 and 9:16 video assembly, 1280x720 thumbnail design specs, pre-upload IP/privacy compliance audits, and scheduled YouTube Data API v3 upload hygiene. Use when automating audio, subtitles, FFmpeg assembly, thumbnails, or YouTube publishing steps.
---

# YouTube Automation Pipeline & Publishing Workflow

Guide AI agents and creators through repeatable, secure, local-first assembly and publishing of YouTube long-form (`16:9`) and Shorts (`9:16`) videos.

## When to Use

- Turning an approved beat-by-beat script into stitched voiceover audio, frame-synced captions, assembled MP4 video, thumbnail, and upload-ready metadata.
- Building FFmpeg assembly commands for `1920x1080` (16:9) or `1080x1920` (9:16) CFR outputs.
- Auditing assets for IP originality, third-party rights, and zero-PII/secret leaks prior to YouTube upload.

## 1. Stage-by-Stage Pipeline Order

Execute sequentially and log every step:

1. **Script & Beat Lock:** Verify `ScriptCheck` passed (`~140 WPM`) and every beat has spoken narration + concrete visual cue.
2. **Voiceover Synthesis (Audio First):**
   - Generate scene-by-scene narration clips (using your preferred TTS engine or recorded voice) at `48 kHz` WAV before cutting video or syncing captions.
   - Measure **exact actual WAV duration** per beat so captions and visual cuts never drift.
   - Normalize stitched voiceover + music bed to YouTube target loudness (`-14 LUFS`, `-1 dBTP` true peak, music ducked `-18 dB` to `-22 dB` under voice).
3. **Frame-Synced Captions & Chapters:**
   - Emit `.srt` (for YouTube closed captions upload) and styled `.ass` (for crisp burned-in captions on Shorts or hooks) computed directly from measured beat durations.
   - Emit `00:00`-anchored YouTube chapter timestamps matching exact beat start times.
4. **Visual Media & B-Roll Prep:**
   - Combine approved character/scene renders (`Still Approved` -> `Locked` / `Static Locked`) with licensed royalty-free B-roll (e.g., Pexels, Pixabay, original footage).
   - Log **every** external clip, audio track, and font in `logs/rights.csv` with source URL, creator, license, and date checked.
5. **FFmpeg Assembly (`16:9` & `9:16`):**
   - Enforce constant frame rate (`24 fps` for animated/cinematic stories, `30 fps` for tutorials/explainers), `yuv420p` pixel format, `libx264` (`-crf 18` to `21`, `-movflags +faststart`), and `aac` `192k` `48 kHz` audio.
   - Keep Shorts vertical safe zones clear (subject in middle two-thirds; leave bottom 20% and right edge clear of YouTube UI overlays).
6. **Thumbnail Spec (`1280x720`, `< 2 MB` PNG/JPG):**
   - High contrast, 1 clear focal subject, `2–4` bold readable words complementing (not duplicating) the title, readable at mobile `168x94` preview size, zero copyrighted logos.
7. **Mandatory Pre-Upload Security & Compliance Audit:**
   - Run the automated audit script before uploading:
     ```bash
     python3 scripts/tubeforge_audit.py audit projects/<slug>
     ```
   - Confirm: `IP Gate: PASS`, `Privacy Gate: PASS` (zero emails, personal home paths, API keys, or OAuth tokens), and `logs/rights.csv` has zero unresolved items.
8. **Upload & Scheduled Publishing Hygiene:**
   - Always validate a **dry-run JSON payload** first before calling YouTube Data API v3 (`videos.insert`).
   - Enforce YouTube's scheduling constraint: when setting `publishAt` (ISO-8601 UTC, e.g., `2027-06-01T15:00:00Z`), `privacyStatus` **must** be `"private"` until scheduled release.
   - Keep OAuth tokens (`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`) strictly in local environment variables or a secret manager — never inside prompts, scripts, or committed files.

## 2. Reference FFmpeg Commands

### Normalize Audio to YouTube Loudness (`-14 LUFS`)
```bash
ffmpeg -y -i audio/voiceover_master.wav \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11" \
  -ar 48000 -ac 2 audio/voiceover_norm.wav
```

### Scale & Pad Mixed Clips to 1080p `24 fps` CFR (16:9)
```bash
ffmpeg -y -i input.mp4 \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=24,format=yuv420p" \
  -c:v libx264 -crf 19 -preset medium -an clip_norm.mp4
```

### Mux Video, Audio & Burned-In `.ass` Captions (Web-Ready MP4)
```bash
ffmpeg -y -i video_concat.mp4 -i audio/voiceover_norm.wav \
  -vf "ass=captions/subtitles.ass" \
  -c:v libx264 -crf 19 -pix_fmt yuv420p -movflags +faststart \
  -c:a aac -b:a 192k -shortest output/final_1080p.mp4
```

### Extract Exact Last Clean Frame for Next Chapter Handoff
```bash
ffmpeg -sseof -0.1 -i renders/ch-01-locked.mp4 -update 1 -q:v 1 renders/ch-02-start.png
```

## 3. Security & Privacy Checklist Before Publishing

- [ ] No real names, personal email addresses, or local home paths (`/Users/...`, `/home/...`) appear in scripts, captions, descriptions, or upload payloads.
- [ ] No API keys, OAuth credentials, or `.env` files are staged or embedded in any workspace artifact.
- [ ] No copyrighted studio names, franchises, or brand marks appear in prompts, visuals, or thumbnails.
- [ ] All third-party footage, music, SFX, and fonts are verified in `logs/rights.csv`.
- [ ] Dry-run upload metadata verified before setting `--live` / publishing publicly.
