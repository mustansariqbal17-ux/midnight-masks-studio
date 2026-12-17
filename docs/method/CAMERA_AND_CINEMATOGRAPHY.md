# CAMERA AND CINEMATOGRAPHY

**Reference evidence (measured, `FRAME_BY_FRAME_ANALYSIS.json`):** over 25 E3 videos the camera moves on **80.5%** of frames (median; 55.8–93.1), pushes in on **52.8%** (29.2–76.4), pulls back on **19.8%** (12.3–43.6), has active roll on **36.0%** (12.0–61.9), spends **31.9%** of frames in fast moves and **54.4%** in drift; mean speed 181 px/s at 1080 width, median 51 px/s (i.e. short fast bursts over a slow baseline); 68.7 direction reversals/min. A new composition arrives every **2.06 s** (median gap 1.5 s). Observed at 10 fps: a whip push-in from a medium shot to a dragon-head macro at VS1Z 0.7–1.2 s, hold 1.3–2.0 s, pull-back to a wide throne at 2.3–2.6 s, return to the speaker at 3.0 s. A lateral travel plus dissolve into a vault in 7dGW 2.6–4.2 s. (EV-06, EV-08, EV-10, EV-35.)

---

## 1. Camera model
- One perspective camera per timeline; 9:16 vertical, 1080×1920, 30 fps. Author FOV in degrees (vertical). The kit uses `PerspectiveCamera(40, 1080/1920, 0.08, 1500)`; Blender cards use the vertical sensor fit. **FOV recommendation:** 32–45° vertical for normal play (≈ 18–25° horizontal in 9:16, i.e. ~55–85 mm full-frame equivalent vertical), 55–70° for whips/push-throughs; macro shots use distance rather than extreme FOV to avoid distortion.
- Camera state per frame: `pos [x,y,z]` (metres), `look [x,y,z]`, `fov` (deg, vertical), `roll` (deg), optional `focus` (m) and `aperture` for DOF.
- Screen-space motion is what was measured; world-space FOV/focal values are **authoring choices**, not recovered facts (EV unknown). Keep camera height at 1.1–1.7 m for eye-level character shots, 0.2–0.6 m for prop macros, 2.5–6 m for wides/aerials.

## 2. The two-speed grammar (core rule)
1. **Fast move in (0.3–0.6 s):** ease-out cubic (or antic for a tiny wind-up), large translation and/or zoom, lands on the new composition on a word onset. This is the "camera beat".
2. **Slow drift (1.5–2.5 s):** linear or slow ease, 2–8% of the fast move's speed, plus small roll drift (±1–3°) and optional 1.0–1.2% push-in creep during holds. Never zero velocity.
3. **Next fast move** lands no later than 2.2 s after the previous composition change.
4. **Impact kicks:** on hits, 5–7 frame decaying jitter (look y ±0.03·a, roll ±2°·a) + real shake; subtle handheld noise 1–2 px at 1080 across all shots (kit notes ~55 jitter hits/min).

## 3. Move vocabulary (presets)
| Move | Definition | Typical duration | Primary use |
|---|---|---|---|
| **Push-in** | pos → target along view axis (or fov reduce) | 0.3–0.6 s fast; creep over holds | landing a line, emphasis, reveal of detail |
| **Pull-back reveal** | start on macro detail, move back/tilt to reveal subject + room | 0.4–0.7 s | opening a new picture from the named object (VS1Z 2.3–2.6, 7dGW 4.2) |
| **Tilt/pedestal reveal** | start on prop/hands, glide up to face | 0.4–0.8 s | "you see" explanations, character intros |
| **Follow-the-object** | camera tracks a moving prop/character, matching velocity; optional arc | 0.8–2.5 s | flying objects, falls, running, dives |
| **Orbit** | circle the look target 45–180° with radius drift | 0.6–1.5 s | dialogue beats, showing 3D set richness |
| **Dolly / truck** | lateral move parallel to subject plane | 0.4–0.8 s | re-framing, parallax across foreground |
| **Crane up/down** | vertical move + tilt to keep subject | 0.5–0.9 s | scale reveals, "biggest in the world" |
| **Foreground wipe** | a near object sweeps across the lens, hiding a cut/reposition | 0.25–0.5 s (object near plane) | transitions between compositions/sets |
| **Push-through** | fly through a doorway, window, mirror, porthole, or into an object | 0.5–1.0 s | moving between spaces, entering mechanisms |
| **Look-through iris** | camera moves toward a reflective/transparent surface; the next scene appears inside | 0.5–0.9 s | mirrors, lenses, portholes, telescopes |
| **Whip/speed pan** | very fast rotate + motion blur, exit and enter blurred | 0.15–0.35 s | energy, scene changes, comedic snap |
| **Zoom (fov) punch** | fast fov narrowing on a face/prop | 0.15–0.3 s | reaction punchlines, emphasis |
| **Macro close-up** | static-ish framing at 0.2–0.5 m with slow push and DOF | 0.8–2.0 s | hero props, mechanisms, captions freeze-frame feeling |
| **Rack focus** | shift focal plane from prop to face or reverse | 0.3–0.5 s | revealing who is watching |
| **Dutch angle** | roll 5–15° static or drifting | whole shot | unease, tension, comedy tilt |
| **Move dissolve** | 6–10 frames cross-blend of two renders where both cameras move in the same screen direction | 0.2–0.33 s | most common scene change in Oct-era videos |
| **Hard cut on word** | instantaneous picture change on a word onset | 1 frame | Nov+ style; 4–10 per video observed |

