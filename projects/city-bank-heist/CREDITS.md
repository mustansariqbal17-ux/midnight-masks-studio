# Credits & asset provenance — Midnight Masks

**All story, design, geometry, animation, lighting, grading, music and sound effects in this project are original work produced for this brief.** No footage, music, sound files, images, characters, type files, scripts, titles, thumbnails, voice identities or thumbnails from the reference channel or any other creator are included.

| Asset / stage | Origin | Terms / status |
|---|---|---|
| Story direction & 12-beat narration (`story.json`, `script.txt`) | Configured studio director `DeepSeek V4.1 Flash 1214 Max` through the local Claude Code gateway; original prompt written for this brief | Project-generated; provider terms for `deepseek/deepseek-v4.1-flash` apply if published. No other AI model was called. |
| Narration (`audio/narration.wav`, `audio/lines/*.wav`, `audio/stems/voice.wav`) | Local Piper voice `en_US-ljspeech-high`, bundled with the studio, synthesised offline at length scale 0.92 | LJ Speech dataset public domain; Piper voice repo MIT / piper engine GPL-3.0-or-later as a separate tool. Model card and repo notice in `licenses/`. Single stock synthetic voice; not a clone of any person. |
| 3D sets, props, characters, cameras, animation (`src/bank_lib.py`, `setpieces.py`, `shots.py`, `bank_heist.blend`) | Original Python/Blender 4.5.9 LTS procedural design and animation; Blender installed locally by `install.sh` or supplied via `BLENDER_BIN` | Own work; Blender is GPL software used as a tool. No downloaded meshes, textures, HDRIs, models, fonts-as-files from the channel, or AI images. |
| Voice alignment / subtitle timing (`timeline.json`, `master/captions.srt`) | Local `faster-whisper base.en` model bundled in the studio for timing verification only; caption groups authored from the script | Whisper MIT; model card in studio assets. 139 of 144 words matched automatically; remaining five placed by weighted interpolation. |
| Captions | Own typography with bundled Baloo 2 ExtraBold (variable) font | SIL Open Font License 1.1; licence text in `licenses/OFL-Baloo2.txt`. |
| Music, ambience, Foley (`audio/stems/*.wav`, `src/audio_build.py`) | Original NumPy/SciPy procedural score and sound design authored for this film | Own work; no samples or downloaded recordings. |
| Finishing, encode, QA (`src/post_film.py`, `src/qa_film.py`, `src/render_film.py`) | Own Python/Pillow/NumPy code; FFmpeg 9.0.2 | Own work; FFmpeg tool terms apply. |
| Reference archive study | Local private `studio/archive` snapshot; only notes/measurements used | Not included in outputs or package; see `REFERENCE_COMPARISON.md`. |

## AI disclosure (check platform rules before publishing)

- The narration script was generated with the configured DeepSeek V4.1 Flash 1214 Max director route (a second, shorter gateway request succeeded after the first timed out). No other generative AI model was used for script, voice, images, video or audio; a read-only OpenRouter model-list/credit lookup was made during initial feasibility before the owner's instruction and was stopped, with no generation call made.
- Narration audio is synthetic (Piper), music and Foley are algorithmically synthesised by our own code, and the visuals are procedurally authored 3D CGI. Disclose synthetic/altered media on platforms where required.
- The story is **fiction** and is not legal advice. Bank names, people, documents, laws, places and outcomes are invented for the film.

## Tools / versions

- Blender 4.5.9 LTS installed by the repo `install.sh` (or set `BLENDER_BIN`); external GPL tool, not redistributed in git.
- FFmpeg / FFprobe 9.0.2 (Homebrew).
- Python 3.12 studio virtual environment; NumPy, SciPy, Pillow, piper-tts, faster-whisper.
- The original workspace was preserved untouched during production; the public source of truth is this repository.
