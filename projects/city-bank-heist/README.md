# Midnight Masks — City Bank Heist

**An original 54.3-second vertical 3D animated short.** Four masked robbers crack City Bank at midnight and walk straight past every dollar — because safe-deposit box seven holds the original deed to a family bakery, hidden there by the bank president who forged the foreclosure. They stamp it with the bank's own vault seal, leave every dollar, and by sunrise City Bank has become **Mara's Bakery**.

> **Fiction.** Bank, people, documents, places and outcome are invented; nothing here is legal advice. This is an original public example film; see the repository root README and LICENSE.

## Watch / read

- **Final master (1080×1920, 149 MB):** [`midnight_masks_bank_heist_v1.mp4`](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v1.0.0/midnight_masks_bank_heist_v1.mp4) — 30 fps, H.264 yuv420p + AAC 48 kHz stereo, 1629 frames / 54.300 s.
- **Silent cut:** [`midnight_masks_bank_heist_v1_silent.mp4`](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v1.0.0/midnight_masks_bank_heist_v1_silent.mp4).
- **Verified package ZIP:** [`midnight-masks-city-bank-verified.zip`](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v1.0.0/midnight-masks-city-bank-verified.zip) (master, silent cut, stems, captions, sources, blend, QA; 347 MB).
- **In-repo preview (540×960, 27 MB):** [`preview/preview_540.mp4`](preview/preview_540.mp4).
- **Captions:** [`master/captions.srt`](master/captions.srt) and [`master/captions.json`](master/captions.json) (57 cards, 0.50–1.60 s).
- **Cover candidates:** [`master/covers/cover_a_they_skipped_the_cash.jpg`](master/covers/cover_a_they_skipped_the_cash.jpg), [`master/covers/cover_b_one_yellow_paper.jpg`](master/covers/cover_b_one_yellow_paper.jpg).
- **Review evidence:** [`PREVIEW_REVIEW.md`](PREVIEW_REVIEW.md), [`master/qa/metrics.json`](master/qa/metrics.json), [`master/qa/phone.jpg`](master/qa/phone.jpg), [`master/qa/shots_contact.jpg`](master/qa/shots_contact.jpg), [`master/qa/cuts_contact.jpg`](master/qa/cuts_contact.jpg), [`master/qa/cue_audit.json`](master/qa/cue_audit.json), [`master/qa/audio_stems.jpg`](master/qa/audio_stems.jpg).
- **Script & timing:** [`script.txt`](script.txt), [`story.json`](story.json), [`timeline.json`](timeline.json), [`beat_sheet.csv`](beat_sheet.csv).
- **Editable scene:** [`bank_heist.blend`](bank_heist.blend) — 12 scenes, one per beat, all procedural geometry and keyframes.
- **Sources:** [`src/`](src/) — scene kit, shot builders, voice timeline, audio synthesis, renderer, finisher, QA, covers, packaging.
- **Audio:** [`audio/mix.wav`](audio/mix.wav), [`audio/mix_master.wav`](audio/mix_master.wav), [`audio/stems/`](audio/stems/).
- **Production record:** [`EPISODE.md`](EPISODE.md), [`REFERENCE_COMPARISON.md`](REFERENCE_COMPARISON.md), [`RETROSPECTIVE.md`](RETROSPECTIVE.md), [`STORYBOARD.md`](STORYBOARD.md), [`CREDITS.md`](CREDITS.md), [`TITLES_AND_DESCRIPTION.md`](TITLES_AND_DESCRIPTION.md).

## Story beats & timing (30 fps)

