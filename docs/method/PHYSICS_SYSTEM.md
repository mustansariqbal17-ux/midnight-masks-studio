# PHYSICS AND REALISTIC INTERACTIONS

**Reference evidence:** the reference's physical moments are *animator's physics*, not solver output. The prisoner's drop into a hole becomes a cutaway diagram (7dGWuCeZ8Ic 2.0–2.6 s); his hat pops with overshoot (4.8–5.0 s); the courtier's speed-lines are a drawn overlay (VS1Z 4.8–5.1 s). A pickaxe swing is a 2–3-pose cycle. No rigid-body, soft-body, cloth or fluid simulation was observed (EV-34, medium-high confidence). The target is therefore **controlled, readable cartoon physics** with a small set of analytic helpers — not an engine.

---

## 1. Policy: when to use what
| Phenomenon | Method | Why |
|---|---|---|
| Character root motion (jump, fall, dive) | Analytic ballistic + authored curves | deterministic, frame-exact, no solver drift |
| Limb reach, hands on props, feet on rungs | 2-bone analytic IK | contact accuracy without simulation |
| Props following a hand | Parent/attach constraint with offset | zero lag, zero clipping |
| Thrown/falling props | 1–3 body analytic projectile + bounce | simple, tunable, predictable |
| Stacking/toppling, pendulums, rope, chains | Optional 2D verlet/constraint solver (5–30 points) | only when a shot truly needs it |
| Cloth, hair, flags | Procedural spring-bone chains (2–5 segments) driven by parent motion | cheap follow-through |
| Water, fire, smoke, dust, sparks | 3D particle systems / shader animation with hand-placed emitters | visual, not simulated |
| Breakables | Pre-fractured prop swap + debris particles + dust | readable impact, controllable |
| Vehicles | Authored path + wheel spin + body tilt; no tyre/rigid-body solver | camera and timing stay authored |
| Crowds | Agent-ish paths with avoidance only when needed | authored lanes first |

**Rejected for this style:** full-engine rigid body on hero props or characters, foot IK from physics, ragdoll falls. They fight frame-accurate timing, are hard to QA at 30 fps and add nondeterminism.

## 2. Coordinate and unit conventions
- World: +Y up, +X right, +Z toward camera (three.js convention). 1 unit = 1 m. Characters 2.25 m card height (child 0.78×). Ground plane y=0 unless set floor height differs.
- Time: fixed 30 fps, dt = 1/30 s; all simulations sub-step to ≤1/120 s for stability.
- Angles in degrees at authoring level, radians internally.

## 3. Gravity, falling and jumping
| Parameter | Default | Notes |
|---|---|---|
| `g` | 9.8 m/s² (cartoon: 12–16 for snappy arcs) | heavier = faster fall = more cartoon |
| Jump `v0` | 3.5–5.0 m/s → apex 0.6–1.3 m | apex time v0/g ≈ 0.3–0.4 s |
| Air time | 2v0/g ≈ 0.6–0.8 s | readable on phone |
| Landing squash | −0.18 → spring(freq 4, damp 6) | 0.2–0.3 s settle |
| Fall from height h | t = √(2h/g) | use fixed-camera fall + wind lines for >2 m |
| Terminal speed clamp | 12 m/s | keeps stretch bounded |
| Stretch while falling | scaleY 1 + 0.0015·speed | max 1.15 |

Jump arc: root.y(f) = y0 + v0·t − ½g·t² until ground; legs tuck at apex (fraction 0.35–0.65 of airtime), extend before landing; arms counter. Anticipation squash 3 frames before takeoff. Landing FX (dust puff ring) triggered on the contact frame by event, not by physics.

## 4. Contact, ground and weight
- **Ground contact:** feet lock to `groundY`; stance foot world x from travel distance; contact frame = frame where lowest shoe pixel reaches ground ±1 px.
- **Contact events** emitted to the timeline: `footstep`, `land`, `impact`, `grab`, `release`, `slide`. Audio cues and dust FX bind to these events (not to eyeballed times).
- **Weight classes:**
  - Light (ball, paper, coin): fast, high restitution, little squash on holder.
  - Medium (tool, book, bottle): follow-through jiggle 2–3°, held with one hand.
  - Heavy (chest, cannonball, animal, person): lift requires two hands + knee bend + pelvis dip 10–16 units + 0.25 s anticipation; carry slows walk speed ×0.75, adds side sway; drop accelerates with `g` and produces squash/dust/debris.
- **Foot sliding test:** for every stance frame, displacement of foot anchor relative to ground ≤ 2 px at 1080-wide. Walk generators must move the root by `speed·dt`, never scroll the world while keeping the foot fixed.

## 5. Rigid-body approximations (analytic)
- **Projectile:** p(t) = p0 + v0 t + ½ g t²; spin about the axis perpendicular to the motion plane at authored ω.
- **Bounce:** on contact with plane, v_n ← −e·v_n (e 0.25–0.6), v_t ← (1−μ)·v_t (μ friction 0.1–0.4); stop when |v_n| < 0.4 m/s; max 4 bounces then settle.
- **Rolling ball:** rotation angle = distance / radius; roll friction decel 0.3–0.8 m/s².
- **Toppling (box/door):** hinge about an edge, angular acceleration ∝ torque/I, stop at ground; use for trapdoors, gates, falling signs.
- **Pendulum (bell, lamp, pendulum, hanging sign):** θ″ = −(g/L)·sin θ − c·θ′; or a spring-bone chain for look; authored damping c so it settles in 1.5–3 s.
- **Simple rope/chain:** verlet points (N=8–24), segment length constraint ×3 iterations, gravity, 2 pins max; use only for rope/chain/rope-pull shots; pre-roll 30 frames so it hangs naturally on frame 0.