*Measured reference frequencies:* push-ins dominate (52.8% of frames); pull-backs 19.8%; active roll 36%; reversals 68.7/min. Use push-in and pull-back reveal as the bread and butter; orbit, follow, wipe and whip as seasoning; hard cut only where the style choice allows it.

## 4. Camera director (programmable)
Inputs per shot: `beat` (hook / context / escalation / reaction / explanation / twist / payoff), `subject` (actor id or prop anchor), `emphasis` word time, `scale` (macro/medium/wide), `style` (`oct_continuous` | `nov_cut`), `transitionIn`.
Rules:
- **Hook (0–3 s):** frame 0 already mid-action; camera already moving fast; a second visual beat by 2.5 s. No establishing shot.
- **Dialogue/talk shot:** medium shot, drift + ±1.5° roll, creep push 1%/s; on a quoted line optionally push in 15–25% over 0.3 s.
- **Action verb:** fast move on the verb; follow the object; impact kick on contact.
- **Explanation ("You see"):** tilt-up/pull-back reveal, mechanism orbit, or push-through/cutaway dive — never a static talking head.
- **Reaction/punchline:** zoom punch or fast push to face (head up to 35–45% of frame width), hold 0.4–0.7 s, then drift.
- **Scale alternation:** track the previous shot's scale; forbid two consecutive "medium" shots; sequence macro → wide → face.
- **Ending:** biggest spectacle, then reaction face(s) or ironic sign; cut 0.1–0.5 s after the last word.
- **Collision:** clamp each key inside `cameraBounds`; path sphere radius 0.15 m must not intersect set volumes or actor head spheres; if violated, slide or reject key. Foreground anchors are non-solid for the camera but must not be hidden entirely.

### 4.1 Camera key schema
```
{ "f": 42, "pos": [x,y,z], "look": [x,y,z], "fov": 38, "roll": -2.0,
  "ease": "easeOut" | "smooth" | "antic" | "linear", "path": [[x,y,z],...],
  "kick": {"a": 0.04}, "creep": 0.0012 }
```
Interpolation: Catmull-Rom spline through `path` points + `pos` (centripetal), lerp for look/fov/roll; ease applied to the segment. During holds, fov × (1 − creep·Δf·0.15). Kicks decay over 7 frames.

### 4.2 Screen-space targets for QA (derived from reference)
| Metric | Target band |
|---|---|
| camera-moving frames | 75–92% |
| push-in frames | 40–65% |
| pull-back frames | 13–30% |
| roll-active frames | 25–45% |
| fast-move frames | 20–40% |
| drift frames | 45–65% |
| mean camera speed at 1080 | 120–260 px/s |
| median camera speed | 30–70 px/s |
| reversals per minute | 40–80 |
| composition change interval | ≤2.2 s (median 1.5–2.1) |

*Do not chase high values with jitter; the variance comes from authoring real moves per clause.*

## 5. Depth of field, motion blur, focus
- **DOF:** on for dialogue and macro; focus distance = distance to acting face/prop; f-stop equivalent 2.0–2.8 in close shots (strong background softening), 4.5–5.6 in wides. Observed sharpness ratio (top vs mid band) ≈ 0.01–0.05. Foreground blur is used for reveal (VS1Z t=3.0 blurred foreground head).
- **Motion blur:** only on fast moves/whips; shutter 0.5 (180°) at 30 fps, or post motion-blur pass; never smear captions (captions composited after 3D render).
- **Rack focus:** 0.3–0.5 s ease between two focus distances.
- **Anti-aliasing:** MSAA 4× or TAA in engine; captions and character cards supersampled ≥1.5×.

