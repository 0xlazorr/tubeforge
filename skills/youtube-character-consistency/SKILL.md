---
name: youtube-character-consistency
description: Generate original, IP-safe Japanese-style 2D/3D anime and family-animation characters with Locked Character Sheets, 7 separated character reference views, 6-panel continuity decks, prompt-kit batches, and single-flaw edit prompts. Always enforces the Priority 1 IP & Brand Originality Gate. Use when designing characters for YouTube animation/storytelling, building turnarounds, or fixing face/wardrobe/asymmetry drift.
---

# YouTube Character Consistency & IP Originality

Design original Japanese-style 2D/3D anime and family-animation characters for YouTube storylines with separated reference views, strict visual consistency, and **Priority 1 IP & brand-violation prevention**.

Never invent unseen visual details from a reference image; mark anything missing or hidden as `unknown`. Never include burned-in text, corporate logos, brand emblems, or watermarks in character frames.

For verbatim prompt templates, acting/movement/environment batches, and generic filled examples, load [references/character-prompt-kit.md](references/character-prompt-kit.md).

## When to Use

- Designing original animated characters (2D/3D Japanese-style anime or 3D/2D family-animation cartoon) for YouTube storytelling.
- Creating separated reference views (front, side, back, face close-up, signature prop, stance, action pose) or a 6-panel continuity deck.
- Auditing generated character stills for drift, extra fingers, lighting mismatch, or copyright/lookalike risk.

## 0. [CRITICAL PRIORITY] IP & Brand Originality Gate (Non-Negotiable)

IP and brand safety overrides aesthetic preferences, speed, and credit conservation. A visually appealing character that risks copyright or trademark infringement is an automatic **FAIL**.

- **Zero IP, studio, or brand anchors:** Never name, reference, parody, or copy copyrighted franchises, studios, games, anime titles, mascots, creators, or recognizable characters in prompts or character sheets. Describe visible animation craft instead.
- **Zero brand marks or lookalike silhouettes:** Ban corporate logos, QR/barcodes, real-world agency/military crests, trademarked footwear/weapon archetypes, or color-coded motifs mirroring a known brand's identity.
- **Mandatory reroll on drift:** If a generated character reads as a derivative, clone, or palette-swap of an existing IP, **REJECT** immediately and rebuild the design DNA (proportions, silhouette, and palette). Never patch IP drift with a quick recolor.
- **Naming & world hygiene:** Use original names, vessels, and faction terms with no trademarked equivalents in target markets.
- **Explicit sign-off:** Every Locked Character Sheet must record `IP-Safety Sign-Off: PASS / FAIL`.

## 1. Original Style Modes

Keep the same image model for one character from start to finish so faces, proportions, and colors do not drift. Keep first-pass designs symmetrical when possible so one-sided details do not swap between views.

### Mode A: Original Japanese-Style Anime (2D & 3D)

- **2D anime style prefix (default):** Original Japanese anime character design, hand-drawn 2D look, clean dark linework of even weight, flat cel shading with one crisp shadow tone and a thin rim highlight, unbranded original attire.
- **3D anime swap:** Original Japanese 3D anime character design, stylized cel-shaded 3D or toon-shaded CGI with crisp ink-like edge/rim contours, clean sculpted hair clumps, smooth anime facial planes with subtle subsurface scattering, unbranded original attire.
- **Backdrop and light:** Plain white or light grey seamless backdrop, soft even front-top light, long-lens flat perspective, soft contact shadow.

### Mode B: Original Family-Animation Cartoon (3D & 2D)

Describe visible animation craft instead of naming copyrighted studios.

- **3D feature-film prefix (default):** Original 3D animated family-film character, stylized rounded proportions, smooth sculpted forms, soft skin with gentle light passing through ears and cheeks, large glossy eyes with clear catchlights, hair grouped into soft readable clumps, unbranded fabric with visible knit and weave texture.
- **Hand-drawn 2D swap:** Original hand-drawn 2D family-animation character, flowing tapered ink lines, rounded squash-and-stretch shapes, warm flat colors with soft painted shadows, large expressive eyes, no logos or emblems.
- **Backdrop and light:** Plain white or warm off-white seamless backdrop, large soft key light from front and above, soft fill, thin warm rim light, long-lens flat perspective.

## 2. Locked Character Sheet

Write one Locked Character Sheet before generating any image prompts (mark unseen details from user references as `unknown`):

