# One title to coastal film

In this studio a bare maritime story title requests a complete original narrated 40–60 second Short. Immediately run ./studio/film "the exact title" once in the repository root. Allow several minutes. This uses the configured Claude Code DeepSeek V4.1 Flash 1214 Max director and local graphics, Piper, FFmpeg and decoded QA. No additional setup. Keep the title as the only creative input. Do not send a second brief, run parallel copies or use another model.

Read projects/<slug>/story.json, timeline.json (start frames at 30 fps), qa/metrics.json and view qa/phone.jpg. Verify hook, conflict, causal action and payoff, shot continuity, readable bright silhouettes, eyelines, grip, physical recoil, sound sync and caption coverage. Inspect cuts and contacts at full size when uncertain. Fix problems and rerun the same command which reuses story.json. Preserve approved masters before changes. Only deliver after review. Report any unresolved limits honestly. Keep master.mp4, editable files and QA. No publishing.

This is a staged 2D coastal mystery kit limited to a keeper, fishing boat, sailor, lighthouse, rocks, switch, lamp and harbor. For different actions, topics or 3D build original assets and blocking through START.md and SHORTS_MASTER.md. Never force unrelated stories into this kit. Use the E3 archive for pacing guidance and keep all source footage private.

## Compare after export

Run .venv/bin/python studio/compare_coast.py projects/<slug>. Read qa/benchmark.json for measured motion, tonal range, edge detail and voice cadence alongside the 35 E3 narratives. Inspect small frame strips before interpreting the numbers. A camera zoom and subtitles both increase change without proving character acting. Count designed cuts separately. Review speech.json for recognized words and listen around uncertain words before approving. Recheck title, continuity, voice intelligibility and semantic match after any change. Do not equate automated passes with artistic approval.

Before extending this kit, test helpers on a temporary directory, separate character from background motion, place hands relative to the object pivot, and verify a visible initial state, change, then outcome. Use story-specific Foley timed to the actual contact. Rebuild and recheck all dependent files together. Never use retired examples as required input.

## Review efficiently

The film command now creates qa/actions.jpg, qa/phone.jpg and qa/benchmark.json automatically. Use these first. Read the metrics and story together. Do one focused full-size check if an action is unclear. Avoid repeated screenshots of the same shot. For a failed action, adjust the actor and object geometry in studio/coast.py, then rerun the original command. Do not rerun the director for finishing changes. The build receipt checks listed sources and output hashes. Use --rebuild after changing voice models, fonts or external dependencies. An identical verified request reuses the export. Leave no temporary sheets, renders or duplicates. Store the review with the master hash. Report artistic limitations separately from technical delivery.
