# TubeForge Master Production Rulebook

Core always-on production standards, quality gates, Shot Lifecycle Finite State Machine (FSM), budget controls, and logging schemas for automated YouTube video production.

For CLI and hybrid provider workflows, see [AUTOMATION_PLAYBOOK.md](AUTOMATION_PLAYBOOK.md).  
For character consistency, IP originality, video motion craft, and cut-matching audits, see [CHARACTER_AND_VIDEO_STANDARDS.md](CHARACTER_AND_VIDEO_STANDARDS.md).

---

## 1. Project Directory Layout & Isolation

Every video project is self-contained inside `projects/<slug>/` (lowercase kebab-case). Keep zero project-specific media or private story drafts at the repository root.

```text
<repo-root>/
├── docs/
│   ├── PRODUCTION_RULES.md             # Master rulebook & Shot Lifecycle FSM (this file)
│   ├── AUTOMATION_PLAYBOOK.md          # CLI triggers, cost gates, hybrid pipelines
│   └── CHARACTER_AND_VIDEO_STANDARDS.md # IP gate, character sheets, motion & cut rules
├── projects/<slug>/                    # Gitignored local production workspace
│   ├── README.md                       # Brief, runtime target, format, status
│   ├── concept-brief.md                # Optional: 3-round concept intake (want/need/wound)
│   ├── directors-brief.md              # Optional: emotional architecture, mood board, anti-goals
│   ├── characters.md                   # Cast, creature, and vessel sheets + reference IDs
│   ├── locations.md                    # Optional: location-as-character sheets & World Bible
│   ├── style-bible.md                  # Palette, camera/lens philosophy, physics, lighting
│   ├── sound-bible.md                  # Optional: score prompts, SFX, ambient beds, silence
│   ├── assets/references/              # Approved character, prop, and location stills
│   ├── source/                         # Original scripts and briefs
│   ├── script/                         # index.md, 00-30s-test.md, part-XX-<slug>.md
│   ├── queue/                          # Self-contained external render manifests
│   ├── renders/                        # Rendered clips and extracted handoff frames
│   ├── episodes/                       # For >20 min stories: ep-XX-<slug>/ with own script/
│   └── logs/                           # production.csv, continuity.csv, sound.csv, credits.csv, rights.csv
```

Load only the active project and active script part per session. Verify live third-party pricing, watermarks, eligibility, and licenses before any paid or commercial publish.

---

## 2. Master Production Order & Hard Gates

Execute in order without skipping gates:

1. **Whole story & creative direction first (Stages 0–4):** Complete Concept Brief, Story Bible / Scene Plan, optional Director's Brief, full screenplay, and proof-of-concept package (`00-30s-test.md` + `effects-reference.md`) before generating any character stills or video clips.
2. **10-point Story Editor check & animatic gate (`ScriptCheck`):** Audit against the story bible and scene plan, rewrite **only** failing scenes, run a timed read-aloud (`~140 WPM`) or quick animatic test, and confirm sign-off before production.
3. **Lock cast, world & sound before Take 1:** Build separated character/creature turnaround references, empty establishing location plates, and style/palette locks before generating video motion.
4. **Chapter split & frame chaining:** Split sequences into continuous chapters within the target video model's clip limit (`10–15s` standard video models; up to `45s` on long-horizon models). Chain via exact start + end frames; each chapter opens on the **exact last clean frame** of the previous chapter.
5. **Precision prompting & hybrid execution:** Combine cloud AI generation with local open-source tools (Blender, FFmpeg, Krita, ComfyUI/ControlNet, Real-ESRGAN, DaVinci Resolve) where each excels.
6. **Timecoded review & post polish:** Inspect first, middle, and final frames at 100% zoom. Report bad timecodes only. Apply interpolation, upscaling (1-frame gate first), color grade, editable captions, and final mix in post.

---

## 3. Runtime Cap, Partitioning & Shot Lifecycle FSM

- **Runtime ceiling:** Standalone long-form videos target `16–19 minutes` (strictly `< 20 minutes`, `~2,800–3,400 words`). Longer stories split into playlist episodes (`episodes/ep-XX-<slug>/`, `14–16 min` / `~2,300–2,800 words` each) with explicit `CONTINUITY LEDGER` handoffs. YouTube Shorts stay `<= 60 seconds` (target `35–55s`).
- **Script partitioning:** Break multi-act scripts into `2–5 min` part files (`part-01-<slug>.md`, typically one act per file). Log statuses and handoff frames in `logs/continuity.csv` between parts.
- **Proof-of-concept first:** Always build and validate a `10–30 second` proof-of-concept test (`24 fps` CFR) before generating full episodes.

### Explicit Shot Lifecycle FSM

Every shot occupies exactly one state at a time. Never skip states or bypass transition guards.

