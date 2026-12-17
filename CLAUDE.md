# Claude Code instructions

For every new animated Short, follow docs/PERFORMANCE_STANDARD.md through the acting proof, physical contact, facial reaction, dialogue, decoded review and correction cycle. Adapt it to the new topic. A plain production title is enough. Use the original 3D workflow for complex stories. The historical graphic demos are optional references. For the latest Midnight Masks cut use ./make_performance.sh after install. For the original v1 release use ./make_midnight_masks.sh --final. Never publish another film without explicit authorization.

Read and follow **[AGENTS.md](AGENTS.md)** — it contains the complete operating rules, hard model constraints, install/rebuild commands, quality gates and reporting requirements for this repository.

Quick version:

- Exact rebuild of the included film: `./install.sh` once, then `./make_midnight_masks.sh --preview` and `./make_midnight_masks.sh --final`. Do not call any AI model for an exact rebuild.
- New film: follow `docs/NEW_VIDEO_GUIDE.md`; creative direction only through the configured local DeepSeek V4.1 Flash 1214 Max gateway (`scripts/deepseek_story.py`). Never fall back to another model.
- Original local assets only. Never upload private reference archive, keys, models, raw renders or logs to GitHub. Never publish without explicit owner permission.
- Technical QA PASS is not artistic/human approval; inspect `master/qa/phone.jpg`, `shots_contact.jpg`, `cuts_contact.jpg` and `PREVIEW_REVIEW.md`, then report limitations honestly.
