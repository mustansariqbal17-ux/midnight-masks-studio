# Midnight Masks Studio — v1.0.0

The complete local production kit for **_Midnight Masks: City Bank Heist_** — a 54.3-second original vertical 3D Short — plus the reusable 3D studio, install/rebuild automation, agent instructions, editable Blender file, source code, audio stems, QA evidence and documentation.

## Release assets

- **`midnight_masks_bank_heist_v1.mp4`** — 1080×1920, 30 fps, 1,629 frames / 54.300 s, H.264 yuv420p + AAC 48 kHz stereo. Final decoded QA: PASS; −14.0 LUFS, −2.0 dBTP, 0 black/duplicate frames.
- **`midnight_masks_bank_heist_v1_silent.mp4`** — same picture, no audio.
- **`midnight-masks-city-bank-verified.zip`** — master, silent cut, captions, audio stems, editable `.blend`, source and QA.

## Start here

```bash
git clone https://github.com/mustansariqbal17-ux/midnight-masks-studio.git
cd midnight-masks-studio
./install.sh
./make_midnight_masks.sh --preview     # fast proof
./make_midnight_masks.sh --final       # full master + QA + covers + verified ZIP
```

Then tell your coding agent **“make Midnight Masks”** or **“rebuild this video.”** It reads `AGENTS.md` and should not need any further instructions.

## Honest limits

This is a local procedural-cinematic 3D film, **not photoreal live action**. The characters are stylised rigs; facial performance is simplified, there is no lip-sync, and hands/contacts are keyed rather than full IK/mocap. Narration is one synthetic Piper stock voice. No human listening/artistic sign-off is recorded. Technical QA PASS is not an audience/craft guarantee. The reference study media and transcripts are intentionally not distributed; only original notes and public reference IDs/time ranges are included. No other AI model or cloud media generation was used for the film.
