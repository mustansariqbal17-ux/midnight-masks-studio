# TRANSITIONS LIBRARY

**Reference evidence:** composition changes every 2.06 s, of which the great majority are *soft* (camera moves, moving dissolves, wipes, push-throughs) rather than hard cuts. In Oct 2026 samples hard cuts were 0–1 per video; in Nov–Dec uploads hard cuts rose to 4–10 in five videos, each landing on a spoken word (aD73kaL_PtY 22.867 s "drives"; TRUkQ1wbV2E 45.317 s "bottles,"). Observed soft-transition examples: 7dGWuCeZ8Ic 2.4–2.6 s match cut from prisoner dropping into a hole to a soil cross-section; 3.9–4.2 s dissolve/travel from cross-section into the vault room; VS1Z_Q-Klt8 0.7–1.2 s whip push to dragon head, 2.3–2.6 s pull-back reveal to throne; blurred foreground occlusion at VS1Z 3.0 s; 7dGW t=5.0 blurred foreground pole. (EV-08, EV-09, EV-35.)

---

## 1. Transition taxonomy and implementation

| # | Type | Visual definition | Implementation | Duration | Typical trigger |
|---|---|---|---|---|---|
| T1 | **Hard cut** | instantaneous picture change | shot boundary; no blend | 1 frame | Nov+ style; only on word onset |
| T2 | **Moving dissolve** | outgoing and incoming shots cross-blend while both cameras move the same screen direction | render last XF frames of shot A and first XF of shot B; blend weight (f−(b−XF))/(XF+1); 6–10 frames | 0.20–0.33 s | most common scene change (kit + reference) |
| T3 | **Pull-back reveal** | starts on a macro detail; camera pulls back to reveal character/room — no cut | one continuous shot; camera keys | 0.4–0.7 s | opening a beat on a named object |
| T4 | **Tilt-up / pedestal reveal** | start on hands/prop, glide up to face | camera keys | 0.4–0.8 s | intros, explanations |
| T5 | **Follow-the-object** | camera locks to a moving prop/character and travels with it into the next space | parent camera target to actor; optional velocity match | 0.8–2.5 s | cannonballs, falls, thrown items, dives |
| T6 | **Orbit** | camera circles subject 45–180°, background sweeps | spline path around look point | 0.6–1.5 s | dialogue, set showcase |
| T7 | **Foreground wipe** | a near object (pole, train, passer-by, curtain, door edge) sweeps across the lens, hiding a reposition or cut | foreground prop animated across near plane; cut at max occlusion | 0.25–0.5 s | set change in a "single flight" |
| T8 | **Push-through** | camera flies through a doorway, window, mirror, porthole, or *into* an object | camera path through opening; next set placed beyond or cross-dissolve at aperture fill | 0.5–1.0 s | entering mechanism/space |
| T9 | **Look-through iris** | next scene appears inside a mirror/lens/porthole/telescope | render target texture on surface; camera moves in; dissolve at 80% fill | 0.5–0.9 s | "what he saw", reflections |
| T10 | **Speed whip / whip pan** | very fast rotate/translate with heavy motion blur | camera keys + motion blur; blend 2–4 frames at peak | 0.15–0.35 s | energy, comedic snap, location change |
| T11 | **Zoom punch** | fast fov narrowing onto face/prop | fov keys 40°→25° in 0.15–0.3 s + overshoot | 0.15–0.3 s | reaction/punchline emphasis (not a scene change) |
| T12 | **Cross-section / X-ray dive** | camera dives into an object and the picture becomes a cutaway diagram set | match cut or push-through into cutaway set (same palette/outline language) | 0.3–0.6 s | "You see" mechanism explanations |
| T13 | **Match cut (shape/action)** | outgoing action/pose matches incoming action/pose (drop → cross-section; hand raises → hand pulls lever) | align action extremes on cut frame; cut or 2-frame blend | 1 frame + 2–4 f settle | continuity of motion across sets |
| T14 | **Object wipe (scale jump)** | foreground object grows to fill frame then reveals new scene as it clears | foreground prop scales past camera | 0.3–0.5 s | playful transitions |
| T15 | **Light flash / lamp sweep** | a literal light source (lantern beam, lighthouse lens, lightning, camera flash) whites or colours the frame and hides a change | animate light intensity + exposure ramp; cut at peak | 0.2–0.4 s | literal light only (0–1/video; reference median 0 flashes) |
| T16 | **Audio bridge** | sound from next scene starts 0.2–0.5 s before the picture change (or previous sound tails over) | audio timeline offset; no picture effect | 0.2–0.5 s | accompanies T2/T7/T10 |
| T17 | **Narration run-on** | the sentence continues across the change; no pause | shot boundary placed mid-clause on a word | n/a | all soft transitions |

