---
name: youtube-script-and-seo
description: Staged YouTube screenwriting, retention structure, 10-point Story Editor audit (ScriptCheck), and SEO packaging workflow covering Concept Briefs, Story Bibles, Value-Shift Scene Plans, Director/Location/Sound Bibles, high-CTR titles, chapter markers, descriptions, and tags. Use when writing or auditing YouTube video scripts, Shorts scripts, documentary/story episodes, or YouTube SEO metadata.
---

# YouTube Script, Retention & SEO Workflow

Develop complete, retention-engineered scripts and YouTube packaging **before** generating any character stills, voiceovers, or video clips.

## When to Use

- Turning a rough topic or story idea into a structured YouTube script (long-form or Shorts).
- Running a pre-production Story Editor audit (`ScriptCheck`) on an existing script.
- Creating Director, Location, or Sound Bibles before storyboarding.
- Writing high-CTR YouTube titles, thumbnail headlines, chapters, descriptions, and tags.

## 1. Staged Screenwriting Workflow (Stop at Every Gate)

### Stage 0 — Concept Intake (`concept-brief.md`)
Ask at most **3 focused questions per round** (max 3 rounds) to lock:
- **Core promise / Want, Need & Wound** (for narrative) or **Viewer transformation & central question** (for educational/documentary).
- **Target format & runtime:** Shorts (`35–55s`), Standard (`8–15 min`), or Standalone Movie (`16–19 min`, strictly `< 20 min`).
- **Tone & anti-goals:** What this video explicitly avoids (cliché pacing, generic stock filler, copyrighted IP references).
- **Gate:** Wait for user approval of the Concept Brief before Stage 1.

### Stage 1 — Concept Options & Framework Pick
Present **3 distinct angles/hooks** and recommend the best narrative framework (e.g., Mystery Box, Transformation Arc, Problem -> System -> Proof, Escalating Stakes, Countdown/Breakdown).
- **Gate:** Stop and wait for the user to pick one direction.

### Stage 2 — Story Bible, Plants/Payoffs & Value-Shift Scene Plan
Write:
- **Story Bible / Outline:** Premises, core rules, visual motifs, recurring setups and payoffs.
- **Value-Shift Scene Plan:** Every scene must enter late, leave early, and shift polarity (e.g., `confidence -> doubt`, `confusion -> clarity`, `safety -> danger`).
- **Gate:** Stop and confirm the Scene Plan before writing dialogue/narration.

### Stage 3 — Partitioned Script & Beat Sheet
Break long scripts into `2–5 minute` part files (`script/part-01-<slug>.md`, etc.). For every beat (`4–15s`), include:
- **Beat ID & Target Duration**
- **Spoken Narration / Dialogue** (calibrated at `~140 WPM` for natural spoken delivery)
- **Visual Cue / Action** (what is physically visible with audio muted — no abstract concepts)
- **Voice Delivery Cue** (pace, tone, pause, emphasis)
- **For multi-episode series:** Stop after each episode and emit a `CONTINUITY LEDGER` (unresolved hooks, prop states, character positions, wardrobe version).

### Stage 4 — Proof-of-Concept Package (`script/00-30s-test.md`)
Before full production, extract a `10–30 second` vertical slice containing:
- The cold-open hook (`0:00–0:05`)
- 2–3 representative beats testing character consistency, pacing, captions, and audio mix.

## 2. Optional Pre-Production Bibles (For Visual/Animated Channels)

- **Director's Brief (`directors-brief.md`):** Emotional architecture by act, central visual metaphor, color/lens/camera philosophy, 5-image mood board plan, and explicit anti-goals.
- **Location World Bible (`locations.md`):** Treat key locations as characters (emotional + visual identity, window/sky rules) with 3 planned stills per set: *Empty Establishing Plate*, *Emotional Peak*, and *Detail Insert*.
- **Sound Bible (`sound-bible.md`):** Score direction, recurring motifs, designed silence moments, and per-scene Score/SFX/Ambient cues.

## 3. Strict 10-Point Story Editor Audit (`ScriptCheck`)

Before approving any script for voiceover or visual generation, audit against all 10 criteria and return **only** a `Problem | Scene | Fix` table:

1. **Planned scenes present:** Every beat from the Scene Plan is accounted for with zero accidental drops.
2. **Spoken readability:** Lines read naturally aloud without tongue-twisters or essay-style clauses.
3. **Runtime calibration (`~140 WPM`):** Word count matches the target runtime (`<= 135 words` for a 55s Short; `~2,300–3,400 words` for a 16–19 min long-form video).
4. **Internal consistency:** Names, props, numbers, and wardrobe/location states never contradict earlier scenes.
5. **Plants & payoffs:** Every setup pays off; zero dangling promises.
6. **Rule obedience:** Characters and world mechanics stay faithful to established rules.
7. **Causality (`Therefore / But`):** Scenes connect via cause-and-effect, never flat `"and then"` lists.
8. **Distinct voices:** Multiple speakers sound distinct even with speaker labels removed.
9. **Polarity shift & tight entry/exit:** Every scene enters late, shifts emotional/informational value, and leaves early.
10. **Mute-test feasibility:** Every beat has a concrete, filmable visual change readable with audio muted.

Rewrite **only** the scenes flagged in the table, then wait for explicit user `OK`.

## 4. High-CTR YouTube SEO & Packaging Package

Deliver this packaging block with every approved script:

- **Primary Title (`<= 60–70 chars` recommended, max `100`):** Curiosity gap + clear viewer payoff; zero clickbait lies.
- **2 Alternative Titles:** One curiosity-led, one outcome/framework-led for A/B testing.
- **Thumbnail Headline (`2–4 bold words`):** Complements the title instead of repeating it verbatim.
- **First 5-Second Hook:** Matches the thumbnail/title promise immediately to prevent early drop-off.
- **Description (`<= 5,000 chars`):** 2-line keyword-rich summary above the fold + exact `00:00` timestamped Chapters + original hashtags (3–5 max).
- **Tags (`6–15 focused tags`):** Primary topic, niche, format, and natural search phrases.

## 5. Privacy & Originality Gate

- Never include copyrighted franchise/studio names as visual style crutches.
- Never embed personal emails, real names, local paths, or secrets in descriptions, scripts, or metadata.
- Verify with `python3 scripts/tubeforge_audit.py audit <script-or-project-path>`.
