# CHARACTER SYSTEM — original reusable character engine ("Lantern Rig v1")
**Goal:** a parametric, code-drawn 2D character that can be posed, blended, re-skinned per story, and composited into a 3D world. It must deliver every pose in the brief (stand/sit/lie, walk/run, jump/fall, turn/look, grab/release, point/wave, push/pull, lift/carry, climb, talk, react, multi-character interaction) while staying stylistically consistent.

---

## 1. What was observed at the reference (evidence)
- Characters are flat, inked 2D cutouts standing, sitting, leaning, running and falling inside richly shaded worlds: emperor/guards/courtiers in VS1Z_Q-Klt8 t=3.0; prisoner with pickaxe, pop-out, shocked faces in 7dGWuCeZ8Ic 0–6 s; samurai with hat, moustache, goatee, carrying a bomb in R-mWVMM-LAs t=13.0; office workers with sweat drops and tied bodies in 0m6G8pDtzNs t=6.0. (EV-13, EV-26)
- Expressions change within 0.3–0.8 s, mouths flap on quoted lines, brows drive emotion, hands hold props, hats move (VS1Z 10 fps strip; 7dGW 10 fps strip). (EV-35)
- Newer uploads (Nov–Dec) use thinner-outline, flatter cutouts over photographic-looking plates (e9NoHjAXYIY t=7.0, fRiuArwaa5E t=9.0), showing the cutout approach scales across world styles. (EV-14)
- The ricksclips kit implements a comparable engine in `characters/rick.js`: head spline rx=102, ry=95 at head radius 100; outline ring 12×weight; body pill half-width 66, height 225; legs 255; limb width 11.5; 16 FACES; 12 ARM poses with two-pose blend `{a,b,t}`; 16+ hats; outfit painters; options `pose, expr, look, L, R, propL, propR, headTilt, weight, blink, talk, walk, squash`. Read as reference architecture, not copied identity. (EV-31)

## 2. Engine overview

```
CastSpec (outfit, colours, body params, accessories)
        │
        ▼
Rig ──► PoseSolver ──► CanvasDraw (per frame, cached by pose key) ──► CardTexture ──► Billboard in 3D world
        ▲                    │
AnimationState ──────────────┘ (procedural + keyframed parameters)
```

- **Coordinates:** design space 600×1000, origin between the feet at ground (0,0), y down; head radius R=100 units. Drawn to a 600×1000 (or 2× = 1200×2000) canvas; card in the world is 2.25 m tall with feet at card y=975/1000 (design), anchor at feet.
- **Render rule:** cache each unique pose key (rounded to 2 decimals) to a WebP/PNG; only redraw when a parameter changes visibly. Quantise no coarser than 0.02 (kit lesson: 0.1 steps make arm jumps).
- **Lighting rule:** draw with fixed palette + soft shade; do **not** apply scene lights or colour grade to character cards. Optional paper-glow screen blend 0.35–0.40.

## 3. Rig specification

### 3.1 Skeleton (2D, hierarchical)
| Bone | Parent | Design-space pivot | Controls |
|---|---|---|---|
| `root` | — | (0, 0) feet / seat origin in sit | ground position, facing flip, uniform scale, squash |
| `pelvis` | root | (0, −255) | body bob (±12), weight shift (±10 x), lean (−12°…+12°) |
| `spine` | pelvis | (0, −255) | secondary bend (rotation ±8°) driven by inertia |
| `head` | spine | neck ≈ (0, −(255+225+86)) | tilt ±18°, look x −1…+1, look y −0.5…+0.5, nod |
| `jaw/mouth` | head | head centre + (0, +34) | talk 0…1, open amount, smile curve, teeth on/off |
| `browL`, `browR` | head | above eyes (±27, −48) | raise, angle, arch (continuous −1…+1 each) |
| `eyeL`, `eyeR` | head | (±27, −10) | state enum + openness 0…1 + gaze offset |
| `upperArmL/R` | spine | shoulder (±(BW−8), bodyTop+52) | pose enum or target; FK blend to target |
| `foreArmL/R` | upperArm | elbow (auto from IK) | IK 2-bone to hand target |
| `handL/R` | foreArm | wrist | grip 0…1, prop anchor |
| `upperLegL/R` | pelvis | hip (±24, bodyBot−10) | IK or walk phase; foot planted flag |
| `shinL/R` | upperLeg | knee | IK 2-bone to foot target |
| `footL/R` | shin | ankle | rotation, sole contact |

Sizes (units): the ricksclips kit draws at adult BW=66, BH=225, LL=255 (≈3.4 head-heights). **Phase 2 revision for our original style:** final Lantern Rig v1 proportions are **BW=72, BH=150, LL=176, limb width 11.0, hand radius 9.5, shoe 18×8.5, head rx=94 × ry=102, total height 520 units = 2.55 head-heights** (matching VISUAL_STYLE_BIBLE §3); child scale 0.82. Authoritative values live in `research/specs/rig.schema.json` and `src/rig/lantern_rig.py: PROP`. Head spline rx=102, ry=95 (original style: rx=94, ry=102 for taller oval — keep as CastSpec param `headRx`, `headRy`). Outline weight default 1.0 → head ring 12×w, body ring 11×w, limb 11.5×w.

