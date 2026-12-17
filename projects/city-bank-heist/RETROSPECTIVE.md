# Retrospective & learning plan — Midnight Masks

## Hypothesis tested by this film

A vertical heist story works best here when the paradox is visible in the first second (masked crew at an open vault full of cash) and every explanation is a physical object: stacks of cash, brass safe-deposit boxes, a yellow deed, a red-inked signature circle, a brass stamp, a bakery sign. The final image should answer the first: the bank's circular vault door now sits in a bakery as a walk-in freezer.

We could not test audience response. Retention, CTR, completion and revenue are **unknown** and no claims are made. The measurable evidence produced here is technical/visual: decoded frames, cut continuity, caption timing, stem balance and contact sheets.

## What worked (evidence-backed)

- **Hook framing:** decoded opening proxies show the four climbers, CITY BANK sign, neon neighbours, wet road, van and crane-in move all present by 4.8 s.
- **Document macro inserts:** deed shots 7, 9 and 10 give legible title, bakery name, signature, FORGED label, VALID/OFFICIAL seals at phone scale. In-world typography carries plot without explanatory overlay.
- **Causality chain visible muted:** vault door → cash ignored → box 7 → yellow deed → forged signature → brass stamp → VALID deed + bakery sign → owners in aprons + OPEN neon.
- **Original colour journey:** night bank blue/gold → vault teal/brass → sepia flashback → teal seal → sunrise peach/gold → cream-green bakery.
- **Sound design aligned to picture:** SFX stem includes hinge creak, lock clunk, paper, creaks, brass stamp impact at frame 1263, neon zap, register bells and birds. Master file measures −14.0 LUFS with safe peak headroom.
- **Honest gates:** preview technical QA passed, but it is not a human review or publication approval.

## What to improve next iteration

1. **Photoreal character fidelity is the ceiling.** Sets, wet street, glass/brass, rain and close-up documents read as polished CGI; the marionette-like limbs and simple faces do not read photoreal. With the same constraint (no external AI models/assets) the next best step is a more organic rig (rounded joined limbs, cloth folds, face blendshapes, skin roughness maps) or separately controlled manual animation. If the owner later authorises licensed photogrammetry/mocap, that would change the look decisively.
2. **Continuous camera language.** Twelve scenes with 11 hard cuts work as a scene-based short, but the reference style's energy comes from fewer cuts and a single flight. A future version could connect vault → deed → stamp → sunrise with match-moves on the circular seal/door.
3. **Narration pace and performance.** 144 words over 54.3 s is slower than the E3 archive median. A shorter Gap list or `length_scale` around 0.88 with deliberate pauses only before the reversal would lift words/s toward 3.2–3.5 without clipping. A second local voice or expressive take selection would help distinguish Vance's quoted line from the narrator.
4. **Listen in real time.** The mix needs an owner's headphone check: vocal intelligibility, sibilance, music masking and SFX harshness were assessed only from meters and cue-energy measurements here.
5. **Micro-performance.** Add blink geometry, eyebrow rotation keys, facial pose swaps for masked eyes, and thumb/finger release timing around the deed and stamp. Current hand contact is blocked but simplified.
6. **Flashback document legibility.** Enlarging the notice helped, but its body text remains small on a phone. Next time make the notice its own insert shot or use an in-world newspaper-style headline.

## Experiment plan if published

- Log upload date, retention at 0–3 s (hook climb), 3–8 s (lobby entry), 20–24 s (box 7), 28–32 s (deed reveal), 40–44 s (stamp), 48–55 s (sunrise/bakery). These are hypotheses about where composition changes matter; no thresholds are promised.
- Compare against a future short with the same voice and length but a continuous camera move, not against incompatible histories.
- Review comments for confusion about why the seal makes the deed official; if that is common, add one explicit in-world exhibit or simplify the mechanism.

## Stable vs one-off choices

- **Stable:** path-relative Python project, saved `.blend` with one scene per beat, per-frame resumable still rendering, keyed camera bake, PIL/NumPy finishing, two-pass loudnorm, decoded QA proxy metrics, honest preview review.
- **One-off:** names, story beats, shot list, palette, fonts/sign wording, sound cue frames, caption positions and cover copy belong to this film only.
