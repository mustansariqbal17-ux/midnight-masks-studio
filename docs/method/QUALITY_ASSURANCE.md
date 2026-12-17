# QUALITY ASSURANCE SYSTEM

**Two layers:** automated measurable gates (run by `analysis/` scripts and the pipeline's `qa` module) and human review checklists (stills, listening, legality). Scores 0–100 per category; **critical failures cannot be hidden by a high overall score** — any critical failure forces FAIL and a re-render of the affected shots.

---

## 1. Scoring model
- 24 categories, each scored 0–100 by rule (automated where possible, manual otherwise).
- **Overall score** = weighted mean (weights below). **Verdict:** PASS if overall ≥ 85 AND no category < 65 AND zero critical failures; CONDITIONAL if overall 75–84 or one category 50–64; FAIL otherwise.
- **Critical failures (auto-FAIL regardless of score):** any of CF-1…CF-12 in §4.

## 2. Categories, measurement, thresholds

| # | Category | Weight | How measured | Target (reference-derived) | Score 100 | Score 0 |
|---|---|---|---|---|---|---|
| 1 | Character consistency | 6 | visual stills per shot + CastSpec hash diff + face tint scan | same palette/outline/head ratio all video; faces paper-white (ΔE ≤ 2) | zero deviations | any identity drift/tinted face |
| 2 | Natural movement | 6 | manual action reel review + expression cadence log | acting reads as motivated; expression changes 0.3–0.8 s in dialogue; no beat-bouncing; idle never sole motion | every clause acted | repeated procedural wiggle |
| 3 | Character–object interaction | 6 | per-event frame strips (grab/contact/release) | hand on prop at grab frame ±1; no hover; grip maintained until release | 100% contacts clean | any floating held prop |
| 4 | Physics correctness | 5 | events log + strips | ballistic arcs, bounces decay, cloth settles, no impossible motion | all events plausible | objects teleport/float |
| 5 | Ground contact | 5 | automated foot-pixel vs ground line | stance foot within ±2 px; zero foot sliding on 3 sampled contacts/cycle | 100% | visible sliding/penetration |
| 6 | Facial expressions | 5 | expression timeline vs transcript meaning + stills | expression matches line; brows visible; mouth flaps on quoted lines only | all beats matched | blank/contradictory faces |
| 7 | Camera continuity | 6 | motion summary (`analysis/motion.py`) + strips | camera-moving 75–92%; push-in 40–65%; roll 25–45%; no teleport except designed transitions | all in band | parked camera / random cuts |
| 8 | Camera clipping | 6 | automated clearance scan + every frame review | zero wall/ceiling/prop/character penetrations; no void/seam visible | zero | any frame inside geometry |
| 9 | Object clipping | 5 | automated capsule/prop checks + strips | no body/limb through solids or props; no hand through face | zero | any penetration |
| 10 | Environment detail | 6 | stills + set checklist | all 4 depth layers; ≥8 props exterior / ≥5 interior; ≥1 ambient life; 2–6 signage; ground textured | rich, no empty corner | flat/empty sets |
| 11 | Visual composition | 5 | middle-frame stills per shot | subject readable; scale alternation; rule-of-thirds/centred; captions clear; no cropped face/hat-only | every shot composed | empty/over-zoomed frames |
| 12 | Motion density | 6 | `analysis/motion.py` | any-motion ≥95%; local ≥91%; moving area ≥30%; dead ≤4.5%; longest dead ≤0.7 s | all exceeded | <85% motion |
| 13 | Dead frames | 4 | same | dead ≤4.5%; no dead stretch >0.7 s | ≤1% | >10% |
| 14 | Lighting quality | 5 | visual summary + stills | brightness 0.55–0.65 (night 0.35–0.45); sat 0.40–0.50; contrast 0.17–0.22; key/fill/rim present; DOF on subject; no face tint; no flicker | all in band | murky/blown/tinted |
| 15 | Caption accuracy | 6 | card text vs script diff; transcript read-back | 100% words appear once, correctly spelled; zero homophones; sync ±1 frame | 100% | any missing/wrong word |
| 16 | Caption safe zones | 4 | caption geometry (white-row profile) | centre y 1250–1310/1920; within 10% side margins; bottom 12% free; not over eyes/label | in band | off-screen/UI overlap |
| 17 | Audio synchronization | 6 | events vs audio cue sheet + listening | 100% impacts/footsteps within ±2 frames; hard cuts/caption changes on words; no drift | perfect | visible desync |
| 18 | Voice clarity | 5 | listening + transcript WER | 0 mispronunciations; intelligible on phone speaker; no clipped words/splices | clean | clipped/unintelligible |
| 19 | Music balance | 4 | Demucs/ebur128 on final | bed 14–20 dB under voice; present ≥85% runtime; mood shift at twist; no loop seam | in band | bed masks voice |
| 20 | Render artifacts | 5 | frame inspection at 100% + 50% | no aliasing shimmer, banding, ghost frames, dissolve ghosts on faces, compression blocking, dropped frames | none | visible artifacts |
| 21 | Narrative consistency | 5 | script vs shot list vs final | every clause has action + camera; setup pays off; no story contradictions; ending = spectacle + reaction/sign; tail ≤0.5 s | all clauses served | dangling setup |
| 22 | Mobile viewing experience | 4 | 360-px-wide review of 6 stills + audio on phone speaker | readable faces/captions/signs at phone size; audio intelligible; safe zones respected | excellent | unreadable |
| 23 | Content originality | 5 | similarity check vs reference transcripts/titles/characters + asset manifest | original story/script/cast/design; no reference names/characters/branding; no copied sentences | fully original | derivative |
| 24 | Asset licensing | 6 | manifest vs licences | every font/music/SFX/voice/texture has licence entry; no unlicensed or reference-channel assets | 100% | missing licence |

Weights sum to 125; normalise (overall = Σ weight×score / Σ weight).

## 3. Automated gate (must pass before any full render on a preview, and again on final)
Run on a low-res preview of the whole video (same timing as final):
| Check | Threshold | Script |
|---|---|---|
| Anything moving | ≥ 95% of frames | `motion.py` residual/camera per frame |
| Local (non-camera) moving | ≥ 91% | same |
| Dead frames | ≤ 4.5% | same |
| Longest dead stretch | ≤ 0.7 s | same |
| Mean moving area | ≥ 30% of non-caption pixels | same |
| Composition change interval | ≤ 2.2 s (events+1) | `events.py` histogram detector |
| Hard cuts | 0–2 total (Oct grammar) or on-word only (Nov grammar) | `events.py` + word alignment |
| Camera-moving / push-in / roll | within bands in CAMERA doc §4.2 (advisory for pass, scored) | motion summary |
| Captions geometry | y 1250–1310; centre ±10 px; 1–2 words/card; 100% script coverage | `visual.py` caption rows + cards.json |
| Colour | brightness 0.55–0.65; sat 0.40–0.50; contrast 0.17–0.22 | `visual.py` |
| Flashes | ≤1 (only literal light) | `visual.py` |
| Audio loudness | −14 ±0.5 LUFS; TP ≤ −2 dBTP; LRA ≤ 3.5 | ffmpeg ebur128 |
| Stem balance | voice ≈ −17 LUFS; bed-under-voice 14–20 dB; SFX 7–10 /10 s; peaks −15…−6 dB rel voice | Demucs+pyloudnorm or mixer-stem measurement |
| Ending | last-word-end to program end ≤ 0.5 s; first word ≤ 0.05 s | words.json + duration |
| Script | 170–240 words; wps 3.4–3.9; max pause ≤ 0.7 s | words.json |

Commands (existing analysis code): `python motion.py <preview> out.npz`, `python events.py <preview> out.json`, `python visual.py <preview> out.json`, `python audio.py <id>` (after stems), `python summarize.py`; a thin `qa_gate.py` wrapper is to be written with thresholds from `specs/quality_thresholds.json`.

## 4. Critical failures (auto-FAIL, no score rescue)
- **CF-1** Any frame with an empty set, missing character where one is scripted, or unintelligible subject.
- **CF-2** Any camera penetration through a wall, ceiling, floor, prop or character head (frame inspection + clearance scan).
- **CF-3** Any visible character–object clipping (limb through body/prop, hand through face) at a contact frame.
- **CF-4** Floating held/attached object; broken joint (elbow/knee kink >175° or hyperextension); foot sliding >4 px/frame on a stance foot.
- **CF-5** Caption word missing, duplicated or wrong; caption off-screen or under YouTube UI; a clipped/truncated narration word.
- **CF-6** Audio–video desync >2 frames on a visible impact or cut; audio clipping (TP > −0.1 dBFS); voice buried (bed < 8 dB under voice).
- **CF-7** Derived content: script/story/character/design/voice/audio copied or closely imitating the reference channel or any third-party IP.
- **CF-8** Missing asset licence for any shipped music/SFX/font/voice.
- **CF-9** Tinted faces or grade bleed on characters (paper-white rule violated).
- **CF-10** Motion gate failure: dead frames > 8% or longest dead > 1.2 s, or composition held > 3.5 s.
- **CF-11** Render artifacts on >2 consecutive frames (ghost dissolve on faces, black/blank frames, dropped frames, severe aliasing).
- **CF-12** Contradictory story: an on-screen caption/sign contradicts the spoken narration or the established setup is dropped.

## 5. Manual review workflow
1. **Design gate:** approve cast sheet, style board, set blocking stills before building.
2. **Stills gate:** after every set/shot is built, render the **middle frame of every shot**; assemble a contact sheet; review with the 11-point visual checklist (subject, face visible, expression meaningful, no empty/cropped/hat-only, no over-zoom, prop present, background life, signage correct, captions clear, lighting preset, composition balance).
3. **Animatic/preview gate:** half-res preview through automated gate + watch on phone; listen on phone speaker and earbuds.
4. **Final QA:** full automated report + scorecard + critical-failure scan + 360-px mobile checks + originality/licence audit.
5. **Sign-off:** the QA report is included in the delivery package; the user authorises any publishing.

## 6. Reference statistics are guidance, not a target to game
The measured numbers describe what the reference consistently achieves; exceeding them with meaningless motion (jitter, random camera shake, FX spam) fails categories 2, 6, 10, 11 and 21 by review even if the motion gate passes. The rule is: **every movement must be motivated by the narration and the acting.**

## 7. Report template
```
QA REPORT — <slug> vN — <date>
Automated: motion {any%, local%, dead%, longest, area%} | comp {events, avg s, cuts} | colour {bright, sat, contrast} | captions {coverage 100%, y px} | audio {LUFS, TP, LRA, voice, bed Δ, hits/10s} | tail s
Manual: shots reviewed X/X | stills issues: … | listening notes: …
Score: overall NN.N | lowest category: name NN | critical failures: none
Verdict: PASS / CONDITIONAL / FAIL → actions: …
```