### 3.2 Arms: dual-mode posing
- **Pose library (fast, stylised):** 12 named poses as 3-point curves (shoulder, elbow, hand): `rest, hip, wave, raise, point, hold, offer, staff, chin, mouth, cross, thumb, push, pull, carry`. Each stored as 3 control points relative to shoulder; two poses blend linearly by `t` (`{a:'rest', b:'point', t:0.4}`).
- **IK mode (interaction):** 2-bone analytic IK with stretch clamp 1.15; used for grabbing, pushing, carrying, climbing, pointing at a world target. Convert world target to card space via camera-facing card matrix.
- **Ordering:** arms marked "behind" draw before the body (rest, hip, carry-low); "front" (hold, chin, mouth, cross, push) draw after body and before head props. Occlusion is by layer index, not by depth sort within a card.

### 3.3 Legs and locomotion
- **Standing:** two-segment curves from hip to foot; feet on ground line; optional walk phase `walk ∈ [0,1)` adds sin-based stride: hip swing ±10, foot lift 34·max(0, sin), plus travel distance = t·speed (kit `walk(f,f0,speed=1.1,stride=0.8)` → phase = (t·speed/(2·stride)) mod 1). **Foot-plant lock:** while a foot is in stance phase, its x is computed from world travel, not from the sine wave, to prevent sliding.
- **Sitting:** root origin at seat; thighs forward, shins down, feet on floor; optional leg swing ±8°; supports chair/bench/throne.
- **Lying:** root rotated ±90° (prop on ground or bed); head/torso follow; used for falls, sleep, dead-pose comedy.
- **Running:** phase frequency ×1.8, stride 1.15×, forward lean 10–14°, arms alternate with opposite leg, bob 2× per cycle; card translates along the path; dust puffs on contact frames.
- **Jump/fall:** root ballistic arc (see PHYSICS_SYSTEM.md); legs tuck on rise, extend on fall; arms raise; squash on take-off (q=+0.12) and landing (q=−0.18 → 0 with spring).

### 3.4 Head and face
- **Expressions (16):** `neutral, warm, beam, grin, smirk, sly, bored, sleepy, stern, angry, shock, nervous, think, laugh, wink, determined`. Each maps to: brows L/R [innerDy, outerDy, arch], eye state L/R, mouth shape, optional sweat/tear/blush flag.
- **Eye states:** `ring` (calm/neutral, small dark iris ring), `wide` (shock), `dash` (blink/calm), `crescent` (laugh/smile), `half` (suspicion/anger), `side` (gaze shift drawer), `squint`, `tear`.
- **Mouth shapes:** `rest, tiny, smile, smirk, frown, tinyfrown, o, open, grin, squiggle, grit, wobble`.
- **Talk system:** `talk` continuous 0…1 from audio envelope + viseme class per phoneme (AA, EE, OO, MBP-closed, FV, rest). Drive at 30 fps: frame-level RMS of the voice stem → openness; map phoneme at word time to jaw width/roundness; close on bilabials. Quoted dialogue lines always get full mouth-flap + gesture on the speaker and a reaction expression on the listener.
- **Blink:** 4-frame lid every 0.5–2.3 s, deterministic per seed; never blink on emphasis words.
- **Look:** `look ∈ [−1,1]` slides pupils 8 units; `lookY` moves lids; head tilt ±18°.
- **Expression timing:** change on meaning change (average every 0.5–0.8 s per reference observation), hold through a phrase, snap in 2 frames (66 ms); brows lead eyes by 1 frame, mouth follows by 1–2 frames; add a 2–3 frame micro-hold on the target expression for readability at phone size.

### 3.5 Accessories and clothing attachment
- **Hats/hair/glasses/beards:** anchored to `head` bone with a per-item fit offset (dy, scaleX); drawn after face but before front-hand props; they inherit head tilt/nod. Hats never float: they intersect the crown spline.
- **Clothing:** painted into the body clip path with per-outfit functions: tee, shirt/tie, suit, robe, uniform, coat, dress, apron, armour; parameters: top colour, pants, shoes, trim, tie, shirt, buttons, pockets, print (one motif), stitch lines. Each outfit draws collar/cuffs/hem so the silhouette reads as clothing, not a coloured blob.
- **Held props:** attach at hand anchor with a `grip` transform (position + rotation); when `grip=1` the hand ellipse overlays the prop handle so contact reads. For two-handed props, drive the second hand by IK to the prop's second anchor.
- **Cast consistency:** every character is a `CastSpec` JSON; a project keeps a roster; a character never changes outline weight, palette or head ratio mid-video. Design sheets are rendered from the same engine before any scene is built.

## 4. Required action coverage (state → rig mapping)