## 2. Measured usage and defaults
- **Frequency:** ~30 composition events/min; soft transitions ≈ 29 per video (median); hard cuts 0 (Oct) to 4–10 (some Nov+).
- **Most used:** push-in (52.8% of frames), pull-back (19.8%), moving dissolve, whip push to macro, orbit/travel with dissolve.
- **Default recipe for a new shot:** T2 moving dissolve 6–8 frames OR T3 pull-back reveal OR T7 foreground wipe; reserve T1 for Nov-cut style; use T12 at least once per video for the main mechanism explanation.
- **Moving-dissolve math:** `XF = 7` frames (0.23 s). Frames `b−XF … b−1` render both states; weight w = (f − (b−XF) + 1)/(XF+1); both cameras must share the dominant screen motion direction and similar average speed. Avoid blending across hard-cut-level colour changes (ghosting).
- **No white flashes** except literal light: target 0–1 per video (reference median 0, max 4).
- **Hard cut rules (Nov+ style):** only on a word onset (±1 frame); cut between two clearly different framings of the same beat (e.g. side view → rear view of the same car), not randomly; still keep composition-change cadence ≤2.2 s; still keep captions continuous across the cut.

## 3. Continuity engineering: "one flight" across independent sets
1. **World-line placement:** all sets exist simultaneously at X offsets; the camera is the only thing that "teleports" — via a transition that hides the jump.
2. **Colour-match the seam:** the outgoing and incoming frames share dominant hue families and brightness (±0.1) so a move dissolve reads as one continuous take (observed: soil cross-section ochres → vault brass/gold; palace reds → court reds).
3. **Direction match:** camera velocity vector on screen points the same way before/after the seam; vertical push continues vertical, lateral continues lateral.
4. **Occlusion cheat:** T7/T8 put an opaque foreground object over the seam; the cut occurs while the lens is ≥85% covered.
5. **Sound bridges:** start the next ambience/whoosh 6–10 frames early; most fast moves carry a whoosh (37.5% of composition changes have an audible hit within 0.25 s).
6. **Narration is continuous:** never put a sentence break at the seam unless the script calls for it; the voice-over is one take.
7. **Recurring anchors:** repeat a landmark (lamp, bell, ship, moon) across sets to sell spatial unity.
8. **Scale continuity:** exit shot at a scale the next shot can answer (macro → macro, wide → wide) when using a dissolve; deliberately break it only with a whip/cut.

## 4. Transition schema & cue sheet template
```
{ "id": "T2-03", "type": "moving_dissolve", "fromShot": "s03", "toShot": "s04",
  "atWord": "tunnel", "startFrame": 148, "endFrames": 7, "xf": 7,
  "match": {"direction": "down-left", "speedRatio": 1.1, "paletteDelta": 0.08},
  "audio": [{"cue": "whoosh_short", "frame": 146, "gainDb": -12}],
  "notes": "soil cross-section travels left -> vault reveal travels left" }
```
Cue-table columns: transition id, type, duration frames, word anchor, start/end frame, camera velocity match, audio cue, QA note.

