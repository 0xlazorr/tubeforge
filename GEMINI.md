# TubeForge CLI & Hybrid Automation Playbook (GEMINI.md)

Terminal and agent orchestration playbook for automating **concept -> script -> character & location locks -> storyboard -> cloud/local generation -> inspection -> handoff -> YouTube upload prep**.

All core studio gates and FSM rules live in [AGENTS.md](AGENTS.md), and deep workflows live in modular skills under `skills/`. Load the matching skill before running any trigger below.

---

## 1. Workflow Triggers & Mandatory Approval Gates

| Trigger | Automated Actions | Mandatory Gate |
| :--- | :--- | :--- |
| `Init <slug>` | Runs `python3 scripts/tubeforge_audit.py init-project <slug>` to scaffold `projects/<slug>/` (`README.md`, `characters.md`, `style-bible.md`, `assets/references/`, `script/`, `queue/`, `renders/`, and all 5 `logs/*.csv`). | None (local files only). |
| `Concept <slug>` | Runs `youtube-script-and-seo` 3-round concept intake (max 3 questions/round) and writes `concept-brief.md`. | User approves Concept Brief before Story Spine. |
| `Story <slug>` | Runs staged screenwriting: Stage 1 (3 concepts + framework pick) -> Stage 2 (Story Bible + Scene Plan) -> Stage 3 (screenplay in `2–5 min` parts) -> Stage 4 (`00-30s-test.md`). | Stop after Stage 1, Stage 2, every act/part, and each episode. |
| `Direction <slug>` | Writes `directors-brief.md` (emotional arc, visual metaphor, lens/color philosophy, mood board, anti-goals) and updates `style-bible.md`. | User locks Direction Brief before Cinematography. |
| `ScriptCheck <slug>` | Runs the 10-point Story Editor audit (`Problem \| Scene \| Fix` table checking `~140 WPM` runtime, causality, distinct voices, polarity shift, and mute-test readability) and rewrites **only** failing scenes. | User `OK` before character sheets or generation. |
| `Sheet <slug>` | Loads `youtube-character-consistency` to produce IP-safe Locked Character Sheets and 7 separated reference views (View 1 Anchor first, then Views 2–7 sequentially). | Explicit `IP-Safety: PASS` + `Still Approved` before video. |
| `Locations <slug>` | Produces `locations.md` World Bible + 3 plates per key set (Empty Establishing Plate, Emotional Peak, Detail Insert). | User approves empty plates before video. |
| `Storyboard <slug> <part>` | Loads ONLY active `part-XX`, `characters.md`, `locations.md`, and `style-bible.md`. Outputs shot table, Tier `0`/`1`/`2` split, fallback stills, and single-beat motion prompts. | User approves shot plan + tier split. |
| `Render <slug> <part>` | Runs Stills Phase (`count = 1`) -> Video Phase (cloud API or local OSS hybrid) -> downloads/saves clips to `projects/<slug>/renders/`. | `dry_run` quote + `y/n` approval + `max_credits` cap on every paid call. |
| `Review <slug> <clip>` | Extracts first, middle, and final frames via `ffmpeg` and inspects at 100% zoom (plus audio sync). Reports **bad timecodes only** and updates `logs/production.csv`. | Strike 1 -> 1-variable retry. Strike 2 -> `Static Locked` fallback. |
| `Handoff <slug> <part>` | Extracts exact last clean frame, logs 8 cut-matching continuity fields in `logs/continuity.csv`, and links next chapter's start frame. | Ready for next chapter. |
| `Audit <slug>` | Runs `python3 scripts/tubeforge_audit.py audit projects/<slug>` to enforce Priority 1 IP originality, zero-PII/secret leak checks, and pacing bounds. | Must exit `0` (`PASS`) before any public upload. |

---

## 2. Automated Generation Execution Sequence

1. **Pre-flight (read-only):** Verify credits, tool availability (`ffmpeg`, `python3`), and model capabilities before launching any batch.
2. **Stills phase (`Still Drafted` -> `Still Approved`):**
   - Route Tier 0 shots (30% of runtime) straight to `Static Locked` (0 video credits).
   - Quote every missing still with `dry_run` and `count = 1`; wait for explicit `y/n` confirmation.
   - Generate sequentially when visual order matters.
   - Repair `85%+` good stills with targeted single-flaw edits instead of re-rolling.
   - **Hard gate:** Never start video generation until all required start/end stills are `Still Approved`.
3. **Video phase (`Motion Generated` -> `Inspected` -> `Locked`):**
   - Draft/block at low resolution (`480p`/`768p`) before flagship renders.
   - Quote via `dry_run`, confirm `max_credits`, and keep `outputs = 1` on unproven prompts.
   - Inspect first, middle, and final frames at 100% zoom before marking `Locked`.
4. **Last-frame handoff extraction:**
   ```bash
   ffmpeg -sseof -0.1 -i renders/ch-01-locked.mp4 -update 1 -q:v 1 renders/ch-02-start.png
   ```
5. **Post-production & compliance audit:**
   - Split clips at hard cuts before frame interpolation; verify 1 upscaled frame at 100% zoom before batch upscaling.
   - Apply one shared color grade, editable `.srt`/`.ass` captions, and `-14 LUFS` audio loudness.
   - Update all 5 CSV logs and run `python3 scripts/tubeforge_audit.py audit projects/<slug>`.

---

## 3. Hybrid Local Open-Source + Cloud Pipeline

- **Upstream control (Local -> Cloud):** Render 3D blockouts/depth/line art in **Blender** or **Storyboarder**, paint or repair hero frames in **Krita** or **OpenToonz**, or lock style locally in **ComfyUI + ControlNet**, then pass approved stills into cloud video generators.
- **Downstream finishing (Cloud -> Local):** Finish approved clips locally with cut-split **Practical-RIFE**, **Real-ESRGAN** (after 1-frame 100% zoom gate), **FFmpeg**, **DaVinci Resolve**, or **Blender**.

---

## 4. Safety, Inspection & Cost Gates

- Never execute any paid generation call without `dry_run` quoting, explicit `y/n` approval, and a hard credit cap (`max_credits`).
- Never run `count > 1` or `outputs > 1` on unproven prompts.
- Never repeat an identical failed prompt (enforce `AGENTS.md` Shot FSM and 2-Strike Rule).
- Never embed personal paths, emails, API keys, or copyrighted studio/brand names in prompts or exported metadata.
