# CHARACTER ANIMATION LIBRARY — acting, motion states and timing

**Principle from the reference:** believable performance is *meaning-driven*, not procedural noise. In 10 fps strips, the courtier raises the ball on "put a", the dragon mouth fills the frame on "bronze ball in", the speaker's eyes narrow then widen on "if this ever falls out, run." (VS1Z_Q-Klt8 0.0–5.4 s). The prisoner's pickaxe swings on "dug a tunnel", then his body disappears into the hole on "yet" into a cutaway cross-section (7dGWuCeZ8Ic 0.0–2.6 s). Motion is flat around word onsets on average — no beat-bouncing per syllable; the *actions* align with *meaning* (EV-35, kit docs/07).

---

## 1. Animation primitives (curves)

| Name | Formula | Use |
|---|---|---|
| `linear` | t | steady drift |
| `smooth` (smootherstep) | 6t⁵−15t⁴+10t³ | glides, camera holds |
| `easeOut` (cubic) | 1−(1−t)³ | fast-in, soft-land burst moves; most camera arrivals |
| `easeIn` | t³ | anticipation lifts, drops |
| `back(s=1.7)` | overshoot then settle | pops, arrivals, hat pops |
| `anticip(s=0.12)` | 25% wind-up then go | swings, throws, jumps |
| `spring(freq=3,damp=5)` | 1−e^(−damp·t)·cos(2π·freq·t) | landing wobble, squash recovery, loose accessories |
| `hold` | 0 | emphasis frames (1–3 frames) |

All parameters are continuous; quantise no coarser than 0.02. Times in seconds unless `f` = frame number at 30 fps.

## 2. Core motion library (state definitions)

Each state below is a named generator returning per-frame rig parameters. Blend between states over `blendFrames` (default 4–6) with `easeOut`.

### 2.1 Locomotion
| State | Inputs | Outputs / behaviour |
|---|---|---|
| `idle` | seed, intensity 0–1 | breathing bob 0.006·sin(0.11 f + φ), tilt ±1.2°, head tilt ±1.5°, blink every 0.5–2.3 s, eye dart every 1.2–3 s, occasional weight shift; never zero |
| `idle_wait` | seed | idle + foot tap or prop fiddle every 1.5–2.5 s |
| `walk` | f0, speed 0.8–1.4 m/s, stride 0.7–0.9 m | phase = ((t·speed)/(2·stride)) mod 1; leg swing ±10 units, lift 34·max(0,sin), arm counter-swing ±8; foot-plant lock; body bob 2/cycle |
| `run` | f0, speed 2–3.2 m/s | cycle 1.8×, stride 1.15×, lean 10–14°, arm pump, dust puffs on contacts |
| `jump` | v0 (≈4.5 m/s), g (9.8 or cartoon 12) | tuck at apex, extend falling, squash takeoff +0.12, landing −0.18→spring |
| `fall` | fromHeight, tumble | limbs flail at 2–3 Hz, root rotates if `tumble`, wind lines/FX optional |
| `land` | impactSpeed | squash, dust ring, settle 0.25 s |
| `turn` | dir ±1, dur 0.25 s | flip via scaleX 1→0→−1 with 1-frame smear; head leads by 2 frames |
| `sit` | swing 0–1 | seated pose, optional leg swing ±8° |
| `lie` | angle | root rotation ±90°, limb relax |
| `climb` | rungs[], rate 0.6 s/rung | alternate hand/foot IK, body bob, look up |

### 2.2 Upper-body acting
| State | Inputs | Outputs |
|---|---|---|
| `gesture` | poseA, poseB, t, target? | blend arm poses or IK to a world target |
| `point_at` | worldTarget | arm `point`, look at target, head tilt 6° |
| `wave` | cycles, speed | arm `wave` + wrist oscillation ±12°, 2–3 cycles over 0.6–0.9 s |
| `grab` | propAnchor | hand IK, grip 0→1 over 4 frames, fingers implied by hand ellipse overlap |
| `release` | — | grip 1→0, hand opens, prop switches to physics/owner |
| `push` | object, effort 0–1 | both hands IK to object, lean 10–16°, staggered stance, 0.3 s effort pulse |
| `pull` | object, effort | lean back −12°, hands IK, steps back 0.2 m per pull |
| `lift` | object, weight | pelvis bob −12, two-hand IK, knees bend via leg IK; carry adds sway |
| `carry` | object, speed | held in front/side; bob synced to walk |
| `talk` | wordTimes[], visemes[], envelope[], gestureOnStress | jaw visemes at 30 fps, brow accents on stressed words, one hand gesture per 1–2 s |
| `react` | emotion, strength | 6–12 frame onset: recoil/lean, brow+eye change, optional take/ squash, hold 0.4–0.8 s, settle |
| `laugh` | intensity | `laugh` face, shoulder bob 4–6 Hz, head back 10–14°, tears optional |
| `shock` | intensity | eyes `wide`, brows up, mouth `o`, recoil −10°, arms out, shock rings 3D FX |
| `double_take` | delay 0.4–0.8 s | look away → snap back with head jitter 3 frames |
| `think` | — | eyes up-side, one brow up, hand to chin |
| `sneak` | path | crouched walk, exaggerated high steps, head scanning |
| `fall_over` | dir | root rotates to lie over 0.3 s with anticip, limbs flop, dust puff |
| `peek` | coverPoint | lean from behind cover, head only, eyes dart, retreat |

