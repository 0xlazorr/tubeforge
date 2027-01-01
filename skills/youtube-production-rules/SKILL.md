---
name: youtube-production-rules
description: Master YouTube video production rulebook enforcing staged production order, runtime caps, the Shot Lifecycle Finite State Machine (FSM), 2-Strike retry cap, Tier 0 static budget rules, dry-run cost gates, and standard CSV production logs. Use when initializing a YouTube video project, planning shots and budgets, auditing production state transitions, or setting up production/continuity/sound/credits/rights logs.
---

# YouTube Production Rules

Enforce disciplined, cost-controlled, repeatable production workflows for YouTube long-form videos and Shorts.

## When to Use

- Initializing a new YouTube video project or series workspace.
- Planning shots, budgets, model tiers, and zero-credit static fallbacks.
- Tracking shot lifecycle states, retries (2-Strike Cap), or production logs.
- Enforcing delivery specs, licensing logs, and pre-publish privacy/IP checks.

## 1. Master Production Order (Do Not Skip Gates)

1. **Whole story & direction first:** Lock Concept Brief, Story Bible / Scene Plan, optional Director's Brief, full screenplay, and a `10–30s` proof-of-concept test before generating stills or clips.
2. **10-point Story Editor check (`ScriptCheck`):** Audit every scene against the Story Bible and `~140 WPM` runtime target; rewrite **only** failing scenes; obtain user `OK`.
3. **Lock cast, world & sound before Take 1:** Pass the Priority 1 **IP & Brand Originality Gate** and lock character turnaround sheets, empty location plates, palette, and lighting grammar before generating video motion.
4. **Chapter split & frame chaining:** Split into continuous chapters within the target model's clip limit (`10–15s` standard video models; up to `45s` on long-horizon models). Open each chapter on the **exact last clean frame** of the prior chapter.
5. **Timecoded review & post polish:** Inspect first, middle, and final frames at 100% zoom. Report bad timecodes only. Perform 1-frame upscale verification, shared color grading, editable captions, and `-14 LUFS` audio finish in post.

## 2. Runtime Caps & Script Partitioning

- **Standalone long-form:** `16–19 minutes` (strictly `< 20 minutes`, `~2,800–3,400 words`).
- **Multi-episode playlists:** Split stories exceeding 20 minutes into `14–16 minute` episodes (`~2,300–2,800 words` each) with an explicit `CONTINUITY LEDGER` between episodes.
- **YouTube Shorts:** `<= 60 seconds` (target `35–55s`, `1080x1920`, `9:16`).
- **Part files:** Break multi-act scripts into `2–5 minute` part files (`part-01-<slug>.md`) so each session stays focused and within context limits.
- **Proof-of-concept first:** Validate `script/00-30s-test.md` (or a 10s 2-take + 1-hold test at `24 fps`) before committing to full-episode generation.

## 3. Explicit Shot Lifecycle FSM

Every shot occupies one state at a time. Never skip states or bypass transition guards.

| Current State | Allowed Next States | Transition Guard |
| :--- | :--- | :--- |
| `Planned` | `Still Drafted` | Shot ID, in/out, tier (`0`/`1`/`2`), axis, and fallback still confirmed; `count = 1`. |
| `Still Drafted` | `Still Approved`, `Still Rejected` | Inspect at 100% zoom for IP safety, identity, framing, hands, shadows, light, horizon, and continuity. |
| `Still Rejected` | `Still Drafted` | Log 1 broken variable. Edit in-place if `>= 85%` good; else rewrite 1 variable only. |
| `Still Approved` | `Static Locked`, `Motion Generated (S1)` | Tier 0 routes straight to `Static Locked` (0 video credits). Tier 1/2 requires `dry_run` credit quote + user approval. |
| `Motion Generated (S1)` | `Inspected (S1)` | Inspect first, middle, and final frames at 100% zoom (plus audio if present). |
| `Inspected (S1)` | `Locked`, `Motion Rejected (S1)` | `Locked` if zero critical/major defects; else log bad timecodes + 1 broken variable. |
| `Motion Rejected (S1)` | `Motion Generated (S2)` | Change **1 variable only** + state pass criterion + user approval (never repeat identical prompt). |
| `Motion Generated (S2)` | `Inspected (S2)` | Inspect first, middle, and final frames at 100% zoom. |
| `Inspected (S2)` | `Locked`, `Static Locked` | `Locked` if passing; otherwise **2-Strike cap reached** -> route to zero-credit fallback (static still + editor pan/crop, 2D/3D layer move, or shorter split clip). |

## 4. Quality & Budget Standards

- **Mute test:** Every scene has setup, change, and payoff readable with audio muted.
- **One visible change per beat:** Split complex action into setup, impact, and reaction (strictly 1 primary action per `4–6s` block).
- **Honest verification:** Never claim unseen frames, renders, or audio. Mark hidden/missing reference details as `unknown`. Label assumptions explicitly.
- **Tier 0 (30% static rule):** Establishing shots, horizons, holds, and quiet scenery stay `Static Locked` stills animated with editor push/pan/crop or multiplane layers (0 video credits).
- **Single-output testing:** Keep `count = 1` / `outputs = 1` on every unproven prompt.
- **Model tiering:** Use fast/low-cost tiers (`480p`/`768p`) for blocking and B-roll; reserve flagship `2K` models for hero acting, physics, and lip sync.
- **Edit over re-roll:** Repair `85%+` good stills with targeted single-flaw edits rather than regenerating from scratch.
- **Upscaling gate:** Upscale one native frame first and inspect at 100% zoom before upscaling a full clip.
- **Budget & cost gates:** Quote via `dry_run` first, confirm `max_credits`, reserve budget for at least one retry, and log actual spend in `logs/credits.csv` before rerunning.
- **No burned-in text or logos:** Keep frames clean with open negative space; add editable titles, captions, and channel branding strictly in post-production.

## 5. Standard CSV Log Schemas (`projects/<slug>/logs/`)

Initialize every project with these 5 CSV files (or run `python3 scripts/tubeforge_audit.py init-project <slug>`):

- `production.csv`: `Shot,In,Out,Reference,Motion,Screen direction,Take,Cost,Issue,Fix,Approved`
- `continuity.csv`: `Character,Reference file,Face anchors,Silhouette,Outfit version,Prop hand,Palette,Light direction,Last pose,Next pose,Intentional changes`
- `sound.csv`: `Cue,In,Out,Layer,Source,Fade,Priority,License`
- `credits.csv`: `Date,Tool,Model,Resolution,Seconds,Outputs,Cost per output,Total credits,Remaining,Reset,Notes`
- `rights.csv`: `Asset,Source URL,Creator,License,Permission evidence,Attribution,Commercial use,Date checked,Project`

## 6. Rights, Privacy & Delivery Specifications

- **Rights tracking:** Log every third-party stock clip, audio track, font, model checkpoint, and software asset in `logs/rights.csv` (`pending` until verified) before publishing. Disclose synthetic visuals when required by platform policy.
- **Privacy & secret hygiene:** Never store personal names, emails, local home paths (`/Users/...`, `/home/...`), or API secrets inside prompts, scripts, captions, or upload metadata. Run `python3 scripts/tubeforge_audit.py audit <path>` before publishing.
- **Delivery specs:** Lock resolution, aspect ratio, and constant frame rate before batch runs (`1920x1080` or `2560x1440` at `24 fps`/`30 fps` CFR for long-form; `1080x1920` for Shorts; `48 kHz` stereo audio normalized to `-14 LUFS`, `-1 dBTP`).
