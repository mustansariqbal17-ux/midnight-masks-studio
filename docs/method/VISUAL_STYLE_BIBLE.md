# VISUAL STYLE BIBLE — ORIGINAL SPEC ("Lantern & Ink")
**Purpose:** define an original, measurable visual system that achieves the observed production standard of the reference channel without reproducing its identifiable characters, branding, stories or assets. The reference is used only to derive general techniques and quality thresholds.
**Status:** locked design intent for future original videos. Not a copy of Ricks Clips; differences are deliberate and listed in §8.

---

## 1. The look in one paragraph
A **paper-cutout cast acting inside a living, inked miniature world**. Characters are flat, hand-drawn-feeling vector puppets with off-white faces, warm graphite outlines and simple clothes, lit as if printed on paper (never tinted by scene lights). Worlds are soft-shaded, detailed dioramas — stone, wood, brass, fabric, foliage — with visible ink contours, atmospheric depth, drifting haze and small moving life. The camera flies continuously; captions tick word by word; the palette is bright, warm-neutral and legible at phone size.

## 2. Reference measurements this spec must match (E3, n=25)
| Dimension | Measured reference median (range) | Original target |
|---|---|---|
| Frame brightness (HSV V) | 0.57 (0.33–0.72) | 0.55–0.65 typical; 0.35–0.45 for night, never below 0.30 |
| Saturation | 0.45 (0.28–0.65) | 0.40–0.50 typical; 0.55+ only for stylised night/fire |
| Contrast (luma SD) | 0.19 (0.15–0.24) | 0.17–0.22 |
| Colourfulness (Hasler) | 63.3 (39.2–90.0) | 55–80 |
| Warm/cool bias (R−B) | +0.03 mean, SD 0.13 | neutral overall; per-scene bias, never a global orange grade |
| Hue families (strict definition) | 1.64 (1.07–2.12) | ≥2 by our strict metric, 4+ by a permissive read |
| Edge density (Canny) | 0.05 (0.03–0.09) | 0.04–0.07 |
| Flashes/video | 0 (0–4) | 0–1, only for literal light |
| Caption centre y | 1296/1920 (1236–1344) | 1250–1310 |
| White character heads/frame | 2.13 (0.92–5.34) | 1.8–3.0 |
| Zero-character frames | 24.3% (6.5–49.4) | 15–25% |
| 3+ character frames | 35.8% (3.8–74.0) | 25–40% |
| Head width, close shot | p50 16% of frame width; p90 39% | 12–22% typical; ≤45% even in close-ups |

## 3. Character visual language (original)
- **Head:** tall soft-oval, slightly **taller than wide** (reference is wider than tall) — this one proportion change is a deliberate identity separator. No nose. Base `#F7F3EA` (warm paper white), fixed shade `#DCD3C6`.
- **Outline:** warm graphite `#3A2E2A`, 10–12 units at head radius 100 (**~5% of head width**), slight taper toward the crown, heavier at the jaw; no pure black.
- **Eyes:** almond outline with a small dark iris ring and no pupil dot at rest; alternate states: soft dash (calm/blink), crescent (laugh), hollow ring (shock), half-lid (suspicion). Iris color is a per-cast accent (amber, slate, moss).
- **Brows:** thick, expressive, always visible; shape carries 60% of the emotion.
- **Mouth:** small open oval or a wide asymmetrical curve; visible tooth row only on big grins; no permanent D-grin.
- **Body:** rounded trapezoid/pill, narrower shoulders than hips, 2.2–2.6 head-heights tall; painted clothes with visible seams, pockets, cuffs, collar, buttons; no texture noise on faces.
- **Limbs:** tapered strokes, 11–13 units, dark warm brown; oval hands; flat oval shoes. Child variant: 0.78 scale, shorter legs.
- **Hats/hair/beards:** sit on the crown; brows always show; beards start below the mouth; moustache under the nose line (not in the mouth).
- **Props held:** attach at a hand anchor; 3–5 px gap never allowed (hand overlaps prop outline).
- **Faces are unlit:** composite cards with a fixed paper shade; scene lights/grades never touch the face. Optional 35–40% screen-blend face glow for separation.

### Palette (original, 5 families per video)
| Role | Hex | Use |
|---|---|---|
| Paper | #F7F3EA | faces, captions, highlights |
| Graphite | #3A2E2A | outlines, text outline, shoes |
| Copper | #C97B4A | metal, warm accents, key props |
| Teal | #2E6F73 | cloth, machinery, cool accents |
| Mustard | #D9A93B | signage, light, gold |
| Moss | #6F8A4E | foliage, cloth, environment |
| Ink blue | #24364B | night skies, shadows, uniforms |
| Coral | #D95F5F | danger, comedy accents |
Use **≥4 families per frame**, one dominant + two supporting + one accent; keep faces paper-white and never tint the whole frame.

## 4. Shape language
- Characters: circles and soft ovals; no sharp corners; limbs are strokes, not capsules.
- Props: chunky, readable silhouettes, bevelled edges; exaggerated scale for story objects (a key the size of a hand, a coin the size of an eye).
- Sets: architecture uses rectangles with arched openings, mouldings, beams, planks; silhouettes must read at 1/10 scale.
- Negative space: keep the subject within the central 60% of the 9:16 frame; foreground occlusion may enter from the bottom/sides.

