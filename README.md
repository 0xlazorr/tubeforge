# TubeForge — End-to-End YouTube Automation Studio

**TubeForge** is a full-stack faceless YouTube video automation studio combining a **Next.js + TypeScript web dashboard**, a **Python media & publishing pipeline**, and a **CLI orchestrator**.

Go from a single topic prompt to a rendered 16:9 YouTube video (or 9:16 Short) with AI scriptwriting, SEO metadata, studio voiceover, synced SRT/ASS subtitles, B-roll assembly, high-CTR thumbnail, and scheduled YouTube Data API v3 upload.

---

## Architecture

```text
Topic / Niche Prompt
        │
        ▼
┌──────────────────────────────┐     shared jobs/<id>/job.json     ┌────────────────────────────────┐
│   Next.js 15 Web Studio      │ ◄───────────────────────────────► │   Python Pipeline & CLI        │
│   (web/ — TypeScript + TW)   │                                   │   (pipeline/tubeforge/)        │
│ • Create & edit video jobs   │                                   │ 1. script_gen.py (Gemini/Local)│
│ • Edit beats, SEO & chapters │                                   │ 2. tts.py (Gemini 3.8 TTS/mac) │
│ • Trigger render stages      │                                   │ 3. captions.py (SRT + ASS)     │
│ • Schedule YouTube uploads   │                                   │ 4. media.py (Pexels B-roll)    │
└──────────────────────────────┘                                   │ 5. video.py (FFmpeg 16:9/9:16) │
                                                                   │ 6. thumbnail.py (1280x720)     │
                                                                   │ 7. youtube.py (Data API v3)    │
                                                                   └────────────────────────────────┘
```

## Key Features

- **AI Script, Beat Sheet & SEO Generator:** Uses Google Gemini (`gemini-helium` via the modern `@google/genai` / `google-genai` Interactions API) to generate retention-structured scripts, scene-by-scene visual search queries, high-CTR title variants, descriptions, tags, and YouTube timestamps—with an instant offline fallback for testing without API keys.
- **Multi-Backend Voiceover (TTS):** Supports **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`) with turn-level `speech_metadata` style control, native macOS `say` voice synthesis, and a deterministic offline WAV fallback.
- **Synced Captions & Chapters:** Automatically measures actual WAV clip durations to emit frame-accurate `.srt` subtitles, styled `.ass` captions (for crisp burned-in Shorts/long-form text), and formatted YouTube chapter markers.
- **Stock B-Roll + FFmpeg Video Assembler:** Searches Pexels for HD/4K stock clips per scene beat and assembles smooth `1920x1080` (16:9) or `1080x1920` (9:16 Shorts) H.264/AAC MP4s with Ken Burns motion and burned-in captions.
- **Automated Thumbnail Generator:** Generates bold `1280x720` high-contrast thumbnails (SVG + PNG via Pillow when available) tailored to the video hook.
- **YouTube Data API v3 Uploader & Scheduler:** Supports OAuth2 resumable video uploads, scheduled `publishAt` timestamps, privacy controls (`private`, `unlisted`, `public`), custom thumbnail uploads, and safe `--dry-run` validation.
- **Production Rules, IP Originality & Privacy Guard:** Built-in compliance engine (`tubeforge audit`) enforcing original IP/brand safety, zero-PII/secret leak checks before upload, 2-strike shot lifecycle rules, and standardized CSV production logs (`production.csv`, `continuity.csv`, `sound.csv`, `credits.csv`, `rights.csv`).
- **Full-Stack Web Dashboard + CLI:** Manage your content calendar, edit scripts/beats, inspect live stage progress, and trigger pipeline runs from either the browser or terminal.

## Production Rules & Security Docs

- [Master Production Rulebook](docs/PRODUCTION_RULES.md) — Production order, runtime caps, Shot Lifecycle FSM, 2-Strike cap, Tier 0 static budget rules, and CSV log schemas
- [Automation & Hybrid Pipeline Playbook](docs/AUTOMATION_PLAYBOOK.md) — Stage gates, stills-first flow, FFmpeg handoffs, and local/cloud hybrid workflows
- [Character Consistency, IP Originality & Video Craft Standards](docs/CHARACTER_AND_VIDEO_STANDARDS.md) — Priority 1 IP & Brand Originality Gate, 7-view character sheets, video defect repairs, and cut-matching audits
- [Security & Privacy Policy](SECURITY.md) — Localhost binding, optional bearer token auth, CSRF/CSP headers, path containment, and zero-PII enforcement

---

## Quick Start

### 1. Clone & Configure Environment

```bash
git clone https://github.com/0xlazorr/tubeforge.git
cd tubeforge
cp .env.example .env
```

Fill in whichever integrations you want to enable in `.env` (none are required to run offline demos and tests):
- `GEMINI_API_KEY` — enables `gemini-helium` scripting/SEO and `gemini-3.8-flash-tts` voiceovers
- `PEXELS_API_KEY` — enables automatic HD stock B-roll downloads
- `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN` — enables YouTube Data API v3 uploads

### 2. Run the Python CLI Pipeline

```bash
cd pipeline
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Check installed dependencies & API readiness
tubeforge doctor

# Create a new YouTube video job and run the full pipeline (dry-run upload)
tubeforge create "5 Hidden AI Workflows Saving Creators 10 Hours a Week" \
  --niche "AI & Productivity" \
  --format long \
  --run-all
```

### 3. Run the Next.js Web Dashboard

```bash
cd web
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to launch the **TubeForge Studio** dashboard.

### 4. Run Tests

```bash
# Python pipeline & CLI test suite
python3 -m unittest discover -s pipeline/tests -v

# Next.js typecheck & production build
cd web && npm run typecheck && npm run build
```

---

## CLI Reference

| Command | Description |
| :--- | :--- |
| `tubeforge doctor` | Inspect Python, FFmpeg, Pillow, and API key readiness |
| `tubeforge create "<topic>" [--format long\|shorts] [--run-all]` | Create a new video job and optionally execute all stages |
| `tubeforge run <job_id> [--stage all\|script\|voice\|captions\|media\|video\|thumbnail\|upload]` | Run one or all pipeline stages for a job |
| `tubeforge list` | List all jobs with current pipeline status and output paths |
| `tubeforge upload <job_id> [--privacy private\|unlisted\|public] [--publish-at ISO8601] [--live]` | Upload (or dry-run) a rendered video to YouTube |
| `tubeforge audit <job_id>` | Audit a job for IP/brand originality, privacy/PII leaks, and pacing compliance |
| `tubeforge init-logs <job_id>` | Initialize standard `production`, `continuity`, `sound`, `credits`, and `rights` CSV logs |

---

## Project Structure

```text
tubeforge/
├── docs/                 # Production rulebook, automation playbook & character/video standards
├── web/                  # Next.js 15 App Router + TypeScript + Tailwind CSS dashboard
├── pipeline/             # Python media, TTS, caption, FFmpeg, thumbnail & YouTube API engine
│   ├── tubeforge/        # Core package, compliance rules engine + CLI (`tubeforge`)
│   └── tests/            # Unit, integration, rules & security test suite
├── .github/workflows/    # Automated CI for Python, Next.js, and privacy/secret scanning
├── SECURITY.md           # Security & privacy policy
├── docker-compose.yml    # Hardened localhost-only containerized local deployment
├── Makefile              # Common developer shortcuts
└── .env.example          # Environment variable template
```

## License

MIT © 2027 TubeForge Contributors