## 5. Transition QA checklist
- [ ] Every composition change is motivated by a word/clause, not arbitrary.
- [ ] Moving dissolves: both shots moving the same screen direction; no ghosting on faces/captions; 6–10 frames.
- [ ] Hard cuts (if style allows): exactly on word onset; max 1–2 (Oct grammar) or on-word only (Nov grammar).
- [ ] No accidental white flash frames; any flash is motivated by a literal light.
- [ ] Seam colour/brightness delta small for soft transitions.
- [ ] Foreground wipes cover ≥85% of frame at the cut frame.
- [ ] Audio bridge/whoosh present on ≥1/3 of transitions, peaking ~10–12 dB under voice.
- [ ] Captions never blink off or duplicate across a transition.
- [ ] Each video contains at least one mechanism/cutaway transition (T12) for its "You see" line.

---

## 6. Audit addendum: measured soft-transition duration, PySceneDetect cross-check & audio-bridge chance baseline (2026-12-15)
Evidence: `research/evidence/transition_stats.json`, `research/evidence/pyscenedetect_crosscheck.json` (scripts `analysis/audit_addenda.py`, `analysis/pyscenedetect_crosscheck.py`).

### 6.1 Soft-event duration
A soft composition event (camera-driven change, dissolve or whip) is detected as a run of frames where the 8-frame histogram distance stays above threshold. E3 (n=25): **median run 20 frames = 0.67 s** (IQR 15.75–22.5 frames ≈ 0.53–0.75 s); soft events per video median 29; hard cuts median 0. Interpretation: a soft transition occupies roughly half a second to three-quarters of a second of screen change — consistent with the 0.3–0.7 s fast-move recommendation; pure 6–10-frame dissolves sit at the short end and are hidden inside longer moves.

### 6.2 Independent cross-check: PySceneDetect ContentDetector
`scenedetect 0.7.4`, `ContentDetector(threshold=27.0, min_scene_len=15)`, on all 30 sample videos: **449 cuts** detected; our histogram detector found **150 hard cuts**; **143 of ours (95.3%) are confirmed by PySceneDetect within 0.25 s**. PySceneDetect additionally flags ~306 fast content changes that our classifier labels as soft camera moves/reveals (e.g., VS1Z_Q-Klt8: PySceneDetect 10 vs our 1 hard cut; every PySceneDetect cut time falls on or near one of our soft composition events or the one hard cut). Conclusion: our hard-cut counts are conservative and corroborated; treat PySceneDetect "scenes" as content changes, not hard cuts.

### 6.3 Correction: audio-hit proximity to transitions is at chance level
Per-video audio bridging (share of composition events with a detected stem hit within 0.25 s) has median **37.5%**, but the **chance expectation given the measured hit rate (~0.6–1.1 hits/s) and event rate is 37.9%**. Per-hit analysis on three videos: VS1Z 25.0% observed vs 21.3% chance; 7dGW 23.7% vs 20.3%; fRiu 20.6% vs 26.5%. **Therefore the aggregate statistic does not prove that hits are locked to transitions**; with ~1 accent/second, proximity happens by chance. Evidence for genuine locking is qualitative and specific: whooshes audible on fast moves, foley on contacts, chimes on reveals (observed in frame-stripped review and kit documentation). Design rule stays: cue whooshes on fast moves and foley on contacts by construction; do not use the 37.5% figure as proof.

## 7. Audit addendum — checklist terms (2026-12-15)
- **Movement-based transitions** and **camera fly-through transitions** are the push-through, follow-the-object and speed-whip family (T5, T8, T10); **zoom transitions** are T10/T11/T14.
- **Spatial continuity:** one-world-line placement of all sets + same-direction camera velocity + matched palette/brightness + occlusion cheats + sound bridges (see §3 "Continuity engineering").
- **Reusable transition library:** the T1–T17 table in §1 plus the machine-readable schema/list in `research/specs/transitions.json`; each shot's `transition_out` references a type id, duration, word anchor and audio cue.
