#!/usr/bin/env python3
"""Optional story-direction helper for a NEW original film.

Calls only the user's configured local Claude Code DeepSeek V4.1 Flash 1214 Max
gateway through studio/direct.py. It never falls back to another model and
never makes an OpenRouter/Flux/Gemini call. Rebuilding the included Midnight
Masks film does not need this helper or any AI request.

Usage:
  .venv/bin/python scripts/deepseek_story.py --brief "new short brief" --out projects/my-film/story.json
  .venv/bin/python scripts/deepseek_story.py --brief "..." --dry-run
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'studio'))
import direct  # noqa: E402

SCHEMA = """You direct an original vertical animated Short. Return ONLY JSON {"title":"...","logline":"...","beats":[["shot","mood","English narrator line"],...]}.
Write 12 beats, each line 11-14 spoken words, 140-175 words total.
Build an immediate visual hook, one fair clue, a reversal, a physical mechanism and a final image that calls back to the opening. No greetings, CTA, titles copied from anyone, or reference-channel characters. All content must be original. Use present tense and concrete, actable clauses. mood must be one of: tense, sly, wonder, resolve, joy. Shot IDs must be short strings chosen by you for this brief; keep each shot different from its neighbours and make the list producible as 12 moving 3D scenes. This is fiction; if a factual premise is claimed, say so in the logline. No legal/medical advice."""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--brief', required=True)
    ap.add_argument('--out', default='')
    ap.add_argument('--dry-run', action='store_true', help='print the schema and exit without calling the gateway')
    args = ap.parse_args()
    if args.dry_run:
        print(SCHEMA); return
    direct.schema = SCHEMA
    try:
        data = direct.ask(args.brief)
    except Exception as exc:  # clear message, no fallback model
        raise SystemExit(f'DeepSeek Max gateway request failed: {exc}\nStart the configured local Claude Code bridge and retry. Do not switch models.')
    beats = data.get('beats') if isinstance(data, dict) else None
    if not (isinstance(beats, list) and 10 <= len(beats) <= 14):
        raise SystemExit('Director response did not contain 10-14 beats; no file written.')
    out = Path(args.out) if args.out else ROOT / 'projects' / 'new-film' / 'story.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    print('Wrote', out, '| title:', data.get('title'))


if __name__ == '__main__':
    main()