| # | Shot | Frames | Time | What happens |
|---|---|---|---|---|
| 1 | skyline | 0–145 | 0.00–4.83 | Midnight City Bank in rain; four masked crew climb the fire escape; crane-in. |
| 2 | approach | 145–260 | 4.83–8.67 | Crew stride through the marble lobby past tracking cameras; staff raise hands. |
| 3 | vault_door | 260–383 | 8.67–12.77 | Giant round vault door swings open on cash pallets and a deposit wall; crew enters. |
| 4 | vault_cash | 383–501 | 12.77–16.70 | Crew ignores stacks of cash and heads along the wall to box seven. |
| 5 | cash_skip | 501–661 | 16.70–22.03 | One reaches for a bundle; the leader bars him, shakes his head, and points to the boxes. |
| 6 | box7 | 661–830 | 22.03–27.67 | Box seven opens; a glowing yellow deed slides out toward the masked leader. |
| 7 | deed | 830–955 | 27.67–31.83 | Macro deed (ORIGINAL DEED, MARA'S BAKERY, E. Vance, red wax seal) pulls back to masked eyes. |
| 8 | flashback | 955–1109 | 31.83–36.97 | Sepia “BEFORE THE HEIST”: Vance signs a foreclosure notice, bakery diorama, open vault box 7. |
| 9 | forged_mark | 1109–1217 | 36.97–40.57 | Top-down deed: red-circled forged signature and CITY BANK VAULT SEAL / OFFICIAL. |
| 10 | stamp | 1217–1336 | 40.57–44.53 | Brass stamp drives onto the deed (contact frame 1263), lifts; teal seal glows under it. |
| 11 | sunrise | 1336–1484 | 44.53–49.47 | VALID deed macro pulls back to owner in apron in front of MARA'S BAKERY at sunrise. |
| 12 | bakery | 1484–1629 | 49.47–54.30 | Cream-and-gold former bank lobby now a bakery; four unmasked owners walk out; OPEN flickers on; fade. |

Full script: `script.txt`. Exact word/caption/camera rows: `timeline.json`.

## How it was made (only the configured model + local tools)

1. **Story direction** — one request to the configured local DeepSeek V4.1 Flash 1214 Max gateway (first timed out at 155 s; a compact retry returned the 12 beats used in `story.json`). **No other AI model generated any script, image, video, voice or audio.** An initial read-only OpenRouter model-list/credit lookup happened during feasibility before the owner's "don't use other ai models" instruction; it was stopped immediately, and no OpenRouter/Flux/Gemini generation request was ever made.
2. **Voice & timing** — local Piper `en_US-ljspeech-high` voice, 12 lines synthesised at length_scale 0.92 (`src/voice_timeline.py`); local faster-whisper `base.en` word alignment (139/144 words matched; others interpolated); 57 Baloo 2 caption cards; master timeline 1629 frames.
3. **3D production** — original Python `bpy` kit (`bank_lib.py`, `setpieces.py`, `shots.py`) builds every mesh, material, sign, light, camera path and character rig; `build_film.py` saves the 12 scenes into `bank_heist.blend`.
4. **Render** — Blender 4.5.9 LTS EEVEE Next, 1080×1920, 10 samples, AgX Medium High Contrast, 30 fps, resumable PNG frames via `render_film.py`.
5. **Audio** — `audio_build.py` composes and renders an original 96 BPM spy/kitchen-swing score (D minor night theme → F major sunrise/bakery theme), rain/HVAC/vault ambience and 40+ synthesised Foley hits timed to picture; two-pass FFmpeg loudnorm makes the master. Stems stay separate.
6. **Finishing** — `post_film.py` applies a per-shot filmic grade, highlight bloom, vignette, grain, Baloo 2 outlined captions with pops, a sepia flashback grade and “BEFORE THE HEIST” tag, then streams H.264/AAC with fast-start.
7. **QA** — `qa_film.py` decodes every exported frame and the audio, checks frame count, resolution, fps, black/duplicate frames, motion activity, loudness, true peak and caption timing; builds phone, shot-midpoint and 11-cut contact sheets.

## Rebuild this film

From the repository root, once:

```bash
./install.sh
```

Then rebuild the full 1080×1920 master (resumable; reuses the included narration/timeline for the exact same film):

```bash
./make_midnight_masks.sh --final
```

Fast preview proof (540×960, 8 samples, ~10–15 min on Apple M4):

```bash
./make_midnight_masks.sh --preview
```

Manual staged commands from the repository root after `./install.sh`:

```bash
source scripts/env.sh              # loads .venv + BLENDER_BIN from config.env
cd projects/city-bank-heist
"$PYTHON" src/voice_timeline.py --reuse    # keep exact included timing; omit --reuse to regenerate voice/timing
"$PYTHON" src/audio_build.py
BANK_RES=1080x1920 BANK_SAMPLES=10 "$BLENDER_BIN" -b --factory-startup --python src/build_film.py
BANK_RES=1080x1920 BANK_SAMPLES=10 BANK_OUT="$PWD/renders" "$BLENDER_BIN" -b --python src/render_film.py
"$PYTHON" src/post_film.py --renders renders --out master/midnight_masks_bank_heist_v1.mp4 --silent-out master/midnight_masks_bank_heist_v1_silent.mp4
"$PYTHON" src/qa_film.py master/midnight_masks_bank_heist_v1.mp4 master/qa
"$PYTHON" src/make_covers.py renders
"$PYTHON" src/finalize_docs.py
"$PYTHON" src/package.py
```

`render_film.py` skips existing frame files, so an interrupted render resumes safely. Set `BANK_ONLY=1,2` to render a subset or `BANK_MAXF=10` for a quick test. Final raw frames (`renders/`) are intentionally not committed; the top-level script recreates them. For a different video, follow [`../../docs/NEW_VIDEO_GUIDE.md`](../../docs/NEW_VIDEO_GUIDE.md) and [`../../AGENTS.md`](../../AGENTS.md).

## Verification snapshot

- **Final decoded QA: PASS** — `1629` frames decoded / expected `1629`, `54.3` s, 1080×1920, 30.0 fps, h264; 0 black frames; 0 near-duplicate pairs; 100.0 % active transition pairs; median proxy luma 91.3/255.
- **Audio in final encode:** -14.0 LUFS integrated, LRA 2.3 LU, true peak -2.0 dBTP, aac 48000 Hz 2 ch.
- **Captions:** 57 cards, 95.8 % runtime coverage, 0.5–1.6 s per card, timing and ordering valid = True.
- **Per-shot proxy motion:** 01 skyline 5.92% med / 100.0% active; 02 approach 0.82% med / 100.0% active; 03 vault_door 2.88% med / 100.0% active; 04 vault_cash 6.62% med / 100.0% active; 05 cash_skip 3.62% med / 100.0% active; 06 box7 1.23% med / 100.0% active; 07 deed 2.58% med / 100.0% active; 08 flashback 5.35% med / 100.0% active; 09 forged_mark 6.02% med / 100.0% active; 10 stamp 7.56% med / 100.0% active; 11 sunrise 11.07% med / 100.0% active; 12 bakery 1.12% med / 100.0% active.
- **Largest decoded picture changes (s, mean luma delta proxy):** [[27.67, 102.8], [49.47, 95.6], [36.97, 90.3], [44.53, 87.2], [4.83, 80.2], [8.67, 76.1], [40.57, 64.3], [31.83, 62.0], [12.77, 44.9], [16.7, 43.9], [22.03, 38.4], [45.67, 30.4]] — these include the designed cuts plus the stamp/box reveals.
- **Failed checks:** [].
- **Evidence files:** `master/qa/metrics.json`, `master/qa/phone.jpg`, `master/qa/shots_contact.jpg`, `master/qa/cuts_contact.jpg`, `master/qa/cue_audit.json`. QA is an automated file/technical gate plus still-frame review — not an independent human artistic sign-off.

Technical QA PASS only proves the file is well-formed and the planned checks ran. It is **not** a human/artistic review. See `PREVIEW_REVIEW.md` for timecoded observations, corrections, and remaining limitations (notably stylised marionette-like 3D characters rather than photoreal humans, simplified facial performance, synthetic single-voice narration, and no listening/playback pass in this interface).

## Licences & disclosure

See [`CREDITS.md`](CREDITS.md) and [`licenses/`](licenses/). Story/script generated via the configured DeepSeek route; voice is synthetic Piper LJSpeech (public-domain LJSpeech dataset, local model card); captions use OFL Baloo 2; all visuals, music and Foley are original procedural work. Blender 4.5.9 LTS and FFmpeg 9.0.2 are tools. No reference media or third-party channel assets are included in the outputs or package.
