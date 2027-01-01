# TubeForge Automation & Hybrid Pipeline Playbook

Operational playbook for automating **script -> storyline -> character & location locks -> storyboard -> cloud/local generation -> inspection -> handoff -> YouTube upload** with strict human approval, privacy, and cost gates.

Core FSM and studio gates live in [PRODUCTION_RULES.md](PRODUCTION_RULES.md).  
Character originality, visual consistency, and video craft live in [CHARACTER_AND_VIDEO_STANDARDS.md](CHARACTER_AND_VIDEO_STANDARDS.md).

---

## 1. End-to-End Stage Triggers & Mandatory Gates

| Stage / Trigger | Automated Actions | Mandatory Gate |
| :--- | :--- | :--- |
| `Init` | Scaffolds project workspace (`README.md`, `characters.md`, `style-bible.md`, `assets/references/`, `script/`, `queue/`, `renders/`, and all 5 `logs/*.csv`). | None (local files only). |
| `Concept` | Runs 3-round concept intake (max 3 questions/round) and writes `concept-brief.md` (Want/Need/Wound, Tone Refs, Emotional Journey). | User approves Concept Brief before Story Spine. |
| `Story` | Runs staged screenwriting: **Stage 1** (3 concepts + framework pick) -> **Stage 2** (Story Bible + Plants & Payoffs + Scene Plan) -> **Stage 3** (screenplay in `2–5 min` parts) -> **Stage 4** (`00-30s-test.md` + `effects-reference.md`). | Stop after Stage 1, Stage 2, every act/part, and each episode; run `ScriptCheck` before sheets. |
| `Direction` | Writes `directors-brief.md` (Emotional Architecture, Visual Metaphor, Color/Lens/Movement Philosophy, Mood Board, Anti-Goals) and updates `style-bible.md`. | User locks Direction Brief before Cinematography. |
| `ScriptCheck` | Runs a strict 10-point Story Editor audit (`Problem \| Scene \| Fix` table checking planned scenes, spoken lines, `~140 WPM` runtime, consistency, payoffs, rules, causality, distinct voices, polarity shift, and mute-test feasibility), rewriting **only** failing scenes. | User `OK` after timed read-aloud / animatic test before generation. |
| `Sheet` | Generates separated character reference prompts (or turnarounds) + `characters.md` visual/asymmetry locks and explicit **IP & Brand Originality Gate** sign-off. | User approves character stills (`Still Approved`) + IP `PASS`. |
| `Locations` | Builds `locations.md` World Bible + 3 plates per key set (Empty Establishing Plate, Emotional Peak, Detail Insert). | User approves empty location plates before video. |
| `Audio` | Builds `sound-bible.md` (Score, Motifs, Designed Silence, SFX) and synthesizes TTS voiceover + synced `.srt`/`.ass` captions. | `dry_run` cost approval before any paid audio API call. |
| `Storyboard` | Outputs shot table, Tier `0`/`1`/`2` split, fallback stills, and single-beat prompts. | User approves shot plan + tier split. |
| `Render` | Executes Stills Phase -> Video Phase (cloud API or local FFmpeg/OSS hybrid) -> Thumbnail generation -> downloads/saves to `renders/`. | `dry_run` quote + `max_credits` cap + `Still Approved` gate before video. |
| `Review` | Extracts first/middle/final frames via `ffmpeg` and inspects at 100% zoom + checks audio sync. Reports **bad timecodes only** and updates `logs/production.csv`. | Strike 1 fail -> 1-variable retry. Strike 2 fail -> `Static Locked` fallback. |
| `Handoff` | Extracts exact last clean frame, logs exit pose/gaze/foot/prop/light/weather in `logs/continuity.csv`, and links the next chapter's start frame. | Ready for next chapter. |
| `Audit & Upload` | Runs `tubeforge audit <job_id>` (IP gate, privacy/PII leak check, pacing check) and prepares/executes YouTube Data API v3 upload with chapters, thumbnail, and optional `publishAt`. | Dry-run receipt first; live publish only when audit passes and `--live` is explicitly requested. |

---

