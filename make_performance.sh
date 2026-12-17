#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source scripts/env.sh
P=projects/city-bank-heist
W="$P/performance_work"
export BANK_RAW="${BANK_RAW:-$ROOT/$P/renders}"
if [ ! -f "$BANK_RAW/shot_01/f_0000.png" ]; then
  BANK_OUT="$BANK_RAW" BANK_RES=1080x1920 BANK_SAMPLES=12 "$BLENDER_BIN" -b --factory-startup --python-exit-code 1 --python "$P/src/render_film.py"
fi
"$BLENDER_BIN" -b --factory-startup --python-exit-code 1 --python "$P/src/performance.py"
"$PYTHON" "$P/src/performance_edit.py"
cp "$P/src/review_ranges.json" "$W/"
"$PYTHON" studio/review_short.py "$W"
"$PYTHON" "$P/src/qa_film.py" "$W/film.mp4" "$W/qa/technical" "$W/captions.json"
"$PYTHON" -c 'import json,sys;sys.exit(json.load(open(sys.argv[1]))["verdict"]!="PASS")' "$W/qa/technical/metrics.json"
"$PYTHON" scripts/package_performance.py
