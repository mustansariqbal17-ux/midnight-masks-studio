# How Midnight Masks was made — exact session recipe

This is the chronological engineering/creative recipe used to produce the included film on the owner's Mac.

## 1. Studio discovery and route choice

The repair working copy preserved the original workspace untouched:
- `studio/START.md`, `SHORTS_MASTER.md`, `V2_METHOD.md`, `PERFORMANCE_GATE.md` and the historical Blender code references.
- A bundled **Blender 4.5.9 LTS** app.
- Local Piper LJSpeech High voice, faster-whisper base.en, FFmpeg and the Baloo 2 OFL font.
- The repair copy contained no `NEXT_FILM.md` and no `last_ice_v2` project, so the documented 3D route was adapted to this new original brief instead of pretending those files existed.

The owner's brief was “a city bank robbery, ultra realistic, same quality as Ricks Clips.” That was translated into: a tight, original **heist story with a twist**, dense 3D sets, moving cameras, filmic night lighting, rain/glass/brass/marble, a macro prop reveal, and layered sound — not copying any reference creator's story or assets. No external image/video generation was allowed.

## 2. Story direction with the configured DeepSeek model only

The local Claude Code bridge exposed `DeepSeek V4.1 Flash 1214` at `effort: max`, upstream `deepseek/deepseek-v4.1-flash`. `studio/direct.py` locates that bridge, selects the **exact** model and calls it with `claude --bare -p --tools "" --no-session-persistence --model <bridge id> --effort max`.

- First compact-director request: **timeout at 155 s**, no output.
- Second, shorter schema: **116 s**, returned title plus 12 beats / 144 words:

> *Midnight, City Bank, and four silent masks climb toward the vault.* …through the vault, box seven, the deed, the forged signature and the bank seal, to *“The masks walk out as owners, and the bakery opens for business.”*

The resulting `story.json` is preserved exactly; no other model was used. The second request was not an automatic infinite retry; only one compact retry was made, consistent with the no-fallback rule. A read-only OpenRouter metadata lookup happened earlier during feasibility before the owner explicitly said “don't use other ai models”; it was stopped and no generation was made.

**Story structure:** immediate in-vault hook → crew ignores cash → safe-deposit box 7 → original deed → flashback forgery → bank's own seal → brass stamp → VALID deed at sunrise → bank becomes Mara's Bakery. The ending was designed first; the final image (vault door becomes walk-in freezer) answers the opening.

## 3. Local narration and caption timing

`projects/city-bank-heist/src/voice_timeline.py`:

- Piper `en_US-ljspeech-high`, `length_scale=0.92`, `noise_scale=0.45`, `noise_w_scale=0.55`.
- Each of the 12 lines synthesized separately, silence-safe edge trim, resampled from 22.05 kHz to 48 kHz, peak-normalized to 0.72.
- Master clock at 30 fps: lead 10 frames, gaps 6–9 frames, tail 30; **1,629 frames / 54.300 s**.
- Local faster-whisper `base.en` matched **139/144** words; the remaining 5 were interpolated from neighbouring anchors.
- 57 caption cards grouped at 1–3 words with a minimum ~0.5 s hold, Baloo 2 outlined white text with a pop; per-shot y positions keep macro documents readable.
- Narration stem: `audio/narration.wav`; 12 line WAVs retained.

## 4. Procedural 3D production

All geometry/materials/characters are authored in Python; no downloaded meshes, textures, HDRIs, images or models.

- `src/bank_lib.py` — material shell (Principled + procedural node materials), mesh primitives, text/sign helper, cameras, lights, rain, city skyline, character rig (torso/head/arms/legs, balaclava, suits, aprons, chef caps), props, banknote pallets, framed art, streetlamp, window walls.
- `src/setpieces.py` — round vault door (hinge, bolts, wheel, porthole), steel opening frame, deposit-box wall with a focus box and working door, CCTV, van/sedan, night/sunrise City Bank exterior (marble columns, big glass entrance, sign, fire escape, wet street, neon neighbours, skyline, rain, lamp pools), marble lobby, bakery conversion, pastry case, bread/croissants.
- `src/shots.py` — 12 scenes and all animation/camera logic:
  1. `skyline` — four masked crew climb a fire escape; crane-in; rain.
  2. `approach` — retreating dolly as crew enters the lobby; CCTV pan.
  3. `vault_door` — steel door swings open on cash stacks/deposit boxes.
  4. `vault_cash` — crew crosses past cash to box 7; warm/cool split.
  5. `cash_skip` — reach/hover, leader bars, head shake, walk away; loose bills.
  6. `box7` — box door opens, glowing deed slides out.
  7. `deed` — macro deed pulls back to masked eyes.
  8. `flashback` — sepia Vance signing/forgery, bakery diorama, vault box.
  9. `forged_mark` — overhead forged signature + bank seal.
  10. `stamp` — gloved hand drives a brass stamp down (contact local f46 / global frame 1263), seal pops.
  11. `sunrise` — VALID deed macro craned out to the former bank, now Mara's Bakery, sun peeking left.
  12. `bakery` — owners walk out in aprons; OPEN neon pops; pastry case, bunting, WALK-IN FREEZER; end fade.