## 2. Automated Generation Execution Sequence

1. **Pre-flight (read-only):**
   - Run `tubeforge doctor` to verify Python, FFmpeg, TTS, stock media, and YouTube OAuth readiness.
   - Check available credits/quotas before starting a paid batch.
2. **Stills phase (`Still Drafted` -> `Still Approved`):**
   - Route Tier 0 shots (30% of runtime) directly to `Static Locked` (0 video credits).
   - Quote every missing start/end still with `dry_run: true` and `count: 1`.
   - Generate sequentially when visual order matters.
   - Inspect every still at 100% zoom; repair `85%+` good stills with targeted single-flaw edits instead of re-rolling.
   - **Hard gate:** Never start video generation until all required start/end frames are `Still Approved`.
3. **Video phase (`Motion Generated` -> `Inspected` -> `Locked`):**
   - Start with cheap/low-res blocking (`480p`/`768p`) before flagship high-res renders.
   - Quote via `dry_run: true`, confirm spend cap (`max_credits`), and run `outputs = 1` on unproven prompts.
   - Inspect first, middle, and final frames at 100% zoom before marking `Locked`.
4. **Handoff extraction between chained clips:**
   ```bash
   ffmpeg -sseof -0.1 -i renders/ch-01-locked.mp4 -update 1 -q:v 1 renders/ch-02-start.png
   ```
5. **Post-production & finishing:**
   - Normalize narration/music mix (`-14 LUFS`), burn or attach `.srt`/`.ass` captions, apply one shared color grade across all cuts, and verify one native upscaled frame at 100% zoom before batch upscaling.
6. **Logging & privacy audit:**
   - Update `logs/production.csv`, `logs/continuity.csv`, `logs/sound.csv`, `logs/credits.csv`, and `logs/rights.csv`.
   - Run `tubeforge audit <job_id>` to verify zero IP violations and zero leaked PII/secrets before uploading.

---

## 3. Hybrid Local Open-Source + Cloud Pipeline

Combine local open-source tools with cloud APIs to minimize credit spend and retain full creative control:

- **Upstream control (Local -> Cloud):**
  - Block 3D camera moves, depth, normals, or line art in **Blender** or **Storyboarder**.
  - Paint or repair hero keyframes in **Krita** or **OpenToonz**.
  - Lock style/structure locally with **ComfyUI + ControlNet** and feed approved plates as cloud reference frames.
- **Downstream finishing (Cloud -> Local):**
  - Split clips strictly at hard cuts before frame interpolation (e.g., **Practical-RIFE**) to avoid cross-cut morphing artifacts.
  - Upscale approved clips with **Real-ESRGAN** (1-frame 100% zoom test first).
  - Assemble final timelines, motion graphics, titles, and captions in **FFmpeg**, **DaVinci Resolve**, or **Blender**.

---

## 4. Queue Manifest Template (External Renderers)

When exporting a shot or chapter to an external video generator, include:

- **Target model & mode:** Model name, aspect ratio, duration limit, resolution (test low -> final high), `outputs = 1`.
- **Attachments (relative paths only — never personal home paths):** Character reference sheet, approved start frame, optional end frame, optional lighting reference.
- **Role mapping:** Explicitly specify which image controls subject shape, which controls lighting, and which controls start/end pose.
- **Single-beat prompt:** Concise action, camera path, concrete tempo, ending hold, zero studio/brand anchors, zero burned-in text.
- **Drop-back path & handoff command:** Target path in `renders/` plus exact `ffmpeg` last-frame extraction command.
- **Strike-2 zero-credit fallback:** Static still + editor pan/crop or local alternative.

---

## 5. Safety, Inspection & Cost Gates

- Never execute a paid generation call without `dry_run` quoting, explicit user confirmation, and a hard credit cap (`max_credits`).
- Never run `count > 1` or `outputs > 1` on unproven prompts.
- Never repeat an identical failed prompt (enforce the 2-Strike Rule and single-variable iteration).
- Never publish to YouTube live without passing `tubeforge audit <job_id>` (IP gate + privacy/secret leak guard).