### 2.3 Timing templates (seconds @30 fps)
| Event | Duration | Curve |
|---|---|---|
| Reaction onset | 0.20–0.40 | easeOut into pose, 1–2 frame hold |
| Expression change | 0.07–0.13 | snap 2–3 frames, hold 0.4–0.8 |
| Blink | 0.13 (4 frames) | 1 down, 1 hold, 2 up |
| Arm gesture | 0.35–0.70 | anticip 25% → easeOut → settle |
| Walk cycle | 0.9–1.2 | sinusoidal, planted |
| Jump takeoff→apex | 0.35–0.5 | ballistic |
| Anticipation | 0.15–0.30 | opposite direction 10–20% of travel |
| Follow-through | 0.20–0.50 | spring settle |
| Hat/prop jiggle | after parent stops | spring freq 3–5, damp 4–6 |

## 3. The 12 animation principles applied to cutout rigs
1. **Anticipation:** small opposite move before every big one (raise ball: dip hand 6 units for 3 frames; jump: squash; strike: wind-up via `anticip`).
2. **Squash & stretch:** root scale (1+q, 1−q), q ∈ [−0.18, +0.14], around feet (kit `rick()` pattern); never on faces during calm dialogue.
3. **Follow-through & overlap:** head/hat/brows lag the body by 1–3 frames; `headTilt` target offset −20% of lean; held props rotate 2–3° after the hand stops.
4. **Timing & spacing:** slow-in/slow-out on movement; hold the *pose* 2–4 frames at the extreme for phone readability; big actions in 8–14 frames, not 3.
5. **Arcs:** hand and foot targets interpolate along quadratic arcs (raise, throw, swing) not straight lines.
6. **Secondary action:** idle breathing, blinks, cloth-cap wobble, a fiddling hand on the non-acting arm (but never random bouncing).
7. **Exaggeration:** 1.3–1.6× real amplitude on brows, eyes, mouth; reaction recoil 10–14° at shoulders; "take" (double-take).
8. **Solid drawing:** keep limbs readable against each other; avoid arm crossing the face unless the pose is `chin/mouth`.
9. **Appeal:** asymmetric poses, tilted head, eyes leading the action.
10. **Staging:** face the camera three-quarter; when two characters interact, tilt both toward each other and keep both faces visible in the 9:16 frame.
11. **Straight-ahead vs pose-to-pose:** pose-to-pose for acting beats; straight-ahead only for cycles (walk, run, flailing fall).
12. **Weight:** see PHYSICS_SYSTEM.md; heavy things move slowly with strong anticipation and deep squash, light things fast with overshoot.

## 4. Semantic synchronisation (the core rule)
**Shot list = word list.** Each clause gets:
- `action`: one story action drawn from the library (verb-matched to the narration);
- `camera`: one camera move (see CAMERA_AND_CINEMATOGRAPHY.md);
- `expression`: target expression(s) with change times;
- `sfx`: 0–2 cues;
- `fx`: optional 3D FX preset.

**Worked examples from the reference (observed):**
| Narration | Visual action | Camera |
|---|---|---|
| "He put a bronze ball in a dragon's mouth" (VS1Z 0.0–2.2) | courtier raises ball, looks at jar, turns to camera | medium shot → whip push-in to dragon-head macro → hold |
| "and told the emperor, if this ever falls out, run" (VS1Z 2.2–5.2) | returns to speaker; brow narrows, then eyes widen, mouth opens, speed lines on "run" | pull-back reveal to wide throne → snap back to speaker; push-in |
| "He dug a tunnel under his prison cell" (7dGW 0.0–2.0) | pickaxe swings, floor hole appears, he leans and looks down | slow push-in on cell |
| "yet it didn't lead out to freedom" (7dGW 2.0–3.9) | he drops in; picture becomes soil cross-section with tunnel tube | match cut into cutaway, lateral travel along layers |
| "came up right inside the vault of the bank" (7dGW 3.9–6.0) | camera dissolves into vault; character pops out of floor hole, shocked face, hat pops | dissolve→push toward vault door |

