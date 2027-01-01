# Character Consistency, IP Originality & Video Craft Standards

Production rules for creating original animated characters, preventing copyright/brand violations, maintaining strict visual continuity, and directing clean, artifact-free video motion.

Never invent unseen visual details from a reference image; mark anything missing or hidden as `unknown`. Keep all story and character frames free of burned-in text, corporate logos, brand emblems, or watermarks (reserve channel branding strictly for post-production).

---

## 0. IP & Brand Originality Gate (Priority 1 — Non-Negotiable)

IP and brand safety overrides aesthetic preferences, speed, and credit conservation. Any visually appealing asset that risks copyright or trademark infringement is an automatic **FAIL**.

- **Zero IP, studio, or brand anchors:** Never name, reference, parody, or copy copyrighted franchises, studios, games, anime titles, mascots, creators, or recognizable characters in prompts or character sheets (e.g., never use studio or franchise names—describe visible craft instead).
- **Zero brand marks or lookalike silhouettes:** Ban corporate logos, QR/barcodes, real-world agency/military crests, trademarked footwear/weapon archetypes, or color-coded motifs mirroring a known brand's identity.
- **Mandatory reroll on drift:** If a generated character reads as a derivative, clone, or palette-swap of an existing IP, **REJECT** immediately and rebuild the design DNA (proportions, silhouette, and palette). Never patch IP drift with a quick recolor.
- **Naming & world hygiene:** Use original names, vessels, and faction terms with no trademarked equivalents in target markets.
- **Explicit sign-off:** Every locked character sheet must record `IP-Safety Sign-Off: PASS / FAIL`.

---

## 1. Original Style Modes

Keep the same image model for one character from start to finish so faces, proportions, and colors do not drift. For first-pass characters, keep designs symmetrical when possible so one-sided details do not swap between views.

### Mode A: Original Japanese-Style Anime (2D & 3D)

- **2D anime style prefix (default):** Original Japanese anime character design, hand-drawn 2D look, clean dark linework of even weight, flat cel shading with one crisp shadow tone and a thin rim highlight, unbranded original attire.
- **3D anime swap:** Original Japanese 3D anime character design, stylized cel-shaded 3D or toon-shaded CGI with crisp ink-like edge/rim contours, clean sculpted hair clumps, smooth anime facial planes with subtle subsurface scattering, unbranded original attire.
- **Backdrop and light:** Plain white or light grey seamless backdrop, soft even front-top light, long-lens flat perspective, soft contact shadow.

### Mode B: Original Family-Animation Cartoon (3D & 2D)

Describe visible animation craft instead of naming copyrighted studios.

- **3D feature-film prefix (default):** Original 3D animated family-film character, stylized rounded proportions, smooth sculpted forms, soft skin with gentle subsurface light through ears and cheeks, large glossy eyes with clear catchlights, hair grouped into soft readable clumps, unbranded fabric with visible knit and weave texture.
- **Hand-drawn 2D swap:** Original hand-drawn 2D family-animation character, flowing tapered ink lines, rounded squash-and-stretch shapes, warm flat colors with soft painted shadows, large expressive eyes, no logos or emblems.
- **Backdrop and light:** Plain white or warm off-white seamless backdrop, large soft key light from front and above, soft fill, thin warm rim light, long-lens flat perspective.

---

## 2. Locked Character Sheet

Write one locked character sheet before generating any image or video prompts:

- **IP-safety sign-off:** `PASS / FAIL` (confirm zero franchise/studio/brand references, zero borrowed emblems/uniforms, original naming).
- **Identity phrase:** One short, exact sentence pasted verbatim into every prompt for this character (craft + original visual descriptors only).
- **Name, type, and proportions:** Age/type (human, animal, creature), shape language (circles = friendly, squares = sturdy, triangles = sly), and height in heads (e.g., `7 heads` for anime, `4 heads` for stylized cartoon).
- **Face anchors:** Fixed hairline, jaw, brows, eye shape, iris color, highlight style, and permanent marks (scars, glasses, beard). Never change these across views or expressions.
- **Hair/fur and skin:** Exact length, parting, clump shape, color, and skin tone.
- **Silhouette and outfit (`v1`):** Distinct overall shape, top, bottom, footwear, fabrics, and fastenings—all unbranded. Track damage, dirt, wetness, or gear swaps with version tags (`v1`, `v2`, `v3`).
- **Signature prop and asymmetry:** Original re-engineered tool/item, plus locked prop hand and anatomical left/right side for any asymmetrical gear. Never mirror asymmetrical angles.
- **Palette:** 3 main colors + 1 hero accent color.
- **Posture and allowable changes:** Baseline posture, plus the only elements allowed to vary per scene (rim light bounce, rain wetness, wind lag on hair/cloth, fatigue).

