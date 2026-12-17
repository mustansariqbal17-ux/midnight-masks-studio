# Studio kit in this public repository

This folder is a sanitized copy of the local studio helper kit. It is kept for reference and reuse but **the private reference archive is intentionally absent**.

- Active tested route for this repo: `projects/city-bank-heist/`, `install.sh`, `make_midnight_masks.sh`, `docs/`.
- Historical 2D graphic/athletic kits and their manuals are present for context. Some commands (`studio/film`, `studio/race`, `studio/shortlist.py`, `studio/compare_coast.py`) expect a private archive or original sibling assets that are not shipped; they will not run unmodified in a fresh clone.
- `studio/direct.py` carries the configured DeepSeek Max local-gateway logic for optional new-story direction. It contains **no API keys**; it reads the user's local Claude Code bridge config at runtime. Never commit that config or any token.
- `studio/archive/` is not included: it contains private research media/transcripts/frame evidence belonging to a third party. Do not add it.
- The Baloo 2 font and its OFL license are in `studio/resources/`. Preserve the license file.
- No reference media, downloaded sounds, copied channel assets or generated model files belong in this folder.

The complete, reproducible example film lives in `projects/city-bank-heist/`; use its README and source as the primary route.
