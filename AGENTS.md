# TubeForge — Master YouTube Automation Rulebook (AGENTS.md)

Compact always-on rulebook for AI-assisted YouTube video production. Kept intentionally concise so 100% of studio gates, the Shot Lifecycle FSM, privacy/IP guards, and skill routing auto-load without context truncation. Deep workflows live in modular skills under `skills/`.

For CLI and hybrid pipeline triggers, see [GEMINI.md](GEMINI.md).  
For security, privacy, and zero-PII rules, see [SECURITY.md](SECURITY.md).

---

## 1. Directory Layout & Per-Project Isolation

Keep every video project isolated inside `projects/<slug>/` (lowercase kebab-case). Keep zero project-specific media, drafts, or secrets at the repository root.

```text
<workspace-root>/
├── AGENTS.md                                 # Compact always-on production rulebook & FSM (this file)
├── GEMINI.md                                 # CLI & hybrid automation playbook
├── SECURITY.md                               # Security, privacy & zero-PII policy
├── skills/                                   # Portable modular AI skills (progressive disclosure)
│   ├── youtube-production-rules/SKILL.md     # Production order, FSM, 2-Strike cap, Tier 0 budget & CSV logs
│   ├── youtube-script-and-seo/SKILL.md       # Staged screenwriting, 10-point ScriptCheck, YouTube SEO & chapters
│   ├── youtube-character-consistency/SKILL.md # Priority 1 IP Gate, Locked Character Sheet, 7-View Pack & Prompt Kit
│   ├── youtube-video-motion-craft/SKILL.md   # Image-to-video motion, 12 defect repairs, cut-matching & World Bible
│   └── youtube-automation-pipeline/SKILL.md  # Voiceover, SRT/ASS captions, B-roll, FFmpeg, thumbnails & upload prep
├── scripts/
│   └── tubeforge_audit.py                    # Zero-dependency CLI: IP/privacy audit, project scaffolder & skill validator
└── projects/<slug>/                          # Gitignored local production workspace
    ├── README.md                             # Brief, runtime target, format, status
    ├── concept-brief.md                      # Optional: 3-round concept intake
    ├── directors-brief.md                    # Optional: emotional arc, mood board, anti-goals
    ├── characters.md                         # Locked character sheets & reference IDs
    ├── locations.md                          # Optional: location plates & World Bible
    ├── style-bible.md                        # Palette, lens philosophy, physics, lighting
    ├── sound-bible.md                        # Optional: score, SFX, ambient beds, silence
    ├── assets/references/                    # Approved character, prop, and location stills
    ├── script/                               # index.md, 00-30s-test.md, part-XX-<slug>.md
    ├── queue/                                # External renderer manifests
    ├── renders/                              # Rendered clips and extracted handoff frames
    └── logs/                                 # production.csv, continuity.csv, sound.csv, credits.csv, rights.csv
```

Load only the active project, active script part, and matching skill(s) for the current stage.

---

## 2. Skill Routing (Load On Demand)

| Active Task / Trigger | Load Skill | Covers |
| :--- | :--- | :--- |
| `Init`, `Plan`, budget gates, shot states, CSV logs | [skills/youtube-production-rules/SKILL.md](skills/youtube-production-rules/SKILL.md) | Master order, runtime caps, Shot Lifecycle FSM, Tier 0 static rule, 2-Strike cap, CSV log schemas |
| `Concept`, `Story`, `Direction`, `ScriptCheck`, SEO | [skills/youtube-script-and-seo/SKILL.md](skills/youtube-script-and-seo/SKILL.md) | 3-round Concept Brief, Story Bible, Value-Shift Scene Plan, 10-point ScriptCheck, YouTube titles/chapters/tags |
| `Sheet`, character design, turnarounds, IP check | [skills/youtube-character-consistency/SKILL.md](skills/youtube-character-consistency/SKILL.md) | Priority 1 IP & Brand Originality Gate, 2D/3D anime & family-animation modes, 7-view pack, 6-panel deck, single-flaw edits |
| `Storyboard`, `Motion`, `Review`, `Handoff`, defects | [skills/youtube-video-motion-craft/SKILL.md](skills/youtube-video-motion-craft/SKILL.md) | Single-beat video prompts, 12 defect repairs, 2-Strike fallback, 8-point cut-matching audit, World Bible lock |
| `Audio`, `Captions`, `Render`, `Audit`, `Upload` | [skills/youtube-automation-pipeline/SKILL.md](skills/youtube-automation-pipeline/SKILL.md) | TTS voiceover, synced SRT/ASS captions, stock B-roll, FFmpeg assembly, thumbnails, privacy/IP audit, upload metadata |

---

## 3. Master Production Order & Hard Gates

Execute in order without skipping gates:

