# Repository map

```text
midnight-masks-studio/
├── README.md                     Start here; install/rebuild/release links
├── AGENTS.md                     Mandatory instructions for a coding agent
├── CLAUDE.md                     Claude Code pointer to AGENTS.md
├── LICENSE                       MIT for original repo work
├── requirements.txt              Tested Python dependencies
├── install.sh                    One-time local setup
├── make_midnight_masks.sh        Exact-film preview/final build
├── scripts/
│   ├── check_setup.sh            Verify venv/Blender/FFmpeg/Piper/Whisper/font
│   ├── env.sh                    Load .venv + BLENDER_BIN from config.env
│   └── deepseek_story.py         Optional DeepSeek Max story direction for a NEW film
├── docs/
│   ├── INSTALL.md
│   ├── AGENT_PLAYBOOK.md
│   ├── NEW_VIDEO_GUIDE.md
│   ├── AI_MODEL_AND_TOOLS.md
│   ├── PROMPTS_AND_BRIEFS.md     Exact director prompt classes, safety rules
│   ├── TECHNICAL_SPEC.md         Picture/audio/timing/QA specification
│   ├── REFERENCES_AND_STYLE_NOTES.md
│   ├── REPOSITORY_MAP.md
│   ├── WHAT_IS_INCLUDED.md
│   ├── TROUBLESHOOTING.md
│   ├── HOW_IT_WAS_MADE.md
│   ├── RELEASE_NOTES_v1.0.0.md
│   └── method/                    Authored general filmmaking method notes
├── studio/                       Reusable studio helper kit + manuals
│   ├── resources/Baloo2-ExtraBold.ttf
│   ├── resources/OFL-Baloo2.txt
│   ├── START.md, SHORTS_MASTER.md, V2_METHOD.md, QUICK.md, ...
│   ├── direct.py, episode.py, preview tools, 2D kit ...
│   └── PUBLIC_REPO_NOTES.md
├── projects/
│   └── city-bank-heist/
│       ├── README.md             Film overview, links and rebuild details
│       ├── story.json            Exact director script/beats
│       ├── script.txt
│       ├── timeline.json         Master clock, words and captions
│       ├── beat_sheet.csv
│       ├── bank_heist.blend      Editable 12-scene Blender file
│       ├── src/                  Scene kit, shot builders, voice, audio, render, post, QA, package
│       ├── audio/                Narration, mix, mastered mix and stems
│       ├── preview/             540×960 preview and its QA sheet/metrics
│       ├── master/
│       │   ├── captions.srt/json
│       │   ├── covers/*.jpg
│       │   └── qa/               Final metrics, phone/shot/cut sheets, cue/audio evidence
│       ├── licenses/
│       ├── PREVIEW_REVIEW.md
│       ├── REFERENCE_COMPARISON.md
│       ├── EPISODE.md
│       ├── RETROSPECTIVE.md
│       ├── STORYBOARD.md
│       ├── CREDITS.md
│       └── TITLES_AND_DESCRIPTION.md
├── models/                       .gitkeep only; install.sh downloads models here
└── tools/                        .gitkeep only; install.sh downloads Blender here
```

## Active paths for the included film

- Install: `install.sh`
- Build: `make_midnight_masks.sh --preview|--final`
- Project scripts: `projects/city-bank-heist/src/`
- QA: `projects/city-bank-heist/master/qa/metrics.json`
- Master/silent/verified ZIP: GitHub **Releases** (`v1.0.0`), because GitHub's git file limit is 100 MB per file.
- Preview: `projects/city-bank-heist/preview/preview_540.mp4`

## Old studio paths

`studio/` preserves the historical graphic/athletic tools and production manuals. Several documents refer to a private `studio/archive` or the original sibling workspace which are intentionally **not** shipped. They are context, not required for the included 3D film. Do not commit reference media; see `docs/REFERENCES_AND_STYLE_NOTES.md`.
