#!/usr/bin/env bash
# Rebuild the included Midnight Masks — City Bank Heist film locally.
# Usage:
#   ./make_midnight_masks.sh --preview   # 540x960 / 8 samples proof cut
#   ./make_midnight_masks.sh --final     # 1080x1920 / 10 samples master + QA + package
# The exact included narration/timeline are reused by default. Set REVOICE=1 to
# regenerate the Piper narration (this can change timing/captions, as expected).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$ROOT/scripts/env.sh"
P="$ROOT/projects/city-bank-heist"
BL="${BLENDER_BIN:-}"
PY="${PYTHON:-$ROOT/.venv/bin/python}"

usage(){
  cat <<EOF
Usage: $0 [--preview|--final]
  --preview   540x960, 8 EEVEE samples, proof cut + preview QA
  --final     1080x1920, 10 EEVEE samples, master + silent cut + final QA + package
Requires: ./install.sh once. Uses only local Blender/Piper/Whisper/FFmpeg/Python.
EOF
}
MODE="${1:---final}"
case "$MODE" in --preview|preview) MODE=preview ;; --final|final) MODE=final ;; -h|--help) usage; exit 0 ;; *) usage; exit 2 ;; esac
[ -x "$PY" ] || { echo "Python environment missing. Run ./install.sh first."; exit 2; }
[ -n "$BL" ] && [ -x "$BL" ] || { echo "Blender missing. Run ./install.sh or set BLENDER_BIN."; exit 2; }
if [ "$MODE" = preview ]; then RES=540x960; SAMPLES=8; OUT="$P/renders_preview"; FINAL_FILE="$P/preview/preview_540.mp4"; QA_DIR="$P/preview/qa"
else RES=1080x1920; SAMPLES=10; OUT="$P/renders"; FINAL_FILE="$P/master/midnight_masks_bank_heist_v1.mp4"; QA_DIR="$P/master/qa"; fi
mkdir -p "$P/logs" "$OUT" "$QA_DIR"

step(){ printf '\n===== %s =====\n' "$*"; }
step "1/7 Local narration timeline"
if [ "${REVOICE:-0}" = "1" ]; then "$PY" "$P/src/voice_timeline.py"; else "$PY" "$P/src/voice_timeline.py" --reuse; fi
step "2/7 Original score, ambience and Foley"
"$PY" "$P/src/audio_build.py"

step "3/7 Build 12 editable Blender scenes"
BANK_RES="$RES" BANK_SAMPLES="$SAMPLES" "$BL" -b --factory-startup --python "$P/src/build_film.py" 2>&1 | tee "$P/logs/build_${MODE}.log"

step "4/7 Render $RES frames (resumable)"
if [ "$MODE" = preview ]; then
  BANK_RES="$RES" BANK_SAMPLES="$SAMPLES" BANK_OUT="$OUT" "$BL" -b --python "$P/src/render_film.py" 2>&1 | tee "$P/logs/render_preview.log"
else
  (BANK_RES="$RES" BANK_SAMPLES="$SAMPLES" BANK_ONLY=1,2,3,4,5,6 BANK_OUT="$OUT" "$BL" -b --python "$P/src/render_film.py" > "$P/logs/render_final_A.log" 2>&1; echo "A_EXIT=$?" >> "$P/logs/render_final_A.log") & A=$!
  (BANK_RES="$RES" BANK_SAMPLES="$SAMPLES" BANK_ONLY=7,8,9,10,11,12 BANK_OUT="$OUT" "$BL" -b --python "$P/src/render_film.py" > "$P/logs/render_final_B.log" 2>&1; echo "B_EXIT=$?" >> "$P/logs/render_final_B.log") & B=$!
  ok=0
  wait "$A" || ok=1; wait "$B" || ok=1
  [ "$ok" = 0 ] || { echo "A render job failed; see $P/logs/render_final_A.log and render_final_B.log"; exit 5; }
fi

step "5/7 Finish picture and master audio"
"$PY" "$P/src/post_film.py" --renders "$OUT" --out "$FINAL_FILE" --width "${RES%x*}" --height "${RES#*x}" --audio "$P/audio/mix.wav" --master-audio "$P/audio/mix_master.wav" --crf "$([ "$MODE" = final ] && echo 16 || echo 18)" --preset "$([ "$MODE" = final ] && echo medium || echo veryfast)" --silent-out "$([ "$MODE" = final ] && echo "$P/master/midnight_masks_bank_heist_v1_silent.mp4" || echo "")"

step "6/7 Decode QA and contact sheets"
"$PY" "$P/src/qa_film.py" "$FINAL_FILE" "$QA_DIR"

if [ "$MODE" = final ]; then
  step "7/7 Covers, docs snapshot, verified package"
  "$PY" "$P/src/make_covers.py" "$OUT"
  "$PY" "$P/src/finalize_docs.py"
  "$PY" "$P/src/package.py"
  ln -f "$FINAL_FILE" "$P/master/film.mp4" 2>/dev/null || true
  ln -f "$P/master/midnight_masks_bank_heist_v1_silent.mp4" "$P/master/silent.mp4" 2>/dev/null || true
else
  step "7/7 Preview complete"
fi
cat <<EOF

DONE
Final:  $FINAL_FILE
QA:     $QA_DIR/metrics.json
Review: ${QA_DIR}/phone.jpg and ${QA_DIR}/shots_contact.jpg
No upload or publication was performed.
EOF