## 5. Line and edge treatment
- World: **inverted-hull ink outline** 1.5–2.5 px at 1080-wide for midground, thinner with distance; outline colour mixed toward fog at depth (never pure black far away).
- Characters: hand-drawn style outline with slight width variation (2.5–6 px at final scale), round caps/joins.
- Do not outline particles, water, smoke or glow; their edges come from alpha and bloom.
- Line density: edge density target 0.04–0.07; avoid "wireframe noise" on distant detail (fade to fog).

## 6. Shading and texture
- Toon ramp with 2–3 bands + soft terminator; ambient occlusion in creases; no specular hotspots on faces.
- World textures: procedural/painted paper-grain, wood grain, stone mottling, fabric weave; 512–1024 px tiles, triplanar or UV-scaled to avoid stretching.
- Character clothes: flat fill + one shadow band + stitched details; no photographic texture.
- Glow/bloom: highlight-only, threshold ~1.0, strength 0.15–0.35; avoid full-frame haze.
- Depth of field: strong (focal plane on the acting subject); foreground/background blur ratio proxy (sharpness top vs mid) observed ~0.01–0.05; target visible separation without smearing captions.

## 7. Composition rules
1. **Scale alternation:** macro prop → wide → face. Never two medium shots in a row.
2. **One idea per composition:** a single named subject or action; extras react around it.
3. **Foreground / midground / background:** all three populated; foreground has a moving or occluding element for parallax.
4. **Look room:** 9:16 is narrow — keep two-shots within ±0.5–0.7 m of the look target; avoid over-zoom; never crop a face at the eyes.
5. **No body-part-only or empty-set frames** except a named prop macro inside a move that returns to a character.
6. **In-world typography:** 2–6 signs/labels per video carrying a fact or joke; text auto-fits its board; period-appropriate lettering; no lorem ipsum.
7. **Visual hierarchy:** face > acting hands > hero prop > environment focal light > background detail.

## 8. Deliberate differences from the reference (identity separation)
- Taller-than-wide head vs reference wider-than-tall; almond iris eyes vs reference dot/hollow eyes; asymmetrical small mouth vs reference D-grin; graphite-brown outline vs near-black brown; paper-white warm base vs pure white; original cast silhouettes, clothes, hats and props; original set architecture (lighthouse/workshop/coastal town), not the reference's historical-court/palace vocabulary; original caption font and accent colour; no reference logos, names or thumbnails.
- Stories, scripts, names and narration are always original. The reference's characters are never traced, re-coloured or re-used.

## 9. Measurable acceptance ranges for a new video
- 1080×1920, 30 fps, H.264/AV1-friendly master; safe margins 5% sides, 8% top, 12% bottom (UI).
- Brightness 0.55–0.65; saturation 0.40–0.50; contrast 0.17–0.22; colourfulness 55–80; warmth within ±0.10 of neutral per scene.
- ≥2 hue families (strict) and 4+ colour families present across a 5 s window.
- Character heads white/paper in all lighting; zero tinted faces.
- Edge density 0.04–0.07; no aliasing shimmer on outlines at 50% scale.
- 12–22% of frame width for a head in normal shots; ≤45% in close-ups.
- 0 empty sets; ≤25% prop-only frames; 3+ characters in 25–40% of frames.
- Captions at 1250–1310/1920, 1–2 words, 90–105 px, 8–10 px outline, no overlap with faces or key props.

## 10. Style QA checklist
- [ ] Faces paper-white in every light (sample 5 random frames per minute).
- [ ] ≥4 palette families visible in every 5 s window; no global orange/teal grade.
- [ ] Outlines: characters 2.5–6 px, world 1.5–2.5 px midground, fog-faded distance.
- [ ] At least one alive element (animal, weather, flame, clock, crowd) in every shot.
- [ ] In-world signage 2–6 per video, legible at phone size.
- [ ] No AI-garbled text, no impossible geometry, no brand logos or real trademarks.
- [ ] Contrast readable in greyscale; captions legible on the busiest frame.
- [ ] Every frame has a subject; no empty establishing shots.

## 11. Audit addendum — rendering method, line irregularity & terminology (2026-12-15)
- **Rendering method:** 2.5D hybrid. Characters are **2D vector-style cutouts** (procedural vector drawing — canvas/vector paths drawn from code, no sprite sheets, no 2D skeletal bone rigs, no 3D rigs) billboarded/composited over **3D-rendered or richly illustrated sets**; the finished picture reads as flat hand-drawn illustration inside a dimensional world.
- **Cartoon illustration techniques & level of stylization:** high stylization — chibi proportions (2.55 head-heights), oversized heads, simple bean bodies with painted **clothing construction** (collars, lapels, buttons, pockets, trims, hems), exaggerated brows/eyes, simplified shape language (circles/ovals/strokes), no noses, no procedural noise.
- **Line irregularity:** outlines are brush-like, not mechanical — width varies ±15–22% around the ring (`brush_ring vary=0.22`), heavier at the lower edge, with round joins/caps and a slight hand-drawn wobble (≤1.5 design units); world ink lines vary 1.5–2.5 px with depth fog.
- **Composition balance:** single focal subject in the central 60% of the 9:16 frame, asymmetric pose/tilt for appeal, foreground occlusion balancing the lower third, headline prop on a third, empty space reserved for captions at 62–72% height.
- **Head/body geometry, limb thickness and proportions, outline thickness/colour, shape language:** §2–§5 table (head rx94 × ry102, outline ≈ 5% of head width, warm graphite #3A2E2A, limbs 11 units, shoes 18×8.5).