---

## 3. Separated Character Views (7-Part Pack)

Generate each view as its **own separate image** sequentially (do not pack all views into one crowded collage unless running a quick 16:9 concept test). Generate and approve View 1 first (`3` candidates -> pick `1` -> pass IP Gate) before generating Views 2–7.

Prefix Views 2–7 with an explicit identity lock plus the verbatim **Identity phrase**:

> Use the provided character reference. Keep the exact facial identity, face structure, proportions, hairstyle, original unbranded outfit design, colors, asymmetry, linework, shading, and art style from the reference. Strictly no logos, emblems, brand marks, or franchise references.

1. **Full Front View (Anchor, `2:3`):** Standing straight, arms relaxed slightly away from torso, both hands open and visible, feet shoulder-width apart, neutral expression, eyes to camera, full figure from head to footwear with small margins on a plain seamless backdrop.
2. **Full Side Profile View (`2:3`):** Exact 90-degree profile, standing straight, arm relaxed beside hip, feet flat and aligned, clear profile silhouette, identical scale, plain backdrop.
3. **Full Back View (`2:3`):** Direct rear view, head facing away, standing straight, showing back of hair/headgear, rear seams, pack/cape, and shoe heels, identical scale, plain backdrop.
4. **Face Close-Up Portrait (`1:1`):** Head and shoulders facing camera (or slight 3/4), crisp view of eyes, hairline, jaw, permanent marks, headgear, and collar on a plain backdrop.
5. **Signature Prop Callout (`1:1` or `2:3`):** Skip if unarmed. Isolated full orthographic view of the original prop/tool centered on a plain backdrop, matching style with no hands or logos.
6. **Character Stance with Prop (`2:3`):** Full-body ready stance holding the prop in the locked prop hand (or relaxed personality pose if unarmed), plain seamless backdrop.
7. **Dynamic Action Pose (`16:9` or `3:2`):** Full-body movement or story action pose showing trailing hair/cloth/effects, locked prop hand, clean plain backdrop.

### Optional Continuity & Context Batches

- **6-Panel Continuity Deck:** (1) 4-view turnaround with anatomical L/R marked, (2) expression sheet (neutral, recognition, doubt, relief at same focal length), (3) wardrobe flat + worn front/back, (4) top-down environment plan (north, exits, key light, landmarks, action axis), (5) pair framing (Character A screen left looking right, Character B screen right looking left, locked height ratio; generate reactions separately), (6) handoff frame.
- **Acting Range (`1:1`):** Joy, Anger, Sadness, Surprise (attaching approved face close-up + full front).
- **Movement:** Walking (`2:3`), Running (`3:2`), Sitting (`2:3`), Reaching (`4:5`).
- **Lighting & Places (`16:9`):** Morning street, Rainy night, Indoor evening, Dusk silhouette.
- **Delivery Formats:** Avatar (`1:1`), Vertical video start frame (`9:16`, subject in middle two-thirds), Banner (`16:9`, negative space for post-production title), Cutout asset (`2:3`, pure white background).
- **Single-Flaw Edit Prompt (when ~85% right):**
  > Edit the provided base image. Keep composition, camera position, framing, facial identity, IP-free design, and art style unchanged. Only change [ONE THING] so that it [DESCRIBE THE CORRECT FINAL STATE], matching the provided reference.

---

## 4. Video Consistency, Motion & Defect Repairs

Never prompt video generation until the start frame still passes IP originality, identity, framing, hand, contact shadow, lighting, and horizon checks.

### Video Prompt Construction

