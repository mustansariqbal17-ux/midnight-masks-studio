# Troubleshooting

## `Blender missing` / `Blender executable not found`

- Run `./install.sh` (downloads/verifies Blender 4.5.9 LTS for macOS).
- Or set `BLENDER_BIN` to the full executable path:
  ```bash
  BLENDER_BIN="/Applications/Blender.app/Contents/MacOS/Blender" ./install.sh
  ```
- Check `"$BLENDER_BIN" --version`. It must be 4.5.x; the code uses Blender 4.5 EEVEE Next APIs.

## Python errors on `import numpy/scipy/piper_tts/faster_whisper`

- Use the repo venv: `source scripts/env.sh; echo "$PYTHON"`.
- Re-run `uv pip install --python .venv/bin/python -r requirements.txt` (or `pip install ...`).
- The command-line system Python on macOS may be 3.9; it is too old. Use `uv` or Python 3.10+.

## Whisper model download fails

- `voice_timeline.py` attempts a local model folder first, then one faster-whisper download into `models/whisper`.
- For offline install, copy a `Systran/faster-whisper-base.en` snapshot folder and use:
  ```bash
  WHISPER_MODEL=/path/to/base.en-folder ./install.sh
  ```
  The folder needs `model.bin`, `config.json`, `tokenizer.json`, `vocabulary.txt`.
- No other ASR model is substituted by the scripts.

## Piper model checksum mismatch

- The installer verifies SHA-256 `5d4f08ba...c029a` for the ONNX. Delete the partial file under `models/piper/en_US-ljspeech-high/` and rerun. For offline use, set `PIPER_MODEL_SRC=/path/to/en_US-ljspeech-high.onnx`.

## DeepSeek director fails/timeout

- The story helper uses the configured local Claude Code bridge and model `DeepSeek V4.1 Flash 1214 Max` only. Start/repair that local gateway; do not switch models.
- Rebuilding the included film does **not** need the gateway—the story is included.
- A 155 s timeout occurred on the first, longer request in the original session; a compact retry succeeded. If your gateway returns no output, keep the model fixed and report the blocked step rather than silently retrying another model.

## `ffmpeg`/`ffprobe` missing

```bash
brew install ffmpeg
```
The environment was built with FFmpeg 9.0.2; newer builds should work. The pipeline needs `loudnorm`, `libx264` and `aac`.

## Render finished but `post_film.py` says a frame is missing

- All 1,629 expected paths must exist under `projects/city-bank-heist/renders/shot_XX/f_####.png`.
- Run the render script again: it skips valid files and renders missing ones. Do not mix resolutions in one render folder.
- For a fresh style/timing change, use a new render directory rather than mixing old frames.

## Out of memory / too slow

- Recommended final route: two parallel Blender jobs (the `make_midnight_masks.sh --final` split) on Apple M4/16 GB. Each process loads one scene at a time and saves PNGs.
- Close other heavy apps. Do not run a third render job plus extra Blender UI; GPU contention slows the whole build.
- For a quick check, set `BANK_MAXF=10` and `BANK_ONLY=1` on `render_film.py` or use `--preview`.

## Blender says `Not freed memory blocks ...` on exit

This is a harmless Blender shutdown warning in some background builds; check `A_EXIT/B_EXIT` and `SHOT_DONE` lines and confirm the expected PNG count instead.

## Captions are in the wrong place on another phone size

- Captions are rendered into a 1080×1920 frame with per-shot y positions in `src/post_film.py` (`CAP_Y`). Re-check `master/qa/phone.jpg`.
- Fonts: `studio/resources/Baloo2-ExtraBold.ttf` is bundled (OFL). The Blender signs additionally use macOS system fonts; on Linux, set equivalent font paths if you extend those sets.

## Large files will not push to GitHub

- GitHub rejects files >100 MB. Keep MP4 masters/ZIP in **Releases**; `.gitignore` already excludes local renders, deliverables and `master/*.mp4`.
- The included preview (27 MB) and WAV stems are under the limit, but do not add raw PNG sequences.

## Do not

- Do not lower QA thresholds to get a PASS.
- Do not commit a reference archive, generated model, token, `config.env`, `.venv`, or personal paths.
- Do not publish/upload without the owner's explicit permission.