- **IP-safety sign-off:** `PASS / FAIL` (zero franchise/studio/brand references, zero borrowed emblems/uniforms, original naming).
- **Identity phrase:** One short, exact sentence pasted verbatim into every prompt for this character (craft + original visual descriptors only).
- **Name, type, and proportions:** Age/type (human, animal, creature), shape language (circles = friendly, squares = sturdy, triangles = sly), and height in heads (e.g., `7 heads` for anime, `4 heads` for stylized cartoon).
- **Face anchors:** Fixed hairline, jaw, brows, eye shape, iris color, highlight style, and permanent marks (scars, glasses, beard). Never change these across views or expressions.
- **Hair/fur and skin:** Exact length, parting, clump shape, color, and skin tone.
- **Silhouette and outfit (`v1`):** Distinct overall shape, top, bottom, footwear, fabrics, and fastenings—all unbranded. Track wear, damage, dirt, wetness, or gear swaps with version tags (`v1`, `v2`, `v3`).
- **Signature prop and asymmetry:** Original re-engineered tool/item, plus locked prop hand and anatomical left/right side for any asymmetrical gear. Never mirror asymmetrical angles.
- **Palette:** 3 main colors + 1 hero accent color (verified not to mimic an iconic franchise combo).
- **Posture and allowable changes:** Baseline posture, plus the only elements allowed to vary per scene (rim light bounce, rain wetness, wind lag on hair/cloth, fatigue).

## 3. Separated Character Views (7-Part Pack)

Generate each view as its **own separate image** sequentially rather than one crowded collage (only offer a combined 16:9 turnaround for quick concept tests). Approve View 1 Anchor first (`3` candidates -> pick `1` -> pass IP Gate) before generating Views 2–7.

Start Views 2–7 with this identity lock plus the verbatim **Identity phrase**:

> Use the provided character reference. Keep the exact facial identity, face structure, proportions, hairstyle, original unbranded outfit design, colors, asymmetry, linework, shading, and art style from the reference. Strictly no logos, emblems, brand marks, or franchise references.

1. **Full Front View (Anchor, `2:3`):** Standing straight, arms relaxed slightly away from torso, both hands open and visible, feet shoulder-width apart, neutral expression, eyes to camera, full figure from head to footwear with small margins on a plain seamless backdrop.
2. **Full Side Profile View (`2:3`):** Exact 90-degree profile, standing straight, arm relaxed beside hip, feet flat and aligned, clear profile silhouette, identical scale, plain backdrop.
3. **Full Back View (`2:3`):** Direct rear view, head facing away, standing straight, showing back of hair/headgear, rear seams, pack/cape, and shoe heels, identical scale, plain backdrop.
4. **Face Close-Up Portrait (`1:1`):** Head and shoulders facing camera (or slight 3/4 angle), crisp view of eyes, hairline, jaw, permanent marks, headgear, and collar on a plain backdrop.
5. **Signature Prop Callout (`1:1` or `2:3`):** Skip if unarmed. Isolated full orthographic view of the original prop/item centered on a plain backdrop, matching style with no hands or logos.
6. **Character Stance with Prop (`2:3`):** Full-body ready stance holding the signature prop in the locked prop hand (or relaxed personality pose if unarmed), plain seamless backdrop.
7. **Dynamic Action Pose (`16:9` or `3:2`):** Full-body movement or story action pose with trailing hair/cloth/effects, locked prop hand, clean plain backdrop.

### Optional 6-Panel Continuity Deck

1. 4-view turnaround (front, 3/4, profile, rear, neutral light, anatomical L/R marked)
2. Expression sheet (neutral, recognition, doubt, relief at identical focal length)
3. Wardrobe flat + worn front/back (shoes, closures, swatches, prop hand)
4. Top-down environment plan (north, exits, key light, landmarks, action axis)
5. Pair framing (Character A screen left looking right, Character B screen right looking left, locked height ratio; generate reaction shots separately)
6. Handoff frame (exit pose, gaze, weight-bearing foot, prop hand, weather, screen direction, light)

## 4. Consistency Audit & Single-Flaw Fixes

Audit every generated still against the approved anchor: **IP/brand lookalike check**, face anchors, eye color, hair parting, silhouette, garment seams, palette, hands/fingers, and left/right prop side.

- **Single-flaw edit (when `>= 85%` right):**
  > Edit the provided base image. Keep composition, camera position, framing, facial identity, IP-free design, and art style unchanged. Only change [ONE THING] so that it [DESCRIBE THE CORRECT FINAL STATE], matching the provided reference.
- **IP / lookalike drift:** Immediately reject and regenerate from a revised Locked Character Sheet with altered proportions and palette.
- **Face drift:** Anchor from approved front + close-up portraits; keep hairline and jaw locked.
- **Wardrobe drift:** Repeat exact garments, colors, and closures; strip any accidental badges or logos.
- **Extra fingers:** Use relaxed open hands in turnarounds and clean grips in prop stances.
- **Overly glossy skin (2D anime):** Use soft even or broad side light and flat cel shading; avoid glossy smoothing.
- **Overly plastic shading (3D anime):** Preserve toon/cel rim separation and fabric weave/edge clarity.
- **2-Strike Rule:** Never re-run an identical failed prompt twice; change exactly one variable with a stated pass criterion.