**Anti-patterns (reject):** bouncing/nodding on every syllable; camera shake as substitute for action; idle-only frames with no semantic anchor; random wandering; expressions that don't match the line; mouth flapping on narration (mouth flaps only on quoted dialogue, mild jaw motion otherwise).

## 5. Animation state machine (implementation)
```
Actor {
  state: 'idle' | 'walk' | 'run' | ... ,
  stateT, blendFrom: {state, snapshot, t},
  overrides: Map<bone, PoseOverride>,   // additive acting on top of base state
  expression: {current, target, tStart, duration, queue[]},
  look: {x, y, targetActor?},
  talk: {active, words[], visemes[], envelope[]},
  constraints: {leftFootPlanted, rightFootPlanted, handTargets, groundY}
}
update(actor, f):
  base = tick(state, f)
  base = blend(blendFrom → state, smootherstep(blendFrom.t))
  apply overrides (gesture, expression, look, talk)
  solve IK constraints (hands/feet)
  apply secondary motion (head lag, squash spring, prop jiggle)
  emit cardKey + world transform
```
- **Transitions:** idle↔walk 4 f, walk↔run 6 f, any→react 2–6 f, react→idle 8–10 f.
- **Priority:** reaction/gesture overrides locomotion upper body; lower body keeps walking (layered animation).
- **Determinism:** all seeds depend on actor id + video id; replay renders identically.

## 6. Multi-character interaction rules
- Two-shot distance 0.9–1.4 m; both faces visible; camera within ±0.5–0.7 m of the look point (9:16).
- Interaction anchors: `grab` targets the other actor's hand/wrist/collar anchor (world space from rig); attacker walks 0.6–1.0 m, reaches, IK locks, victim reacts (recoil, expression, feet slide/stumble), then release.
- Crowd/extras: 2–3 clone types with palette swaps; they run a reduced state set (`idle`, `react`, `laugh`, `point`, `walk_in`, `fall_over`) triggered by timeline cues; never re-used as principals.
- Turn-taking: speaker gestures/talks; listener runs a reaction track (expression change + head tilt + look at speaker) every 0.5–1 s.

## 7. Quality checks specific to acting
- Every clause has an action within ±3 frames of its keyword; automated check: action onset list vs word starts.
- Expression changes: 0.3–0.8 s cadence in dialogue; no single expression held >1.5 s on a speaking character.
- Mouth flaps exist on all quoted lines and zero on pure narration (unless reading aloud).
- Blink cadence 0.5–2.3 s, deterministic, never during an emphasis pose.
- No foot sliding: stance-foot world delta ≤2 px/frame relative to ground; sampled on 3 consecutive contacts per walk/run.
- No hand-prop gap: hand ellipse overlaps prop handle when grip=1.
- Pose readability: contact sheet of every shot's middle frame reviewed by eye.
- No pure procedural wiggle: any shot whose only motion is idle/breathing fails review.

## 8. Audit addendum — acting checklist coverage (2026-12-15)
- **Primary character actions** (what the character does to serve the narrated clause) versus **secondary actions** (idle breathing, blink, prop fidget, hat jiggle, cloth follow-through). Secondary actions never replace a primary action.
- **Weight transfer and body balance:** on direction changes the pelvis shifts (`weightX` ±1–2 design units), the torso leans up to ±12°, the lead foot plants and the trailing foot pivots; the centre of mass stays between the feet for grounded poses. Sit and lie poses redistribute weight to the seat/ground.
- **Emotional transitions:** e.g. nervous → beam or shock → nervous runs over 6–12 frames onset + 0.4–0.8 s hold, carried by brows first, then eyes, then mouth, with a small body recoil/lean so it reads at thumbnail size.
- **Hand gestures, head movement, eye direction and blinking:** arm poses/blends (§2.2), `headTilt` ±18°, `lookX/lookY` eye darts, 4-frame blink every 0.5–2.3 s.
- **Idle animations, walking and running cycles, reaction timing, interaction with other characters:** `idle`, `walk`, `run`, `react` and the interaction anchors in §2–§6.
