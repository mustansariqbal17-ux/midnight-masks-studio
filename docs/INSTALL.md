# Install & verify

## Tested target

- macOS on Apple Silicon (the film was produced on an Apple M4, 16 GB RAM, 30 fps EEVEE).
- Python **3.12.13** (3.10+ supported by the scripts; `uv` recommended).
- Blender **4.5.9 LTS** (EEVEE Next).
- FFmpeg/FFprobe **9.0.2** available from Homebrew in the reference environment.
- About **6 GB free disk** after models/renders; the full 1080×1920 render PNG sequence can be around 3.4 GB. The repository clone itself is about 110 MB; masters live in Releases.

## One command

```bash
./install.sh
```

The installer:

1. Creates `.venv` (using `uv` if available, otherwise a Python 3.10+ venv).
2. Installs the pinned Python dependencies in `requirements.txt` (Piper TTS, faster-whisper, NumPy, SciPy, Pillow, HuggingFace Hub).
3. Finds or downloads **Blender 4.5.9 LTS**. It checks common `/Applications` paths and `tools/blender/`, then downloads the official macOS dmg (~308 MB) and verifies its SHA-256 against the pinned checksum.
4. Downloads the local Piper voice `en_US-ljspeech-high` (~114 MB) from the public `rhasspy/piper-voices` repository and verifies its SHA-256. JSON config is downloaded alongside it. If `PIPER_MODEL_SRC` points to an existing `.onnx`, that is copied instead.
5. Prepares the local faster-whisper `base.en` model (about 282 MB) into `models/whisper`.
6. Checks FFmpeg/FFprobe, writes git-ignored `config.env` with `BLENDER_BIN` and `PYTHON`, and runs `scripts/check_setup.sh`.

No API keys, accounts or model credentials are installed. The exact included film does not need any AI service.

## Manual/offline variations

```bash
# Use an existing Blender executable and local copies of the models
BLENDER_BIN=/path/to/Blender \
PIPER_MODEL_SRC=/path/to/en_US-ljspeech-high.onnx \
WHISPER_MODEL_SRC=/path/to/faster-whisper-base.en-folder \
./install.sh
```

For a quick install into an existing environment, the relevant versions are in `requirements.txt`. Set `PIPER_MODEL` and `WHISPER_MODEL` environment variables to point at local copies if you do not want the default locations.

## Verify

```bash
./scripts/check_setup.sh
```

Expected final line: `SETUP CHECK PASSED`. The script checks Python imports, FFmpeg, Blender 4.5.9, the Piper model, the Whisper folder (warns if it will download on first use), the caption font, and the included story/timeline.

## Rebuild

```bash
./make_midnight_masks.sh --preview     # 540×960, 8 samples, ~10–15 min
./make_midnight_masks.sh --final       # 1080×1920, 10 samples, longer
```

`--final` builds the `.blend`, renders two resumable half-films in parallel, finishes, masters audio, decodes/QA-checks the final file, regenerates covers and the verified ZIP, and leaves a detailed `master/qa/metrics.json`. If interrupted, rerunning skips existing valid frames.

## Prerequisites for a NEW film

The included film is fully reproducible offline. Generating a **new** story with the studio's required director model needs the existing local Claude Code DeepSeek V4.1 Flash 1214 Max bridge (the same gateway used for this film). The helper is `scripts/deepseek_story.py`; it deliberately has no fallback. See `docs/AI_MODEL_AND_TOOLS.md`.

## Disk cleanup

Safe to remove after a render: `projects/city-bank-heist/renders/`, `renders_preview/`, `logs/`, `master/*.mp4` (if you have copies), `deliverables/`. Keep `bank_heist.blend`, audio stems, captions, QA JSON/contact sheets and the repo sources.

## Troubleshooting

See `docs/TROUBLESHOOTING.md` for the issues already encountered: Blender not found, Python version, Whisper download, Piper checksum, FFmpeg missing, out-of-memory/concurrency, fonts and render resume.