Camera motion is analytically baked per frame (`bake_camera`) with Beziers/lerps, subtle hand-held sine and roll. Character poses are keyed per frame; contact/handoffs are approximate by design (not IK/mocap).

**Set construction scale:** 12 scenes, ~4,500+ objects, procedural marble/asphalt/brick/brass/steel/leather/cash/paper materials, volumetric fog/rain, reflective wet floors, AgX Medium High Contrast, EEVEE Next.

## 5. Original audio

`src/audio_build.py` synthesizes all audio from numpy/scipy (no samples, no downloads):

- 96 BPM night score in D minor with electric-piano chords, plucked bass, pizzicato answers, soft kicks/rims, hi-hats and pads.
- Flashback section: low tremolo strings and brass; sunrise/bakery shifts to a bright F major theme with glockenspiel/bells and day bass.
- Rain/fire-escape clangs in the exterior; lobby HVAC; vault low hum/sconce; flashback clock/paper/pen; sunrise birds/paper; bakery café air, coffee hiss, door jingles.
- Foley cue timings follow picture: vault hinge/lock, box latch/deed slide, glove stop, brass stamp impact at 42.10 s, neon zap at ~51.94 s, register ding.
- Voice active RMS about −17 dBFS; music bed about 17.7 dB below active speech; SFX peak −6.9 dBFS; ambience low. Two-pass FFmpeg loudnorm to **−14 LUFS / TP −2.5 target**; final AAC measured **−14.0 LUFS, −2.0 dBTP**.
- Stems: voice, music, SFX, ambience; mix/master retained.

## 6. Render and finish

- `src/build_film.py` builds 12 Blender scenes into `bank_heist.blend` in ~12 s (geometry, cameras, animation, output paths).
- Preview pass: 540×960, EEVEE Next 8 samples, 1,629 frames, two resumable groups → QA pass, reviewed contact sheets.
- Final pass: 1080×1920, 10 samples; two parallel Blender jobs 1–6 and 7–12 (plus temporary helper jobs for shot 6/5 to keep the slow shot-1 job from bottlenecking); every expected frame count checked before finishing. Final render folder ~3.4 GB of PNGs.
- `src/post_film.py`: per-shot LOOK grade, exposure/contrast/saturation/tint, highlight bloom screen blend, vignette, film grain, end fade; flashback sepia + `BEFORE THE HEIST` tag; captions with pop; H.264 yuv420p CRF 16 medium + AAC 192 kbps stereo fast-start. Post/encode took ~215 s; final master 149 MB.
- `src/qa_film.py`: decodes every frame at 108×192, checks 1,629 frames, 1080×1920, 30 fps, black/duplicate frames, active motion, shot medians, audio loudness/true peak, caption coverage; generates phone/shots/cuts contact sheets. Verdict **PASS** with 0 black frames, 0 duplicate pairs, 100% active pairs, 57 captions (0.50–1.60 s, 95.8% coverage), −14.0 LUFS / −2.0 dBTP.
- Covers: two 1080×1920 candidates from final frames.

## 7. Defects found and corrected (the important engineering history)

1. **Vault interior hidden behind a solid bezel disc** → replaced with a torus/ring bezel; cash and boxes visible.
2. **Cash pallets looked like wrapped cases** → darker cash material, narrow straps instead of full white layer sheets; raised floor roughness to remove a giant reflected light blob.
3. **Climbers washed pale/invisible against the facade** → reduced dedicated climb lights, shifted framing tighter on the fire escape.
4. **Box 7 paper blank/overexposed; wrong hand raised** → parented DEED/title/wax seal to the sliding paper, reduced emission, switched to the arm aligned with box 7.
5. **Flashback overexposed and noisy** → cut light powers ~4×, calmer panel wall, larger notice typography, closer camera.
6. **Stamp seal text 100× wide/overlapping** → width-scaled text was created under a 0.01-scaled parent; moved the parent scale assignment after child creation, removed overlapping labels, moderated glow.
7. **Bakery finale blown out, sign hidden, crew tiny, OPEN always lit** → ~3–4× lower lights, sign narrowed inside columns, far pendants removed, freezer vault/plaque repositioned into view, pastry case scaled/moved left, crew brought forward, OPEN keyed via object scale + material + spill with flicker.
8. **Sun hidden behind tower / flat dark sky** → moved sun in front of skyline into the visible gap left of the tower, brightened sky.
9. **Doorway glow clipping** → lowered bank door emission after preview; verified in final full-res stills.
10. **Caption flicker** → first pass had 78 cards down to 0.20 s; regrouped to 57 cards, minimum 0.50 s and 95.8% coverage.
11. **CGI vs “ultra realistic” honesty** → kept the strongest local procedural cinematic look; documented that characters are stylised, not photoreal humans.

## 8. What was not done

- No human listening pass, real-time playback review in the build interface, or independent artistic sign-off.
- No photoreal human asset, facial blendshapes, lip-sync, mocap or production-grade cloth/hair simulation.
- No publication or upload before this GitHub repository; analytics/retention/CTR/revenue remain unknown.
- No other AI generation model or cloud media service.