1. **Whole story & direction first:** Complete Concept Brief, Story Bible/Scene Plan, optional Director's Brief, full screenplay, and a `10–30s` proof-of-concept test before generating any character stills or video clips.
2. **10-point Story Editor check (`ScriptCheck`):** Audit against the story bible and scene plan, rewrite **only** failing scenes, verify `~140 WPM` pacing, and confirm explicit sign-off.
3. **IP & Privacy Gate + Locked Cast/World:** Pass the Priority 1 **IP & Brand Originality Gate** and **Privacy/Secret Leak Guard**, then lock separated character views, empty location plates, and style/palette rules before Take 1.
4. **Chapter split & frame chaining:** Split into continuous chapters within the target video model's clip limit (`10–15s` standard; up to `45s` on long-horizon models). Each chapter opens on the **exact last clean frame** of the previous chapter.
5. **Timecoded review & post polish:** Inspect first, middle, and final frames at 100% zoom. Report bad timecodes only. Apply 1-frame upscale verification, shared color grade, editable captions, and `-14 LUFS` audio finish in post.

---

## 4. Runtime Caps & Shot Lifecycle FSM

- **Standalone long-form:** `16–19 minutes` (strictly `< 20 minutes`, `~2,800–3,400 words`). Longer stories split into playlist episodes (`14–16 min` each) with `CONTINUITY LEDGER` handoffs.
- **YouTube Shorts:** `<= 60 seconds` (target `35–55s`, `9:16`).
- **Script partitioning:** Break multi-act scripts into `2–5 min` part files (`part-01-<slug>.md`).

### Explicit Shot Lifecycle FSM

| Current State | Allowed Next States | Transition Guard |
| :--- | :--- | :--- |
| `Planned` | `Still Drafted` | Shot ID, in/out, tier (`0`/`1`/`2`), axis, and fallback still confirmed; `count = 1`. |
| `Still Drafted` | `Still Approved`, `Still Rejected` | Inspect at 100% for IP safety, identity, framing, hands, shadows, light, horizon, and continuity. |
| `Still Rejected` | `Still Drafted` | Log 1 broken variable. Edit in-place if `>= 85%` good; else rewrite 1 variable only. |
| `Still Approved` | `Static Locked`, `Motion Generated (S1)` | Tier 0 goes straight to `Static Locked` (0 video credits). Tier 1/2 requires `dry_run` quote + explicit user approval. |
| `Motion Generated (S1)` | `Inspected (S1)` | Inspect first, middle, and final frames at 100% zoom (plus audio if present). |
| `Inspected (S1)` | `Locked`, `Motion Rejected (S1)` | `Locked` if zero critical/major defects; else log bad timecodes + 1 broken variable. |
| `Motion Rejected (S1)` | `Motion Generated (S2)` | Change **1 variable only** + state pass criterion + user approval (never repeat identical prompt). |
| `Motion Generated (S2)` | `Inspected (S2)` | Inspect first, middle, and final frames at 100% zoom. |
| `Inspected (S2)` | `Locked`, `Static Locked` | `Locked` if passing; else **2-Strike cap reached** -> route to zero-credit fallback. |

---

## 5. Non-Negotiable Standards & Security

- **Priority 1 IP & Brand Originality Gate:** Never reference copyrighted studios, franchises, brands, or recognizable characters in prompts or sheets. Reject and rebuild design DNA on IP drift.
- **Zero Privacy / Secret Leakage:** Never embed real names, personal emails, local home paths (`/Users/...`, `/home/...`), API keys, or OAuth tokens in prompts, scripts, captions, or YouTube metadata. Run `python3 scripts/tubeforge_audit.py audit <path>` before publish.
- **Mute test & single beat:** Every scene must read clearly with audio muted; limit each 4–6s beat to one visible change.
- **Honest verification:** Never invent unseen visual details from a reference image; mark hidden details `unknown`.
- **Budget & cost gates:** Enforce `dry_run` quotes before paid calls, `count = 1` on unproven prompts, Tier 0 (30% static stills), edit-over-reroll at `85%+`, and the 2-Strike cap.
- **No burned-in text or logos:** Keep generated frames clean with negative space; add titles, captions, and channel branding strictly in post-production.

---

## 6. Standard CSV Log Schemas (`projects/<slug>/logs/`)

- `production.csv`: `Shot,In,Out,Reference,Motion,Screen direction,Take,Cost,Issue,Fix,Approved`
- `continuity.csv`: `Character,Reference file,Face anchors,Silhouette,Outfit version,Prop hand,Palette,Light direction,Last pose,Next pose,Intentional changes`
- `sound.csv`: `Cue,In,Out,Layer,Source,Fade,Priority,License`
- `credits.csv`: `Date,Tool,Model,Resolution,Seconds,Outputs,Cost per output,Total credits,Remaining,Reset,Notes`
- `rights.csv`: `Asset,Source URL,Creator,License,Permission evidence,Attribution,Commercial use,Date checked,Project`
