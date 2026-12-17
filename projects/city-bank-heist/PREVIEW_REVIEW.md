# Preview review — Midnight Masks

**Reviewed cut:** `preview/preview_540.mp4` (540×960, 30 fps, 1629 frames, 54.300 s, H.264 + AAC 48 kHz stereo)
**Preview QA:** `preview/qa/metrics.json` — **PASS**; 0 black frames; 0 near-duplicate pairs; 100 % active transition pairs; audio −14.0 LUFS integrated, LRA 2.3 LU, true peak −2.0 dBTP; 57 caption cards, 95.8 % runtime coverage, card duration 0.50–1.60 s.
**How reviewed:** decoded frame QA over the whole file, the 24-frame `preview/qa/phone.jpg` sheet, the 12-shot midpoint `preview/qa/shots_contact.jpg`, the 11-cut `preview/qa/cuts_contact.jpg` strip, plus enlarged stills from each rendered shot. This interface has no sound playback or full-speed video player, so listening and real-time playback are **not** claimed; they remain for the owner or a human reviewer.

## Timecoded visual review

| Time / frame (30 fps) | Shot | What is visibly happening (what a muted viewer sees) | Verdict / known limit |
|---|---|---|---|
| 00.00–04.83 / 0–144 | 1 skyline | Four distinct masked figures in coloured jackets climb the illuminated fire-escape flights in front of the giant CITY BANK sign while rain falls on wet asphalt; camera cranes in from wide street to the stairs. Small in the opening wide, clearest from ~2.4 s. | Convincing staging; figures are deliberately small in the hook. Doorway glow was clipped in the preview; final low render resets its emission (see below). |
| 04.83–08.67 / 145–259 | 2 approach | Unmasked staff behind teller cages; four masked owners stride down the marble lobby between columns and stanchions, cameras pan, camera retreats. | Partial: staff at the extreme cage edges are mostly hidden behind columns in the centre framing; main action reads. |
| 08.67–12.77 / 260–382 | 3 vault_door | Huge round vault door (brass wheel, bolts, porthole) swings out toward camera, revealing safe-deposit boxes and two tall cash pallets; crew enters past the threshold. | Convincing door motion; cash piles read as money stacks with bands. |
| 12.77–16.70 / 383–500 | 4 vault_cash | Leader and three crew walk diagonally past cash pallets toward the warm-glow deposit wall; leader turns/toward box seven at the end. | Good staging; small pointing gesture partly foreshortened at the end. |
| 16.70–22.03 / 501–660 | 5 cash_skip | Muscle reaches left over the cash stack; leader turns, arm across, shakes head; both walk right to the deposit wall; loose bills float over stacks. | **Partial in preview** — the blocking arm was partially hidden by the partner's torso. Final scene moves leader 0.32 m closer and raises the blocking arm (verified still; re-render included in final master). |
| 22.03–27.67 / 661–829 | 6 box7 | Leader reaches up to box 7, its brass door swings open, a yellow glowing deed slides out toward the viewer; camera pushes into the box wall. | Reads clearly at the end; at the midpoint the paper is still inside and blooms to a bright card, but its DEED text is legible once it slides out (~4.2–5.3 s local). |
| 27.67–31.83 / 830–954 | 7 deed | Macro yellow deed with readable ORIGINAL DEED / MARA'S BAKERY / 14 OAK STREET / E. Vance signature and red wax seal; pull back reveals gloved hands and the masked leader's wide eyes and balaclava above it. | Convincing prop reveal; best-reading insert. Captions moved to 90.5 % height to clear the document. |
| 31.83–36.97 / 955–1108 | 8 flashback | Sepia grade + "BEFORE THE HEIST" tag. Vance at desk signs a FORECLOSURE NOTICE; camera trucks right past a miniature Mara's Bakery storefront and a desk lamp to the open vault box 7. | Partial: miniature bakery and vault box read immediately; the legal document's body text is only just legible on a phone. Enlarged typography and closer camera were added before the final build. |
| 36.97–40.57 / 1109–1216 | 9 forged_mark | Overhead deed: red-circled E. Vance signature labelled FORGED; camera drifts down/right to the blue CITY BANK / VAULT SEAL / OFFICIAL bank seal. | Convincing document insert; seal text readable at preview size. |
| 40.57–44.53 / 1217–1335 | 10 stamp | Brass stamp held by gloved hand hovers, drives down on the seal spot, impact shake at local frame 46 (global 1263; 42.10 s), lifts away; a teal OFFICIAL / VAULT SEAL ring glows and settles. | Convincing contact; hand is stylised/simplified; seal text was overlapping in an early build and was fixed before this preview. |
| 44.53–49.47 / 1336–1483 | 11 sunrise | Macro DEED OF OWNERSHIP with VALID / RECORDED seal; crane/pull back reveals owner in apron and chef cap holding the deed in front of the former bank, now MARA'S BAKERY sign + red/cream awning + sun peeking out left. | Convincing payoff; sun/disc and sign confirmed in stills. Final master includes lower doorway glow. |
| 49.47–54.30 / 1484–1628 | 12 bakery | Inside the marble lobby turned warm bakery: glass pastry case left, four unmasked former crew in colourful aprons and chef caps walk out to the camera; OPEN neon is dark then pops on with flicker at ~74 f local; MARA'S BAKERY sign, bunting, WALK-IN FREEZER vault door visible; last 10 frames fade down. | Convincing final tableau; stylised faces. Swept-floor area below the counter is a little empty, but the caption sits clear. |

