# Make a new original film

For every new animated Short, follow docs/PERFORMANCE_STANDARD.md through the acting proof, physical contact, facial reaction, dialogue, decoded review and correction cycle. Adapt it to the new topic. A plain production title is enough. Use the original 3D workflow for complex stories. The historical graphic demos are optional references. For the latest Midnight Masks cut use ./make_performance.sh after install. For the original v1 release use ./make_midnight_masks.sh --final. Never publish another film without explicit authorization.

This repo is a working production kit, not a single-scene demo. The included film is the reference implementation for a **40–60 second, 9:16, 30 fps, narrated, captioned, fully local 3D Short**.

## One-paragraph brief for a new film

When the owner says “make an original short about …”, do not render immediately. Create a new project and follow this route:

```bash
cp -R projects/city-bank-heist projects/<slug>        # preserve the example
rm -rf projects/<slug>/renders projects/<slug>/renders_preview projects/<slug>/logs
# remove/rewrite the old QA/doc snapshots and master outputs in the new project
.venv/bin/python scripts/deepseek_story.py \
  --brief "OWNER'S EXACT BRIEF + originality + duration + tone" \
  --out projects/<slug>/story.json
```

Then replace the story, beat sheet, timing, scene builders and assets. The 12 new beats must be original. The included cast/script/title/cover are not a template for another film's content.

## What to change

| Area | Files | What to do |
|---|---|---|
| Story | `story.json`, `script.txt` | DeepSeek Max only; 12 beats, hook/clue/reversal/mechanism/callback; no copied story or names. |
| Voice/time | `src/voice_timeline.py`, `audio/narration.wav`, `timeline.json` | Choose local Piper pace for the new film; derive every frame/caption from the real speech. Do not reuse the 54.3 s timing blindly. |
| World | `src/bank_lib.py`, `src/setpieces.py`, new shot builders | Build new sets/cast; reuse only generic mesh, material, light and rig helpers. New silhouettes for action. |
| Shots | `src/shots.py`, new `shot_*.py` | One designed moving camera per beat; no empty establishing shot; clamp paths inside the set. |
| Props | `setpieces.py`, `bank_lib.py` | Real 3D geometry for every prop/FX named by the narration; contact/ownership keyed. |
| Audio | `src/audio_build.py` | New original score and cue sheet; never reuse the example music; stage voice/bed around 15–19 dB. |
| Post | `src/post_film.py` | New colors, caption positions and grade; keep technical output standard. |
| QA | `src/qa_film.py` | Do not weaken checks; update expected frames/duration from the new timeline. |
| Docs | `README.md`, `EPISODE.md`, `PREVIEW_REVIEW.md`, `CREDITS.md` | New title, review, licences, honest limitations. |

## What to keep

- Blender **4.5.9 LTS**, EEVEE Next, 30 fps, 9:16.
- Preview 540×960 / 8 samples before full 1080×1920 / 10 samples.
- Resumable PNG frames, per-shot scenes, editable `.blend`.
- Local Piper narration/Whisper alignment; procedural own-work music/SFX; FFmpeg loudnorm.
- Original Baloo 2 caption styling unless a different licensed font is chosen.
- Technical QA + human visual inspection before delivery; no publishing without permission.

## Useful shot-building patterns from Midnight Masks

- **Hook:** start inside an impossible action, camera already moving; no establishing title card.
- **Object-led explanation:** make the narration's nouns physical (cash table, box wall, deed, stamp). Use close-ups only when they carry a named object.
- **Character staging:** keep four crew members distinct in silhouette/colour; use a leader + muscle + specialist + lookout.
- **Cameras:** crane/climb, retreating dolly, push-in through a door, lateral truck, overhead macro, pull-back reveal. Alternate scale.
- **Contact:** slow down at stamps/door latches; add a real impact audio cue; if the hand is not visible, rewrite the staging.
- **Ending:** the final image should answer the opening (vault door → walk-in freezer; bank sign → bakery sign).

## Scope guard

The local procedural kit can produce polished cinematic 3D, but not photoreal humans. If the brief explicitly requires photoreal live action, say so and stop rather than silently substituting a different style. This repo is constrained to original local production and the configured DeepSeek director; do not bring in cloud image/video/TTS models to fake it.

## Deliverables

At minimum: master MP4, silent cut, SRT/JSON captions, script, story/beat sheet, timeline, editable `.blend`, source scripts, audio stems, licences, QA metrics/sheets and a specific review. Package locally; publication is a separate owner decision.
