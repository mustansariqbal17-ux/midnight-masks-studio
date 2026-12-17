# Lantern & Ink • local operator notes

Ask Claude Code for an original short with a topic and any preferences. The standing instructions point to START.md. Example request — “Make a five-second silent comedy about a basketball returning at the worst moment. Include effects and a 1080p master.” All output stays local.

## Choosing a workflow

| Tool | What it does | Limits |
|---|---|---|
| studio/film | Title to narrated 40–60 second film with captions, audio, shot list and decoded QA | Coastal mystery kit only. See studio/COAST.md. |
| studio/direct | Small DeepSeek Max direction request via the local Claude Code CLI, then deterministic animation and checked export | Five-second toss and bounce scenarios only. Requires the active Claude-3p gateway. No fallback model. |
| studio/run | Preview and final from editable actor, object, camera and sound tracks supplied by Claude or a human | Front-facing graphic rig and built-in sets. No true 3D. |
| studio/assemble.py | Joins multiple independently timed scenes, aligns audio, shifts subtitles and verifies frame count | Hard cuts. Review continuity and caption timing. |
| studio/deliver.py | Verifies a reviewed single-scene master and creates a ZIP including the scene, film and evidence | Rebuilding uses this local studio. |
| studio/SHORTS_MASTER.md | Full narrative and 3D production with archive and V2 evidence | Separate production path. A graphic test does not validate a complete 3D episode. |

## Maintenance

Run from the repository root after `./install.sh`. Dependencies live in `.venv`, with FFmpeg/FFprobe, the Piper LJSpeech High model and caption fonts in `studio/resources`. No reference media is used in renders. The graphic designs and synthesized effect code are local originals. Check voice and distribution terms before release. Test with .venv/bin/python studio/selftest.py and .venv/bin/python studio/test_block.py. Verify the reference snapshot via python3 validate.py inside studio/archive.

Each scene folder retains the editable JSON, a preview and master with silent versions, a locked contact strip, reduced phone sheet, frame and audio metrics and file hashes. A changed scene requires another preview. Changed outputs rotate to timestamped folders. Unchanged completed renders are verified and reused. The CLI only accepts supported directions as data and never executes model-generated commands. Per-project review remains necessary for staging, motion, narration accuracy and sound.