## Cut continuity (from `preview/qa/cuts_contact.jpg`)

All 11 cuts are clean single-frame swaps on narration beats; four frames before and after each cut were decoded and inspected on the proxy strip. No flash frames, black gaps or mid-cut caption collisions. Captions clear within 1–2 frames around each cut.

## Audio review (measured, not heard)

- Premaster report (`audio/mix_report.json`): active speech RMS −17.01 dBFS; music bed 17.7 dB below active speech; SFX RMS −34.6 dBFS, peak −6.9 dBFS; ambience −37.9 dBFS.
- Master (`audio/mix_master.wav` → AAC): −14.0 LUFS integrated, LRA 2.3 LU, true peak −2.0 dBTP in the preview encode; two-pass loudnorm used target −14 LUFS / TP −2.5 with linear=true.
- Stems exist separately: `audio/stems/voice.wav`, `music.wav`, `sfx.wav`, `ambience.wav`.
- Cue logic: stamp impact at global 42.10 s; OPEN neon pop at 49.47 s + 2.47 s = 51.94 s; ring/register chimes after; footsteps and paper Foley follow visible motion. **I could not audition the mix or measure subjective intelligibility by ear in this interface.** The owner should listen once on headphones before publishing.

## Defects corrected during preview iterations

1. **Vault interior hidden behind a solid bezel disc** (first vault-door test still): replaced with a ring/bezel torus. Result: cash pallets and deposit wall now visible through the round doorway.
2. **Box 7 deed blank/overexposed; leader reached the wrong box** (first box7 test still): added parented DEED / MARA'S BAKERY / box-7 text + wax seal to the sliding paper, reduced emission, switched the reaching arm to the hand aligned with box 7. Result: `shots_contact.jpg` 06 + later frames.
3. **Flashback washed out; wall too noisy; document too small** (first flashback test stills): cut light powers ~4×, reduced world/fog/exposure, replaced swirly wall with calm panelled wall + rails, enlarged document type, pushed camera closer. Result: preview 08 shot now readable warm sepia.
4. **Stamp seal text overlapping/100× wide** (first stamp test sheet): width-scaled text was parented under a 0.01-scaled root; root scale now set after text creation, CERTIFIED/VAULT SEAL overlap removed, glow moderated. Result: preview 10 seal reads cleanly.
5. **Bakery finale overexposed, sign hidden, crew tiny, OPEN always lit** (first finale sheet): rebuilt bakery lighting ~3–4× lower, narrowed wall sign inside columns, removed far pendant pair, moved freezer vault/plaque into clear view, scaled/moved pastry case left, brought crew closer in front of it, articulated OPEN pop via object scale + material + spill light. Result: preview 12 reads as a warm bakery with four distinct owners.
6. **Skyline hook climbers washed pale and too small** (first skyline still): cut extra climb lights, removed layer-wide white straps from pallets, pushed camera closer/tighter on the fire escape. Result: preview 01 shows the four climbers and the CITY BANK sign.
7. **Cash stacks looked like white cases** (first vault stills): darker cash ramp, narrow bind straps instead of full layer sheets, warmer key, glossy floor roughness raised to remove a giant reflected lamp blob.
8. **Sun hidden behind the tower / sky too dark** (sunrise tests): moved sun in front of skyline to the gap left of the tower, brightened sky plane, lowered door glow in final build.
9. **Caption hold/flicker**: first 78-card pass had 0.20–0.37 s flashes; regrouped to 1–3 words per card, minimum 0.50 s hold, 57 cards, 95.8 % speech coverage.

