# What's included (and what is not)

## Included in git

- All code needed to build the 12-scene Blender film and reproduce its exact output/timing:
  `projects/city-bank-heist/src/*.py`, `build_film.py`, `render_film.py`, `post_film.py`, `qa_film.py`, `voice_timeline.py`, `audio_build.py`, etc.
- Editable `bank_heist.blend` (12 scenes; 6.2 MB).
- Exact director output: `story.json`, `script.txt`, `timeline.json`, `beat_sheet.csv`.
- Final caption files: `master/captions.srt`, `master/captions.json` (57 cards).
- Audio: `audio/narration.wav`, `audio/mix.wav`, `audio/mix_master.wav`, separate `audio/stems/*.wav` (voice, music, SFX, ambience) and per-line WAVs.
- Review/QA evidence: `master/qa/metrics.json`, `phone.jpg`, `shots_contact.jpg`, `cuts_contact.jpg`, `cue_audit.json`, `audio_stems.jpg`; preview QA; `PREVIEW_REVIEW.md`, `EPISODE.md`, `REFERENCE_COMPARISON.md`, `STORYBOARD.md`, `CREDITS.md`, `TITLES_AND_DESCRIPTION.md`, `RETROSPECTIVE.md`.
- Two cover candidates (`master/covers/*.jpg`).
- The 540×960 preview MP4 (27 MB) and in-repo preview QA.
- The original studio helper kit (`studio/`, excluding the private archive), authored method docs (`docs/method/`), installer and environment scripts.
- Font licence and Piper model card/voice licence notice in `projects/city-bank-heist/licenses/` and `studio/resources/OFL-Baloo2.txt`.

## Included in GitHub **Releases**, not git

- `midnight_masks_bank_heist_v1.mp4` — 149 MB final master (1080×1920, 30 fps, H.264/AAC, 54.3 s).
- `midnight_masks_bank_heist_v1_silent.mp4` — 148 MB silent cut.
- `midnight-masks-city-bank-verified.zip` — 347 MB verified package with master/silent, captions, audio stems, blend, sources, licences and QA.

GitHub blocks files over 100 MB in normal git. The release assets are the same files produced by the local build, downloadable from the repository.

## Deliberately excluded

- **Private reference archive** from the original study library: videos, strips, frames, ASR transcripts, captions, scripts, separated audio, music and derived media. Not public and not ours to redistribute. The authored comparison notes and public IDs/time ranges are included.
- **Third-party style-kit code/assets** used only for early study; its README/text/assets include third-party copyrighted reference material. This repo does not vendor it.
- **API keys/tokens/secrets/personal account data**: none. `config.env` is generated locally and git-ignored.
- **Downloaded binaries/models**: Blender dmg/app, Piper `.onnx`, faster-whisper model, `.venv` and caches. Installer downloads them and verifies checksums where pinned.
- **Rebuildable massive data**: `renders/` (about 3.4 GB of 1629 PNGs), `renders_preview/`, logs, `.blend1`, intermediate MP4s and the local delivery ZIP. Rebuild with scripts.
- **Other projects** from the original workspace (lighthouse, race, experiments, private analytics, unrelated research): not part of this film and not included.
- **No claims** of published analytics, retention, CTR, revenue, human review, photoreal likeness or exact parity with any reference creator.

## Recreate the excluded generated media

```bash
./install.sh
./make_midnight_masks.sh --final
```

This regenerates PNG frames, master, silent cut, QA sheets, covers and the verified ZIP locally. It does not regenerate `story.json`; the exact included story/timeline are kept for reproducibility and to avoid a model call.