## 6. Soft-body and cloth approximations
- **Squash & stretch:** root scale for characters; for props, a scale spring on impact: `s += A·sin(2π·f·t)·e^(−d·t)`; A 0.05–0.15, f 4–8 Hz, d 5–8.
- **Cloth / flags / curtains / banners:** 3–5 pinned spring bones each with wind force `F(t) = W·(sin(ω1 t)+0.5 sin(ω2 t+φ))` and damping; visual amplitude 2–8°. Always alive at low amplitude in the background.
- **Hats, ears, tails, aprons:** 2-segment spring-bone chains attached to the parent bone, driven by parent linear/angular acceleration; lag 1–2 frames (overlapping action).
- **Liquid in a container:** mesh/surface plane with vertex sine slosh synced to container acceleration; no fluid sim.
- **Water surface:** shader normals/height waves + glints; splash = authored sprite/particle burst on impact event.

## 7. Collisions
- **Character vs world:** authored lanes and bounds; collision test only as a guard (capsule radius 0.35 m) to stop walks clipping through walls/props; if violated, fail QA.
- **Character vs character:** keep-out radius 0.45 m except during authored contact interactions; two-shot staging rules in CHARACTER_ANIMATION_LIBRARY.md.
- **Prop vs world:** kinematic along authored path; analytic checks against floor/ceiling/walls; on projectile contact call `impact(prop, surface)` → bounce/bounce-stop/break.
- **Camera vs solids:** camera is a point/sphere (radius 0.15 m) checked against set AABBs/bounding volumes each frame; keys clamped by the set builder; if a path intersects, slide along the surface or reject the key. Never accept a render where the lens passes through a wall, character head, or prop (see QA).

## 8. Breakable objects, particles, weather
- **Breakables:** a prop has `intact` and `fragments[]` (pre-fractured geometry with initial velocities). Impact event replaces intact with fragments, adds dust ring + debris particles (20–60), optional sound. Fragments follow ballistic + bounce and freeze after 1.5 s.
- **Particles (all in 3D, outlined geometry or shader sprites):** sparks (12–30, 0.3–0.6 s, gravity + streak), smoke puffs (4–10 puffs, 0.8–1.6 s, rise + expand + fade), dust ring (0.5–0.8 s), sweat drops (0.4 s arc), glints (0.15–0.3 s star burst), rain (looping streak layer + floor splashes), snow (350–800 slow flakes), fire (animated shader tongues + embers), wind (streak lines + cloth/cloth-bone response), water splash (8–20 droplets + ring).
- **Weather as state:** `clear, overcast, rain, storm, snow, fog, night` — drives sky/fog/light/particle defaults; transitions are authored over 0.5–2 s or hidden by a move.

## 9. Vehicles and mechanisms
- **Vehicles:** path following (Catmull-Rom) with speed profile; wheel rotation = distance/radius; body roll/pitch from lateral/longitudinal acceleration; suspension bob on bumps. No tyre model.
- **Mechanisms (gears, levers, pulleys, vault wheels, clock hands, signal arms):** kinematic drives: θ(t) = θ0 + ω·t with easing at start/stop; gears meshed by ratio; levers rotate about a pivot with a hand IK or authored angle; pulleys couple rope segment lengths.
- **Cross-sections/cutaways:** the picture itself is replaced (match cut or push-through) by an authored diagrammatic set that is still 3D and inked; internal moving parts (tunnel tube, pendulum, soil layers, steam) follow the same kinematic rules.

## 10. Physics QA checklist
- [ ] Every airborne character/prop follows its analytic arc; no floating (a prop in air must have velocity or be held/supported).
- [ ] Contacts happen on frames (event emitted); no hand hover >1 frame at grab; no foot penetration >2 px.
- [ ] No foot sliding on stance frames.
- [ ] Bounces lose energy monotonically; objects come to rest within 4 bounces.
- [ ] Heavy objects show anticipation, two-hand grip and slower acceleration; light objects overshoot.
- [ ] No joint hyperextension: elbow/knee angles within 0–175°, limb curves never kink.
- [ ] No clipping: character capsules vs set volumes, camera sphere vs set/characters, prop vs body.
- [ ] Simulations are deterministic and pre-rolled; frame 0 shows the settled state.
- [ ] Rope/cloth chains never explode (clamp displacement ≤2× segment length per substep).

## 11. Parameters file
Machine-readable defaults live in `research/specs/physics.json` (gravity, restitution, friction, jump, IK stretch clamp, cloth spring, particle counts, QA tolerances).

## 12. Audit addendum — momentum, inertia and remaining checklist terms (2026-12-15)
- **Momentum and inertia:** heavy props/characters resist acceleration (heavier weight class = slower ramp + deeper anticipation); inertia carries follow-through after the parent stops (spring-bone lag, prop overshoot, cloth settle).
- **Deceleration:** every arrival eases out (easeOut / spring); no linear stop on a heavy object.
- **Ground contact / contact points / object weight / friction / bounce / impact reactions / collision:** §4–§7; character-object attachment §6; rope and chain (verlet) §5; water and liquid, smoke and dust, wind, cloth, falling objects, breakable objects, vehicle movement and particle systems §6–§8.
