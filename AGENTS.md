# Agent operating instructions — Midnight Masks Studio

For every new animated Short, follow docs/PERFORMANCE_STANDARD.md through the acting proof, physical contact, facial reaction, dialogue, decoded review and correction cycle. Adapt it to the new topic. A plain production title is enough. Use the original 3D workflow for complex stories. The historical graphic demos are optional references. For the latest Midnight Masks cut use ./make_performance.sh after install. For the original v1 release use ./make_midnight_masks.sh --final. Never publish another film without explicit authorization.

You are working in an original, local 3D vertical-animation studio. It contains a complete, reproducible example: **Midnight Masks — City Bank Heist** (`projects/city-bank-heist/`). Your job is to preserve the working setup, make original films, and never silently change the constraints.

## 0. Read order

1. `README.md`
2. `docs/INSTALL.md`
3. `docs/AGENT_PLAYBOOK.md`
4. `projects/city-bank-heist/README.md`
5. For a genuinely new film: `docs/NEW_VIDEO_GUIDE.md`, `docs/method/STORYTELLING_METHOD.md`, `docs/method/CAMERA_AND_CINEMATOGRAPHY.md`, `docs/method/LIGHTING_AND_RENDERING.md`, `docs/method/CHARACTER_ANIMATION_LIBRARY.md`, `docs/method/SOUND_DESIGN.md`, `docs/method/CAPTION_SYSTEM.md`.
6. Keep `projects/city-bank-heist/EPISODE.md` and `PREVIEW_REVIEW.md` open as the quality record for the included film.

## 1. Hard constraints

- **Only the configured DeepSeek V4.1 Flash 1214 Max gateway may generate creative text/story direction.** Do not call OpenRouter, Gemini, Flux, OpenAI, or any other model for script, image, video, voice, music or effects. Do not switch models because a request timed out. If the gateway is unavailable, stop and tell the owner; the included `story.json` still allows an exact rebuild with no AI call.
- **Everything visual and audible must be original.** Use the local procedural Blender kit, local Piper voice, local faster-whisper alignment, local FFmpeg and your own procedural audio synthesis. Never copy reference-channel footage, characters, scripts, voice, music, thumbnails, fonts-as-files or scene sequences. The private reference archive is **not** in this repo and must never be uploaded to it.
- **No publishing, account actions, purchases, API-credit spending or external uploads without the owner's explicit permission.** Building locally is allowed only for the requested film.
- **Never commit** `.env`, `config.env`, tokens, keys, `.venv`, downloaded models, Blender binary, raw frames, rendered MP4 masters, logs, private archive media/transcripts, or user personal data.
- **Technical QA PASS is not artistic approval.** State clearly what was visually checked, what was only measured, and what a human still needs to review.

## 2. The two allowed workflows

### A. Exact rebuild of the included film (no AI request)

The user says: “make Midnight Masks”, “make this video”, “rebuild this film”, “render this again”.

```bash
./install.sh                     # once
./make_midnight_masks.sh --preview   # fast proof, remembers/renders existing frames
./make_midnight_masks.sh --final     # 1080x1920, QA, covers, verified ZIP
```

- Default reuse of the included `timeline.json` and narration is intentional: it preserves the approved timing/captions.
- Do **not** rerun the DeepSeek director for an exact rebuild.
- `REVOICE=1 ./make_midnight_masks.sh --final` regenerates local Piper narration and may change timing; only use when the owner asks for a new read.
- Review `projects/city-bank-heist/master/qa/metrics.json`, `phone.jpg`, `shots_contact.jpg`, `cuts_contact.jpg` after the build. Report the actual verdict and any limitations.

### B. A new original film (needs a brief)

The user gives a new subject/title. Follow `docs/NEW_VIDEO_GUIDE.md`.

1. Create a new `projects/<slug>/` from `projects/city-bank-heist/` (copy, do not overwrite the example).
2. Get the story from the configured local DeepSeek Max gateway:
   ```bash
   .venv/bin/python scripts/deepseek_story.py --brief "the owner's exact brief" --out projects/<slug>/story.json
   ```
   If it fails, stop. Never substitute another model. The director helper already enforces no fallback.