| Action | Rig mechanism | Key parameters |
|---|---|---|
| Stand / idle | pose `stand`, breathing bob 0.006, sway, weight shift, blink, eye darts | `bob, sway, headTilt, blink, look` |
| Sit | `pose=sit`, origin at seat, legs forward, leg swing | `seat, swing, lean` |
| Lie | root rotation ±90°, pose `lie`, limbs relaxed or flailing | `lieAngle, flail` |
| Walk | locomotion cycle + path travel, foot-plant lock | `speed 0.8–1.4 m/s, stride, phase` |
| Run | faster cycle, forward lean, arm pump | `speed 2–3.2 m/s, lean` |
| Jump / fall | ballistic root, tuck/extend legs, squash/stretch | `v0, g, tuck, squash` |
| Turn / look | `flip` or interpolate facing, `lookX/Y`, head rotate first then body | `facing, lookX, lookY, headTilt` |
| Grab / release | IK hand to prop anchor; grip 0→1; prop parent switches world→hand | `handTarget, grip` |
| Point / wave | arm pose `point`/`wave` + small wrist oscillation | `armPose, t, wristAngle` |
| Push / pull | IK both hands to object; lean into it; legs staggered; object moves on contact | `lean ±14°, handTarget, force` |
| Lift / carry | two-hand IK + pelvis bob; prop follows hand anchor; carry pose | `carryWeight, handL, handR` |
| Climb | alternating IK hands/feet to rung targets; body bob | `rungL, rungR, phase` |
| Talk | jaw visemes + talk envelope + gesture on stressed words | `talk, viseme, gesture` |
| Emotional reaction | expression swap + brow/eye + body recoil/lean + optional FX (sweat, shock rings) | `expr, recoil, fx` |
| Multi-character interaction | world-space targets: each actor exposes hand/anchor/head world points; IK resolves to them; facing solved from target | `targetActor, targetBone, offset` |

## 5. Character generation for original casts
`CastSpec` fields: `id, name, role, scale (0.78–1.05), headRx, headRy, skin (paper tones only), outlineWeight, hair {style,color}, hat {type,color,band,feather}, eyes {iris}, brows {thickness, tilt}, outfit {type, top, pants, shoes, trim, tie, shirt, print}, accessories [glasses, beard, moustache, goatee, apron, satchel, earCup, eyePatch], paletteFamily, silhouetteTag`.
Rules: new cast per video; 2–5 principal characters + up to 3 extra types cloned for crowds; each principal has one unmistakable silhouette cue (hat, apron, ear-cup, scarf) and one accent colour; skin stays paper-white (avoid real-world skin-tone encoding of characters); never reuse a previous video's cast.

## 6. Implementation recommendations
1. Port the canvas drawing to a standalone module (`cast/rig.ts`) that works in browser and in Node (node-canvas) for offline card baking.
2. Bake pose cards during shot planning; pass per-frame `{actorId, cardKey, x, y, z, scale, facing, flip}` to the renderer.
3. Keep card size 600×1000 at 2× supersample; export WebP with alpha.
4. Provide `blinkAt(f, seed)`, `idle(f, seed)`, `walk(f, f0, speed, stride)` utilities; keep all randomness seeded per actor.
5. Validate with a "pose sheet" render (all 16 expressions × key arm poses) and an "action reel" (each required action, 1.5 s) reviewed by eye before any video.
6. QA: foot contact scan (lowest shoe pixel vs ground line ±2 px across contact frames), hand-prop distance scan, face-tint scan (card pixels must equal palette), outline-width check at 50% scale.

## 7. Audit addendum — construction options evaluated & engine terminology (2026-12-15)
| Construction option | Evaluated | Decision |
|---|---|---|
| **Procedural vector drawing** (canvas/vector paths from code) | matches reference look; fully deterministic; code-versioned | **CHOSEN** — `src/rig/lantern_rig.py` (Pillow vector drawing; same geometry port-able to canvas) |
| Sprite sheets / hand-drawn frame sheets | possible but inflexible for 16 expressions × poses × casts; large assets | rejected |
| 2D skeletal animation / bone rigs (Spine/DragonBones-class) | viable but heavier tooling; our parametric rig gives equivalent control | not used (our "bones" are parametric anchor points, not weighted meshes) |
| 3D rigs / 3D characters | reference characters read as flat cutouts | rejected (billboard/cutout cards chosen) |
| Billboard / cutout characters in a 3D world | observed look; renderer-agnostic card contract | **CHOSEN** |
- **Bones and joints:** the `rig.schema.json` bones (root, pelvis, spine, head, jaw, brows, eyes, arms, hands, legs, feet) are anchor points with pivots; **FK** (forward kinematics) drives named arm poses and blend curves; **inverse kinematics** (analytic 2-bone IK) solves hands to world targets (grab/push/lift/climb/interaction) and feet to the ground/gait targets.
- **Character rotation** (`flip`/`rotate`/`lean`/`headTilt`), **character scaling** (`scale`, plus `squash` stretch), **pose interpolation** (arm pose blend `{a,b,t}`, two-decimal pose keys for card caching), **layer ordering & occlusion** (back hair → body → back arms → head → face → hat → front arms), **clothing and accessory attachment** (painted into the body clip; hats/hair anchored to the head crown; held props attached at the hand anchor with grip), **character consistency** (CastSpec JSON validated against schema; cache salted by RIG_VERSION).
