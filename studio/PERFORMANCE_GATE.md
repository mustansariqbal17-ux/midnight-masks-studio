# Preview review for animated Shorts

In this studio a bare coastal story title requests a complete 40–60 second animated Short. Immediately run ./studio/film "exact title" from the repository root and follow studio/COAST.md for review. Use only DeepSeek V4.1 Flash 1214 Max. This route supersedes old demo and paperwork directions for supported stories.

Begin with studio/START.md. The supported compact graphic route uses studio/QUICK.md instead of the full episode paperwork below.

## Fast start for animation tasks

Use the user's DeepSeek V4.1 Flash 1214 Max configuration. Never choose a fallback model. Keep tool output short. From the repair root run python3 studio/shortlist.py --era E3 "topic action emotion" with real search terms. Choose E2 for skits or E1 for recaps. This searches all 152 records locally. Inspect only the selected records, relevant time ranges and small visual strips. Do not paste the full archive, logs or transcripts into context. Batch related file reads and checks. Reuse prior measurements if the source hash matches.

For a short diagnostic, read the task, studio/PERFORMANCE_GATE.md and selected evidence once. Use the archive guidance summarized in the gate. Skip full episode research and unrelated pipeline inspection for this limited test. Begin with the key pose and contact preview. For a full production use all 19 steps, consult specialist material at its stage and keep a concise on-disk progress log for fresh sessions.


Use with SHORTS_MASTER.md. Before a long render prove the most difficult five seconds on a phone-sized preview. A previous completed film, shadow_matinee, achieved a measured shadow yet lost the actor against the stage. Its comparison/summary.md reports 2% moving area, brightness 33.8 and median camera speed 0.7 against 36.6–48.7%, 99.5–119.4 and 6.1–6.5 for three reference films. These are warnings specific to that comparison method. Never force camera motion, flashing backgrounds or lifted blacks to meet a metric.

For a full production read archive/README.md, DIRECTING.md and MEASUREMENTS.md under studio. Use archive/library.csv for the full 152 and inspect the actual source records, frames and sound at selected beats. Use stable IDs. The 35 E3 stories have medians of 60.17 seconds, 220 words, 2 seconds per visual change and a 17 dB voice/bed gap. The 109 E2 skits often hold a two-shot for a reaction. The 8 E1 recaps cut more often. Keep the three distributions separate. Choose a different original subject, character silhouette, setting, sequence and audio. Never include source assets in outputs.

For each new episode save a short PREVIEW_REVIEW.md in the episode folder. Log timecodes, evidence, observed defects and corrected filenames for every applicable test.

1. Opening. Freeze frame zero at 180×320. Can you name the object, owner and impending problem without reading? Prefer an in-progress action. Save the first frame.
2. Staging. Use an establishing view only long enough to orient. Cut to fingers and prop at the cause, a readable face at recognition and a wider consequence when scale changes. Preserve screen direction. Avoid holding a tiny actor under empty headroom. Compare against reference close-ups at equal phone size.
3. Performance. Disable camera transforms in the proof. Show eye lead, preparation, weight shift, changing elbows and fingers, visible contact and resistance, release, recoil and settling. Inspect every frame from six before to six after contact. Match pivot, hand and prop. Check that the planted side stays fixed. A translating rigid pose fails.
4. Lighting and depth. Use motivated key and fill, distinct foreground, action plane, cast shadows and landmark. Check reduced grayscale previews. Separate dark fur and clothing from curtains and protect light surfaces. Show the effort in the face and hands. Use original layered animation for graphic stories and real spatial interaction for dimensional scenes.
5. Payoff. Watch muted with captions hidden. Record what caused the outcome and how the character feels afterward. If ambiguous, change staging before polishing. Capture three distinct expressions. Compare first and final poses.
6. Sound. Align contact Foley within two frames. Separate movement, impact and decay. Check narration and captions against the final recording. Measure encoded audio, aim near −14 LUFS and −2 dBTP for E3, leaving at least 1 dB true-peak headroom. For a silent-story test score only relevant audio checks.
7. Report each item as convincing, partial, missing or out of scope. Correct every partial core action before full render. Never claim a film passed because a file exists or a validator returned success. Give honest remaining issues and distinguish estimates from viewed or heard results.

Run .venv/bin/python studio/preview_check.py "PATH_TO_VIDEO" "EPISODE_DIR/qa/preview" from the repair root. Use a separate output directory for each revision. Open phone.jpg, read metrics.json and inspect level_10ms.csv versus contact timecodes. The reduced grayscale threshold is distinct from the optical-flow comparison metric. Do not grade motion from a single percentage. Read studio/reviews/theater/REVIEW.md for a specific failed framing example.

### Fast preview implementation

For a new layered diagnostic, after selecting references save a runnable key pose before detailing the whole sequence. Next save the contact movement, then expression changes and audio. Keep each edit independently testable. If a turn gives no result, resume from the last saved file with one narrowly defined change. Do not repeat intake or plan a second pipeline.

The helper studio/proof_render.py handles frame streaming, sound mixing and a thirteen-frame contact strip. From the repair root run PYTHONPATH=studio .venv/bin/python projects/SLUG/preview.py. Import render from proof_render. Supply render(draw, cues, "projects/SLUG/rev01.mp4", contact=75) with the actual contact frame. draw(frame) returns an original vertical Pillow image and cues contains pairs of frame number and mono floating-point 48 kHz audio samples. Defaults are 150 frames, 30 fps, 360×640. Use a new filename per pass. Check the result with preview_check.py. Render the fixed-camera proof separately if the final camera moves.

### Staged Max workflow after the jar test

Use separate small deliverables on DeepSeek Max. The all-in-one diagnostic twice exhausted a 32,000-token response without a usable artifact. Start a fresh session for each independent episode with paths and a short handoff. For the first motion test write timing.json immediately after the reference pass. Include 12–16 sorted keys for a five-second shot, first and last frames, release, consequence and cuts. Verify count and value ranges before drawing. Then make a small executable pose test, add interaction, render, inspect, correct. Reuse studio/proof_render.py and studio/preview_check.py. Keep tool calls focused and save progress between passes. Avoid reloading the entire history or sending a full film request after an empty response. Use projects/pop_test/PREVIEW_REVIEW.md for the limits of this example.