| Current State | Allowed Next States | Transition Guard |
| :--- | :--- | :--- |
| `Planned` | `Still Drafted` | Shot ID, in/out, tier (`0`/`1`/`2`), axis, and fallback still confirmed; `count = 1`. |
| `Still Drafted` | `Still Approved`, `Still Rejected` | Inspect at 100% for IP originality, identity, framing, hands, contact shadows, light, horizon, and continuity. |
| `Still Rejected` | `Still Drafted` | Log 1 broken variable. Edit in-place if `>= 85%` good; otherwise rewrite 1 variable only. |
| `Still Approved` | `Static Locked`, `Motion Generated (S1)` | Tier 0 goes straight to `Static Locked` (0 video credits). Tier 1/2 requires `dry_run` quote + explicit approval. |
| `Motion Generated (S1)` | `Inspected (S1)` | Clip finished; inspect first, middle, and final frames at 100% zoom (plus audio if present). |
| `Inspected (S1)` | `Locked`, `Motion Rejected (S1)` | `Locked` if zero critical/major defects; otherwise log bad timecodes + 1 broken variable. |
| `Motion Rejected (S1)` | `Motion Generated (S2)` | Change **1 variable only** + state pass criterion + explicit approval (never repeat identical prompt). |
| `Motion Generated (S2)` | `Inspected (S2)` | Clip finished; inspect first, middle, and final frames at 100% zoom. |
| `Inspected (S2)` | `Locked`, `Static Locked` | `Locked` if passing; otherwise **2-Strike cap reached** — route to zero-credit fallback (static still with editor pan/crop, 2D/3D layer animation, or shorter split clip). |

---

## 4. Core Quality & Budget Standards

- **Mute test:** Every scene has setup, change, and payoff readable with audio muted.
- **One visible change per beat:** Split complex action into setup, impact, and reaction (strictly 1 primary action per 4–6s block).
- **Honest verification:** Never claim unseen frames, renders, or audio. Mark hidden or missing reference details as `unknown`. Label assumptions explicitly.
- **Single-variable iteration:** Change exactly one variable per retry with a stated pass criterion.
- **Stills first:** Never call video generation until the start frame is `Still Approved`.
- **Tier 0 (30% static rule):** Establishing shots, horizons, holds, and quiet scenery stay static stills animated via editor push/pan/crop, multiplane layers, or Blender (0 video credits).
- **Single-output testing:** Always use `count = 1` / `outputs = 1` on every unproven prompt.
- **Model tiering:** Use fast/low-cost models (`480p`/`768p` drafts) for blocking and B-roll; reserve flagship `2K`/hero models for key acting, complex physics, and lip sync.
- **Edit over re-roll:** Repair `85%+` good stills with targeted single-flaw edits instead of regenerating from scratch.
- **Upscaling gate:** Extract and upscale one native frame first; inspect at 100% zoom before upscaling a full clip.
- **2-Strike Rule:** Never repeat an identical failed prompt. After two failed video strikes, switch to the zero-credit fallback or local pipeline.
- **Budget & spend tracking:** Always quote with `dry_run` first, confirm spend cap (`max_credits`), reserve budget for at least one retry, and log actual spend in `logs/credits.csv` before rerunning.
- **No burned-in text or logos:** Keep generated frames and packaging blank with clean negative space. Add editable titles, captions, and channel branding strictly in post-production.

---

## 5. Standard CSV Log Schemas (`logs/`)

Initialize every production workspace with these exact CSV headers (available via `tubeforge init-logs <job_id>`):

- `production.csv`: `Shot,In,Out,Reference,Motion,Screen direction,Take,Cost,Issue,Fix,Approved`
- `continuity.csv`: `Character,Reference file,Face anchors,Silhouette,Outfit version,Prop hand,Palette,Light direction,Last pose,Next pose,Intentional changes`
- `sound.csv`: `Cue,In,Out,Layer,Source,Fade,Priority,License`
- `credits.csv`: `Date,Tool,Model,Resolution,Seconds,Outputs,Cost per output,Total credits,Remaining,Reset,Notes`
- `rights.csv`: `Asset,Source URL,Creator,License,Permission evidence,Attribution,Commercial use,Date checked,Project`

---

## 6. Rights, Privacy & Delivery Specifications

- **Rights & licensing:** Log every third-party stock clip, audio bed, font, model checkpoint, and software asset in `logs/rights.csv` before publishing (`pending` until verified). Clearly disclose synthetic/AI-generated visuals where required by YouTube policy.
- **Privacy hygiene:** Never include personal names, emails, private local paths, or API secrets inside prompts, subtitles, descriptions, or upload payloads. Run `tubeforge audit <job_id>` before every publish.
- **Delivery specs:** Lock resolution, aspect ratio, and constant frame rate before batch runs:
  - Long-form: `1920x1080` (16:9) or `2560x1440` (2K), `24 fps` CFR (or `30 fps` CFR for screen/tutorial content)
  - Shorts: `1080x1920` (9:16), `24 fps` or `30 fps` CFR
  - Audio: `48 kHz` stereo WAV / AAC, normalized to YouTube loudness (`-14 LUFS`, `-1 dBTP` true peak)