3. Write the new beat sheet, character/design plan, shot list and captions. Design new geometry/characters/sets. Do not reuse the City Bank cast, names, script, voice identity, cover art or shot sequence for a different film.
4. Make the hardest ~5 seconds first. Render a fixed-camera proof or the `--preview` mode (540×960, 8 samples). Inspect motion, contact, lighting, continuity and the caption/audio timing. Do not start a full render before the proof is reviewed.
5. Only then run the full 1080×1920 / 10-sample route. Decode-QA the final file with `src/qa_film.py`.
6. Write an honest `PREVIEW_REVIEW.md` / `EPISODE.md` with timecodes, defects, corrections and exclusions. Package locally with `src/package.py`.

## 3. Renderer facts (do not regress)

- Blender **4.5.9 LTS**, EEVEE Next; 30 fps; 1080×1920 delivery, 540×960 preview.
- Scenes are built by `projects/city-bank-heist/src/{bank_lib,setpieces,shots}.py` through `build_film.py`; one Blender scene per beat, 12 scenes in the included film.
- `render_film.py` is resumable: it skips valid existing `renders/shot_XX/f_####.png` files. Do not delete finished frames unless geometry/camera/lighting/timing changed.
- `post_film.py` performs the per-shot grade, bloom, vignette, grain, captions, sepia flashback tag, audio loudnorm and H.264/AAC encode. The master audio is recreated from `audio/mix.wav` on every run unless `--skip-master-audio` is passed.
- Final encode target: about −14 LUFS, true peak around −2 dBTP, yuv420p H.264 + 48 kHz stereo AAC, fast-start.
- The included `bank_heist.blend` is editable and contains 12 scenes; the `.blend1` backup and `renders/` are ignored by git.

## 4. Quality gates for every new film

Minimum check before a full render:

- [ ] Story has a specific protagonist/trick/twist, not an explainer; script passes a hook/conflict/payoff read.
- [ ] All 12 beats are actable and each changes knowledge or stakes.
- [ ] The hardest contact/action is rendered and inspected from a still and a short preview.
- [ ] Camera paths do not pass through walls/floors; the character is not cropped at phone size.
- [ ] Lighting separates the actor from the set; no empty establishing shot; no unmotivated flash.
- [ ] Captions are legible, timed to actual speech, and clear of faces/props/documents.
- [ ] Audio has a voice/bed gap near the archive reference (≈15–19 dB) and no clipping.
- [ ] No copyrighted or private reference assets are in the project’s tracked files.

Before delivery:

- [ ] `qa_film.py` verdict is PASS and **no checks were weakened** to get there.
- [ ] Every decoded frame count matches the timeline; no black/duplicate/frozen runs.
- [ ] Final audio loudness/true peak measured from the encoded file.
- [ ] Contact sheets opened and reviewed, not just generated.
- [ ] Remaining limitations and unperformed human listening/review are stated honestly.
- [ ] No upload/publish performed.

## 5. Repository map

- `docs/` — install, full session recipe, agent playbook, new-film guide, model/tool details, references, troubleshooting, method notes.
- `studio/` — reusable local studio kit: original graphic/photographic preview tools, Piper voice helper, episode evidence tool and production manuals. The private reference archive is intentionally absent.
- `projects/city-bank-heist/` — the complete example film, sources, assets, editable blend, review and QA.
- `scripts/` — installer verification, environment loader, optional DeepSeek story helper.
- `install.sh` — one-time local setup (dependencies, Blender, Piper voice, Whisper).
- `make_midnight_masks.sh` — exact-film preview/final rebuild.

## 6. When reporting

Tell the owner the actual local path and/or GitHub release link, the real duration/resolution/audio metrics, what you inspected, and the honest limitations. Do not claim photoreal human quality, human review, platform performance or Ricks Clips parity that was not measured. Do not say “published” unless the owner explicitly asked and the upload succeeded.