## Residual issues and limits (not hidden)

- The characters are original procedural 3D marionette-style figures, **not photoreal humans**; "ultra realistic" was pursued through detailed sets, materials, motivated lighting, reflections, fog, rain, filmic grade, bloom, grain, and sound design, not photoreal character assets. No external AI image/video models were used by instruction.
- Human performance is intentionally simplified: face expressions are static geometry (masks help hide this; unmasked faces are neutral/warm with fixed brows/eyes); no lip-sync (narration is voice-over); fingers are simple forms; team handoffs/contact are blocked and keyed, not IK-validated to sub-centimetre precision.
- 12 discrete scenes with 11 hard cuts, rather than a continuous camera flight. The narration runs about 2.8 words/s overall, slower than the 3.69 E3 median.
- The voice is a single stock Piper female voice, not a multi-voice cast. Synthetic prosody can be flat; alignment matched 139/144 words automatically.
- No human listening or real-time playback review was possible in this interface. No independent reviewer has signed off. Technical PASS ≠ subjective quality approval.
- Nothing was published; no analytics, retention or CTR can be known.

## Final 1080×1920 master QA (decoded after encode)

- File: `master/midnight_masks_bank_heist_v1.mp4` (149 MB; H.264 yuv420p + AAC 48 kHz stereo, fast-start). Silent copy: `master/midnight_masks_bank_heist_v1_silent.mp4`.
- Decoded QA: **PASS**, 1629/1629 frames, 54.300 s, 1080×1920, 30.0 fps, 0 black frames, 0 near-duplicate pairs, 100 % active transition pairs; audio −14.0 LUFS integrated, LRA 2.3 LU, true peak −2.0 dBTP; 57 captions, 0.50–1.60 s cards, 95.8 % runtime coverage; no failed checks (`master/qa/metrics.json`).
- Final `master/qa/phone.jpg`, `master/qa/shots_contact.jpg` and `master/qa/cuts_contact.jpg` were re-opened after this encode: the 12 midpoints, 11 cuts (4 frames either side) and 24 phone samples match the reviewed staging; shot 1, 5 and 11 show the post-preview doorway-glow / blocking-arm refinements. The summary/contact sheets cover decoded proxy frames and do not prove real-time playback or subjective quality.
- Final cover candidates regenerated from full-resolution frames: `master/covers/cover_a_they_skipped_the_cash.jpg`, `master/covers/cover_b_one_yellow_paper.jpg`.
- The full-resolution render was split across resumable per-shot jobs; all 12 shot folders were checked for exact expected frame counts (1629 total) before finishing. The silent cut is the same video stream with audio removed.
- Still not performed: human listening pass, owner playback on a phone, independent reviewer sign-off, any publication action.
