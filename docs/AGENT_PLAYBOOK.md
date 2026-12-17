# Agent playbook — from a brief to a checked local film

This is the repeatable operating procedure. It is written for a coding agent that can run terminal commands and edit files. `AGENTS.md` is the contract; this is the detailed route.

## Route chooser

- **Exact film**: user says “make Midnight Masks / this video / rebuild it”.
  → `./install.sh` if needed; `./make_midnight_masks.sh --preview`; review; `./make_midnight_masks.sh --final`. No AI story call. Do not alter the included story or timing.
- **New film in the same 3D kit**: use the New Film route below. A vertical 3D short of 40–60 s with 12 beats is the supportable format.
- **Simple graphic gag**: historically the studio had a compact 2D JSON route (`studio/QUICK.md`). It is included for context, but this repository's complete tested path is the 3D procedural one. Do not force a complex story into the 2D toy rig.
- **Planning/writing-only request**: stop at planning/writing; do not render or publish.

## New-film production route

### 1. Brief and constraints

Write down the audience, language, duration, emotion, format, requested audio, and what changes for the viewer. Confirm this is original fiction and no reference assets will be copied. If the owner wants a specific reference “quality”, translate that into craft goals (dense sets, motivated light, moving camera, twist, Foley) rather than copying scenes.

### 2. References (safe)

Use public summaries/IDs only; never place reference videos, frames, transcripts or music in the repository or output. Read `docs/REFERENCES_AND_STYLE_NOTES.md` for the IDs/ranges studied for Midnight Masks, and add a short comparison note for the new film with public links and time ranges. If a local private archive exists, keep it outside this repo and do not commit it.

### 3. Story direction

Only the configured local **DeepSeek V4.1 Flash 1214 Max** gateway:

```bash
.venv/bin/python scripts/deepseek_story.py \
  --brief "OWNER'S EXACT BRIEF; originality, duration, tone, visual constraints" \
  --out projects/<slug>/story.json
```

If it fails, stop. Do not call another provider. The included `projects/city-bank-heist/story.json` is an example of the expected shape: title, logline, 12 `[shot, mood, line]` beats. For a new film the shot IDs will be your own. Validate:

- 12 beats, 11–14 spoken words each, 140–175 words.
- Hook is a visible in-progress action; one fair clue; a reversal; a physical mechanism; a final callback.
- Every clause is actable; no abstract explanation that cannot be shown.

### 4. Beat sheet and timing

Derive timing from the **actual** local voice, not a guessed length. In a new project, use the same pipeline as `projects/city-bank-heist/src/voice_timeline.py`:

- local Piper, 48 kHz final, silence-safe edge trims; choose length_scale to land in the requested duration (the example uses 0.92 and 54.3 s).
- Lead-in/tail and inter-line gaps at 30 fps; half-open shot ranges `[start,end)`.
- Local faster-whisper word timestamps for captions; fill any unmatched words from neighbouring anchors and report the count.
- Save `timeline.json` with shot ranges, words and caption cards; save a readable `beat_sheet.csv` and `PREVIEW_REVIEW.md` skeleton.

Do not fabricate word timings or call an online transcription service.

### 5. Design, assets and `EPISODE.md`

Create a new project folder; preserve the example. Reuse the **code concepts** (`bank_lib.py` mesh/material helpers, character rig functions, camera bake, set pieces) but create a new cast, locations, script and visual identity. Record in `EPISODE.md`:

- what changes for the viewer in one sentence;
- a shot table with frame in/out, lens/camera, action, contact frames, lighting and audio cues;
- props/models and their owners before/after;
- references, licenses and what was intentionally not verified.

### 6. Hardest proof before full render

Render a fixed-camera or short proof of the most difficult interaction (hand-to-object contact, door, fall, reaction). Check:

- silhouette/read at phone size; support foot; eye/head lead; object ownership;
- contact, load, release, follow-through; no float/penetration;
- light direction/contact shadow; no camera through a wall;
- audio cue near the visible contact; captions clear of the action.

The example's `PREVIEW_REVIEW.md` lists the exact defects found and fixed this way. Do not proceed to a full render until the proof is acceptable.

### 7. Preview and QA

```bash
./make_midnight_masks.sh --preview     # for the included film
```

For a new project, point the same commands at it or adapt `make_midnight_masks.sh`; keep the preview at 540×960 / 8 samples and full at 1080×1920 / 10 samples. Run `src/qa_film.py` and inspect `phone.jpg`, `shots_contact.jpg`, `cuts_contact.jpg` yourself. Automated `PASS` is a technical gate, never a quality verdict.

### 8. Full render and finishing

Render per-shot PNGs with resume; do not overwrite an approved master. Finish with the per-shot grade/bloom/grain/captions; master audio with two-pass loudnorm to about −14 LUFS / −2 dBTP. Encode H.264 yuv420p + AAC stereo at 48 kHz. Re-decode the final file and repeat the technical checks.

### 9. Review and package

Write a specific review (timecodes, visible causes, corrections, remaining defects and skipped checks). Package only approved local media; keep source files, captions, stems, blend, licence notices and QA. Do not upload or publish unless the owner explicitly asks.

## Hard checks used for this repository

- 1,629/1,629 decoded frames, 54.300 s, 1080×1920, 30 fps.
- 0 black frames, 0 near-duplicate pairs, 100% active transition pairs.
- 57 captions, 0.50–1.60 s each, 95.8% runtime coverage, ordering/coverage valid.
- Final audio −14.0 LUFS, LRA 2.3 LU, −2.0 dBTP; 48 kHz stereo AAC.
- All 11 cut boundaries inspected with four frames either side.
- Technical PASS was **not** treated as human artistic approval; no human listening/playback review was possible in the build interface.

## Failure policy

- Do not lower QA thresholds to obtain a PASS.
- If a render fails, preserve logs, fix the cause, resume.
- If a model request fails/times out, do not use another model; report the blocked step. The exact film still rebuilds without a model call.
- If an asset is missing or a reference is unavailable, say what is missing and use an original local alternative; never fabricate evidence or claim a review that did not happen.
