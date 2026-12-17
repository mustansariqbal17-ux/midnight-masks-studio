# Claude Code instructions

Read and follow **[AGENTS.md](AGENTS.md)** — it contains the complete operating rules, hard model constraints, install/rebuild commands, quality gates and reporting requirements for this repository.

Quick version:

- Exact rebuild of the included film: `./install.sh` once, then `./make_midnight_masks.sh --preview` and `./make_midnight_masks.sh --final`. Do not call any AI model for an exact rebuild.
- New film: follow `docs/NEW_VIDEO_GUIDE.md`; creative direction only through the configured local DeepSeek V4.1 Flash 1214 Max gateway (`scripts/deepseek_story.py`). Never fall back to another model.
- Original local assets only. Never upload private reference archive, keys, models, raw renders or logs to GitHub. Never publish without explicit owner permission.
- Technical QA PASS is not artistic/human approval; inspect `master/qa/phone.jpg`, `shots_contact.jpg`, `cuts_contact.jpg` and `PREVIEW_REVIEW.md`, then report limitations honestly.
