# Midnight Masks • City Bank Heist — performance edition

An original 54.3-second fictional animated Short. Four thieves leave a fortune behind to recover a document that could save their family bakery.

This edition uses the original environments, four new Blender performance sequences, revised narration, speech-sensitive sound mixing and new captions. The 177 new frames include a tracking walk, a masked search, the president's reaction and the baker's relief. The crew's vault reveal, paper evidence and final freezer joke retain the original 3D artwork.

## Files

- midnight-masks-v2.mp4 is the captioned stereo master.
- midnight-masks-v2.srt is the separate subtitle file.
- midnight-masks-v2-edit-kit.zip contains the new Blender scenes, final stereo mix, dialogue text, timing, captions and decoded review evidence. The original 12 scenes and source stems remain in the tagged repository.
- SHA256SUMS.txt covers all three assets.

## Rebuild

Use the tagged source tree. Run ./install.sh and ./make_performance.sh on the supported Mac setup. The script uses the bundled base Blender file and the saved v1 timing, then renders the new scenes and regenerates the audio and captions. It writes projects/city-bank-heist/performance_work/film.mp4 and QA. Render and voice generation may vary by host. To reuse a complete matching v1 raw frame directory set BANK_RAW to its absolute path. Keep original v1 files intact. The older ./make_midnight_masks.sh commands are for v1.

For another title follow docs/PERFORMANCE_STANDARD.md. The four performance scenes demonstrate the method. Design new poses, interactions, settings, audio and camera choices for the new script.

The acting is stylized, with narrator-led speech and no lip sync. The release checks measure the decoded picture, soundtrack, captions and transcript. They cannot substitute for listening or establish artistic equivalence to another creator.