## 6. Composition for 9:16
- Subject centred or on upper-third; faces within central 60% horizontally; look room in facing direction.
- 9:16 horizontal half-width visible = d·tan(hfov/2), hfov = 2·atan(tan(vfov/2)·0.5625). At 2–4 m with 40° vfov that is ±0.4–0.9 m — keep two-shots within ±0.5–0.7 m of the look point.
- Keep captions zone (y 62–72% of frame) clear of important hands/props.
- Foreground elements enter from bottom/sides; avoid framing only a hat or body part.

## 7. Camera QA checklist
- [ ] Frame 0 is mid-action; camera already moving; second beat by 2.5 s.
- [ ] No camera hold longer than 2.2 s without a composition change.
- [ ] Every shot has velocity at every frame (no parked camera); creep on holds.
- [ ] Scale alternates macro/wide/face; no two mediums in a row.
- [ ] No unintended wall/ceiling/prop/character penetration (automated clearance scan).
- [ ] Roll present but within ±15° except deliberate Dutch shots; never disorienting in captions.
- [ ] Fast moves land on word onsets; hard cuts (if used) exactly on word onsets.
- [ ] DOF focal plane on the acting subject; captions sharp.
- [ ] Camera speed statistics within target bands (see §4.2).

---

## 8. Audit addendum: camera dynamics, smoothing & encoding timing (2026-12-15)
Computed from the per-frame similarity transforms in `raw/motion/*.npz` with `analysis/audit_addenda.py` → `research/evidence/camera_dynamics.json` (E3, n=25 medians):

| Metric | E3 median | Meaning |
|---|---|---|
| Translation speed, mean (px/s at 1080) | **247.2** | translation-only component (hypot(tx,ty)); earlier 180.7 was the full global-motion magnitude incl. zoom/roll — same order |
| Translation speed, median (px/s at 1080) | **57.0** | slow drift baseline |
| Burstiness (mean / median speed) | **3.73** | short fast bursts over a slow baseline |
| Acceleration, median (px/s² at 1080) | **18.2** | drift is gentle |
| Acceleration, p95 (px/s² at 1080) | **250.4** | arrivals are punchy |
| Speed autocorrelation, lag-1 | **0.89** | very smooth glides (no frame-to-frame jitter in the camera curve) |
| View-direction rate, median / p95 (°/s) | **93.9 / 1620.5** | continuous slow pan + rapid re-orientation spikes (whips/orbits) |

**Encoding / frame timing** (`research/evidence/frame_timing.json`): ffprobe PTS deltas on 4 delivered streams confirm constant frame rate: VS1Z_Q-Klt8 1,945 frames × 33.333 ms; 7dGWuCeZ8Ic 1,659 × 33.333 ms; ODJsROQqsFQ 444 × 33.333 ms; OLs-InoExc4 2,239 × 33.367 ms (29.97 fps). Delta std 0.000 ms (CFR). These are delivered-stream facts, not export settings.

**Expected focal-length translation of the camera presets (authoring guidance, 9:16, vertical FOV):** 32° ≈ 69 mm, 40° ≈ 54 mm, 45° ≈ 47 mm, 55° ≈ 37 mm, 60° ≈ 33 mm, 70° ≈ 28 mm full-frame vertical equivalent. Normal play 32–45°, whips/push-throughs 55–70°.

## 9. Audit addendum — checklist terms (2026-12-15)
- **Camera trajectory:** the spline through the camera keys (Catmull-Rom via `path` points) is the camera trajectory; `pos` and `look` are its control point and target; velocity and acceleration come from the eased segments and are measured in §8.
- **Tracking / follow camera, wide reveal, object-following:** tracking = follow-the-object / follow camera (T5); wide reveal = pull-back reveal from a macro detail; object-following = the same follow-the-object move parented to a prop anchor.
- **Most used movements:** push-in (52.8% of frames) and pull-back reveal (19.8%) dominate; orbit, follow-the-object and foreground wipe follow; fast moves last 0.3–0.6 s, drift 1.5–2.5 s, whips 0.15–0.35 s, moving dissolves 6–10 frames.
- **Narrative beat:** the camera director takes the shot's narrative beat (hook / context / escalation / reaction / explanation / twist / payoff / final image) and chooses the move from §4 rules; keys are clamped inside set bounds and scanned for penetration so the camera never passes through walls, characters or solid objects.