- **Separate reference from motion:** For image-to-video, focus on physical action and camera path (the start frame defines subject and setting).
- **One visible change per clip:** Never stack competing events; split complex beats into setup, impact, and reaction shots.
- **No conflicting camera cues:** Pick a static baseline plus at most one motivated move. Never mix tripod lock with tracking. Keep focal zoom separate from camera travel (dolly/track).
- **Specify path, speed, and stop:** Name starting framing, movement path, concrete tempo (e.g., `"two steps in one second"`), and ending hold.
- **Reference role clarity:** When supplying multiple references, state explicitly which image controls subject shape and which controls lighting.
- **Secondary motion & acting:** In reaction beats, gaze shifts before the head turns. Delay hair, cloth, capes, and loose props behind primary motion. Block anticipation, contact, overshoot, and settle.

### 12 Common Defect Repairs (Single-Variable Fixes + 2-Strike Rule)

| Defect | Targeted Single-Variable Fix |
| :--- | :--- |
| **Sliding feet** | Static side view; anchor foot contact to floor and retime stride. |
| **Floating props** | Show contact shadows in the approved still; start with grip established and end before release. |
| **Rubbery motion** | Split anticipation, contact, and recovery into shorter focused clips. |
| **Camera wanders** | Specify `"fixed tripod, stable horizon, only fabric moves"` and stabilize against a rigid edge. |
| **Flickering backdrop** | Mask moving subject over a held clean plate; feather edge and check hair at full speed. |
| **Chaotic action** | Split setup, impact, and reaction into separate takes with one actor and one action each. |
| **Lip drift** | Lock final spoken audio first; sync a short frontal take and cover tough syllables with reactions. |
| **Unwanted slow motion** | State concrete tempo; trim idle frames before speeding up in post. |
| **Exposure pumping** | Simplify moving glow sources; keyframe compensating exposure curve. |
| **Unstable horizon** | Track a distant horizontal edge, keyframe roll correction, crop minimally. |
| **Muddy upscale** | Test one native frame at 100% zoom before upscaling the entire clip. |
| **Flat animation** | Delay hair/cloth behind primary motion, add a brief post-impact hold, verify silhouette. |

**2-Strike Rule:** Never re-run an identical failed prompt. Name the single broken variable, change one thing only, and state a pass criterion. After two failed video takes, switch to `Static Locked` (approved still + editor push/pan/crop) or split shorter.

---

## 5. Matching Across Cuts (Handoff Protocol)

Audit every adjacent cut before generating the next shot. Compare all 8 continuity anchors:

1. Exit pose vs. entry pose
2. Gaze direction and eyeline
3. Weight-bearing foot and movement direction
4. Prop state and hand occupancy
5. Outfit version and damage/wetness state
6. Key light direction, shadow side, and color temperature
7. Weather, wind direction, and atmospheric density
8. Action axis (stay on one side; bridge any reversal with a neutral wide or head-on shot)

### Cut-Matching Audit Output Format

```text
Cut ID | Observed mismatch | Severity | Cheapest edit fix | Regeneration fallback
```

- **Match cuts & loops:** Feed the exact last clean frame as the next start reference and match velocity/direction; trim duplicate end frames for seamless loops.
- **Shared color grade:** Match exposure on a neutral surface, match white balance, then apply one shared grade across the sequence last.

---

## 6. Theme & World Bible Lock

Define once per project and reuse across every pass:

- **Palette by act/phase:** Grounded base colors + one disciplined hero accent color + planned tonal shifts.
- **Lighting grammar:** Named consistent setups per scene (window key, neon split, moon wash, rim light, silhouette, low key, overcast).
- **Lens & camera feel:** Consistent lens impression (e.g., 35mm cinematic feel) and motivated camera baseline.
- **Surface & skin texture:** Natural grain and weathered textures; avoid glossy/plastic smoothing in 2D anime.
- **Physics rules:** Honest weight, inertia, gravity, drag, and wind direction; secondary hair/cloth lag behind movement.
- **Continuity props:** Track persistent items by version (`v1` intact -> `v2` damaged -> `v3` repaired); remove destroyed props from all later shots.
