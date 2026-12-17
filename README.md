# Midnight Masks Studio

**A complete, installable local studio for original cinematic vertical 3D Shorts — with the full reproducible production of _Midnight Masks: City Bank Heist_.**

Four thieves ignore a fortune to recover the evidence that will return a bakery to its owners.

**[Watch the performance edition](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v2.0.0/midnight-masks-v2.mp4)** · [Release and edit kit](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/tag/v2.0.0) · [Rebuild instructions](docs/RELEASE_NOTES_v2.0.0.md) · [Workflow for every new Short](docs/PERFORMANCE_STANDARD.md)

After setup, run `./make_performance.sh` for the current version. The workflow below documents the original v1 film.

This repository is the actual production kit used to make that film, packaged so another coding agent can install it, rebuild the exact film, or make a new original film with the same standards.

> **Fiction.** Everything here is original. No reference-channel footage, characters, scripts, voices, music, images or archive material is included. Nothing in this repository is legal advice.

## Quick start

```bash
git clone https://github.com/mustansariqbal17-ux/midnight-masks-studio.git
cd midnight-masks-studio
./install.sh
./make_midnight_masks.sh --preview     # fast proof
./make_midnight_masks.sh --final       # full master + QA + verified ZIP
```

Then tell your coding agent: **“make Midnight Masks”** or **“rebuild this video”**. `AGENTS.md` contains the mandatory instructions. For a new film, say: **“make an original short about …”** and the agent follows `docs/NEW_VIDEO_GUIDE.md`.

Requirements: macOS Apple Silicon tested, Python 3.10+ (or `uv`), FFmpeg/FFprobe, and about 6 GB free disk. `install.sh` downloads Blender 4.5.9 LTS (~308 MB), the local Piper voice (~109 MB) and the local faster-whisper base.en model (~282 MB), verifies the pinned Blender/Piper checksums, and creates `.venv`. No API keys or cloud media models are needed to rebuild the included film.

**[Watch the final master](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v1.0.0/midnight_masks_bank_heist_v1.mp4)** · [silent cut](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v1.0.0/midnight_masks_bank_heist_v1_silent.mp4) · [verified package](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v1.0.0/midnight-masks-city-bank-verified.zip) · [preview in repo](projects/city-bank-heist/preview/preview_540.mp4)

## The included film

| | |
|---|---|
| Duration / frames | **54.300 s**, 1,629 frames at 30 fps |
| Delivery | 1080×1920 H.264 yuv420p + AAC 48 kHz stereo, fast-start |
| Story | 12 original beats / 144 words, written by the configured **DeepSeek V4.1 Flash 1214 Max** director |
| Visuals | 12 procedural Blender 4.5.9 EEVEE scenes, original sets, characters, materials, camera paths and keyframes |
| Voice | local Piper `en_US-ljspeech-high`; local faster-whisper alignment (139/144 words automatic) |
| Captions | 57 Baloo 2 outlined cards, 0.50–1.60 s, 95.8% speech coverage |
| Music/SFX | original procedural 96 BPM score + rain/HVAC/vault ambience + 40+ synthesized Foley cues, all own-work |
| QA | decoded PASS: 0 black frames, 0 near-duplicate pairs, 100% active pairs, **−14.0 LUFS**, **−2.0 dBTP** |
| Master | [GitHub release asset](https://github.com/mustansariqbal17-ux/midnight-masks-studio/releases/download/v1.0.0/midnight_masks_bank_heist_v1.mp4) (149 MB; GitHub's git file limit is why the masters live in Releases) |

Everything about the finished film, including its full source scripts, editable `.blend`, preview, contact sheets, review notes and a verified ZIP, is in [`projects/city-bank-heist/`](projects/city-bank-heist/).

## What’s inside

- **`install.sh`** — reproducible one-time setup: Python venv, dependencies, Blender, local voice, local ASR model, fonts, config.
- **`make_midnight_masks.sh`** — rebuild exact film; `--preview` for a fast proof, `--final` for 1080×1920 master + QA + covers + package.
- **`AGENTS.md` / `CLAUDE.md`** — the agent contract: model rules, workflows, quality gates, reporting and privacy.
- **`docs/`** — install guide, exact session recipe, agent playbook, new-film guide, AI/tool disclosure, references/style notes, repository map, troubleshooting and authored studio method notes.
- **`projects/city-bank-heist/`** — complete film: `src/` scene kit and pipeline, `story.json`, `timeline.json`, caption files, audio stems, `bank_heist.blend`, preview, QA evidence, covers, `EPISODE.md`, `PREVIEW_REVIEW.md`, `REFERENCE_COMPARISON.md` and credits.
- **`studio/`** — reusable studio helper kit and production manuals (the private 152-video reference archive is deliberately excluded).
- **`scripts/`** — environment loader, install verifier and optional DeepSeek story helper for new films.

## What is deliberately not in the repository

- **No private reference archive** — no Ricks Clips videos, frame strips, ASR transcripts, captions, music or copied assets. The repo does include the authored comparison notes, public video IDs/time ranges and what was learned; it does not include the media. See [`docs/REFERENCES_AND_STYLE_NOTES.md`](docs/REFERENCES_AND_STYLE_NOTES.md).
- **No secrets or personal data** — no API keys, auth tokens, `.env`, `config.env`, model files, credentials or user account data. `install.sh` generates a local git-ignored config.
- **No huge rebuildable artefacts** — no raw 3,000+ frame render sequences, render logs, Blender backups or `renders_preview/`. Run the build script to recreate them. The finished master, silent cut and verified package are in **Releases**.
- **No third-party style-kit binary/assets** — external creative references are cited and linked, not vendored.

See [`docs/REPOSITORY_MAP.md`](docs/REPOSITORY_MAP.md) and [`docs/WHAT_IS_INCLUDED.md`](docs/WHAT_IS_INCLUDED.md) for the exact inventory.

## The model and tools

Only the configured local **DeepSeek V4.1 Flash 1214 Max** gateway was used for creative direction/script. No other AI model was used for content, and no cloud image/video/TTS generation call was made. The film’s visuals, audio, captions and QA are local Blender/Python/Piper/FFmpeg work. Complete details, versions and limitations: [`docs/AI_MODEL_AND_TOOLS.md`](docs/AI_MODEL_AND_TOOLS.md).

A new film needs the configured local Claude Code DeepSeek Max bridge; if it is unavailable, stop — never switch models. The included film can be rebuilt entirely offline after `install.sh` (models are downloaded once during install).

## Honest limitations

The result is **cinematic procedural 3D**, not photoreal live action. The characters are stylised marionette-like rigs; faces are simple, there is no lip-sync, and hands/interactions are keyed rather than full IK/mocap. The narration is a single synthetic stock voice. There is **no human listening pass or independent artistic sign-off** recorded here, and the automated QA gate is not a substitute for either. See [`PREVIEW_REVIEW.md`](projects/city-bank-heist/PREVIEW_REVIEW.md) for the timecoded review and limitations.

## Licence

Original code, documentation and film content: **MIT** — see [`LICENSE`](LICENSE). Third-party tools, font, voice model and dependencies keep their own licenses; see [`projects/city-bank-heist/CREDITS.md`](projects/city-bank-heist/CREDITS.md) and `licenses/`. No reference media is distributed.
