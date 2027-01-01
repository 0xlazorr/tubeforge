---
name: youtube-video-motion-craft
description: Video motion prompting, shot consistency, 12 targeted defect repairs, 2-Strike retry fallback, 8-point cut-matching handoff audits, FFmpeg last-frame chaining, and Theme/World Bible locks for AI-generated YouTube videos and animations. Use when writing image-to-video prompts, diagnosing motion artifacts, auditing cut continuity, or setting up visual style bibles.
---

# YouTube Video Motion Craft & Cut-Matching Standards

Direct clean, physically grounded motion clips and seamless cuts across AI video generators and hybrid post-production pipelines.

Never prompt video generation until the start frame still passes IP originality, identity, framing, hand, contact shadow, lighting, and horizon checks (`Still Approved`). Never invent unseen visual details; mark missing details `unknown`.

## When to Use

- Writing single-beat image-to-video or reference-video prompts.
- Diagnosing and fixing motion defects (sliding feet, floating props, flickering backdrop, lip drift, camera wander).
- Auditing continuity across adjacent cuts or extracting handoff frames between chapters.
- Locking a project-wide Theme & World Bible (palette, lighting grammar, lens feel, physics).

## 1. Video Prompt Construction Rules

- **Separate reference from motion:** For image-to-video, focus the prompt on physical action and camera path because the start frame already defines subject and setting. For text-to-video, include concise subject and setting anchors.
- **One visible change per clip:** Never stack competing actions in one clip; split complex beats into separate *setup*, *impact*, and *reaction* takes (1 primary action per `4–6s` beat).
- **No conflicting camera cues:** Choose a static baseline plus at most one motivated move. Never mix tripod lock with tracking. Keep focal changes (zoom) separate from camera travel (dolly/track).
- **Specify path, speed, and stop:** Name starting framing, physical trajectory, concrete tempo (e.g., `"two measured steps in one second"`), and ending hold.
- **Reference role clarity:** When supplying multiple references (subject + lighting), explicitly state which image controls subject shape and which controls light.
- **Secondary motion & acting:** In reaction beats, gaze shifts before the head turns. Delay hair, cloth, capes, braids, and loose props behind primary motion. Block anticipation, contact, overshoot, and settle.
- **No burned-in text or logos:** Leave packaging blank and keep negative space clean; add titles and captions strictly in post-production.

## 2. 12 Common Defect Repairs (Single-Variable Fixes)

Inspect first, middle, and final frames at 100% zoom. Report **bad timecodes only**, name the single broken variable, and change **one variable only**:

| Defect | Targeted Single-Variable Fix |
| :--- | :--- |
| **Sliding feet** | Use static side view; anchor foot contact to floor and retime stride. |
| **Floating props** | Show contact shadows in the approved still; start with grip established and end before release. |
| **Rubbery motion** | Separate anticipation, contact, and recovery into shorter focused clips. |
| **Camera wanders** | Specify `"fixed tripod, stable horizon, only fabric moves"`; stabilize minor drift against a rigid edge. |
| **Flickering backdrop** | Mask moving subject over a held clean plate; feather edge and check hair at full speed. |
| **Chaotic action** | Split setup, impact, and reaction into separate takes with one actor and one action each. |
| **Lip drift** | Lock final spoken audio first; sync a short frontal take and cover difficult syllables with reaction shots. |
| **Unwanted slow motion** | State a concrete tempo; trim idle frames before speeding up in post. |
| **Exposure pumping** | Simplify moving glow sources; keyframe compensating exposure curve over the span. |
| **Unstable horizon** | Track a distant horizontal edge, keyframe roll correction, and crop minimally. |
| **Muddy upscale** | Extract and upscale one native frame first; inspect at 100% zoom before upscaling the full clip. |
| **Flat animation** | Delay hair or cloth behind main action, add a short hold after impact, and verify silhouette. |

### Background Repair, Shot Extension & 2-Strike Cap

- **Background repair:** Preserve foreground motion, camera path, and existing shadows; inspect first, middle, and final frames at 100% zoom.
- **Extending a moving shot:** Record exact direction, speed, light source, and ambience from the last second; replay the join three times.
- **2-Strike Rule:** Never re-run an identical failed prompt twice. After two failed video strikes on the same shot, stop spending credits and route to `Static Locked` (approved still + editor push/pan/crop, 2D/3D layer move, or shorter split clip).

## 3. Matching Across Cuts (8-Point Handoff Protocol)

Extract the exact last clean frame before generating the next chained clip:

```bash
ffmpeg -sseof -0.1 -i renders/ch-01-locked.mp4 -update 1 -q:v 1 renders/ch-02-start.png
```

Compare all 8 continuity anchors at every cut:

1. Exit pose vs. entry pose
2. Gaze direction and eyeline
3. Weight-bearing foot and movement direction
4. Prop state and hand occupancy
5. Outfit version (`v1`/`v2`/`v3`) and damage/wetness state
6. Key light direction, shadow side, and color temperature
7. Weather, wind direction, and atmospheric density
8. Action axis (stay on one side; bridge any reversal with a neutral wide or head-on shot)

### Required Cut-Matching Audit Output Table

```text
Cut ID | Observed mismatch | Severity | Cheapest edit fix | Regeneration fallback
```

- **Bad match cut:** Feed the exact last clean frame as the next reference and match velocity and direction.
- **Visible loop seam:** Match opening and closing poses with identical velocity; trim the duplicate end frame and test three loops.
- **Inconsistent color:** Match exposure on a neutral surface, match white balance, then apply one shared color grade across the sequence last.
- **Physical cut bridges:** Cut on action with matching limb angle, eye match on blink, horizon match, occlusion/pillar wipe, smoke/spray veil, rain dissolve, or shadow bridge.

## 4. Theme & World Bible Lock

Define once per project (`style-bible.md`) and reuse across every pass:

- **Palette by act/phase:** Grounded base colors, one disciplined hero accent color, and intentional shifts for tonal turns.
- **Lighting grammar:** Named consistent setups per scene (window key, neon split, caustics, moon wash, rim light, silhouette, cloud break, low key, overcast).
- **Lens & camera feel:** Consistent focal impression (e.g., 35mm cinematic) and motivated camera baseline.
- **Surface & skin texture:** Natural grain and weathered textures; reject plastic smoothing in 2D anime.
- **Physics rules:** Honest weight, inertia, gravity, drag, buoyancy, and wind lag on hair/cloth/flags.
- **Continuity props:** Track persistent objects and vehicles by version (`v1` intact -> `v2` damaged -> `v3` repaired); remove destroyed items from all later shots.
