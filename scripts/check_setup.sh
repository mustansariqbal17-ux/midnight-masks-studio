#!/usr/bin/env bash
# Verify local dependencies and assets without rendering.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/scripts/env.sh"
fail=0
ck(){ if "$@"; then :; else echo "FAIL: $*"; fail=1; fi; }
echo "Python: $PYTHON"
ck test -x "$PYTHON"
if [ -x "$PYTHON" ]; then
  "$PYTHON" - <<'PY' || fail=1
import sys
import numpy, scipy, PIL
import piper_tts
import faster_whisper
print('  imports: numpy', numpy.__version__, '| scipy', scipy.__version__, '| pillow', PIL.__version__)
print('  piper:', piper_tts.__file__)
print('  faster-whisper:', faster_whisper.__file__)
PY
fi
ck command -v ffmpeg
ck command -v ffprobe
echo "Blender: ${BLENDER_BIN:-not configured}"
ck test -x "${BLENDER_BIN:-/nonexistent}"
if [ -x "${BLENDER_BIN:-/nonexistent}" ]; then "$BLENDER_BIN" --version | head -1; fi
PIPER="${PIPER_MODEL:-$ROOT/models/piper/en_US-ljspeech-high/en_US-ljspeech-high.onnx}"
ck test -f "$PIPER"
[ -f "$PIPER" ] && echo "Piper voice: $PIPER"
if [ -d "$ROOT/models/whisper" ] || [ -d "$ROOT/models/whisper-base.en" ] || [ -d "$ROOT/models/models--Systran--faster-whisper-base.en" ]; then
  echo "Whisper model folder: present"
else
  echo "WARN: faster-whisper base.en is not downloaded; voice_timeline.py will download it on first use."
fi
ck test -f "$ROOT/studio/resources/Baloo2-ExtraBold.ttf"
ck test -f "$ROOT/projects/city-bank-heist/story.json"
ck test -f "$ROOT/projects/city-bank-heist/timeline.json"
if [ "$fail" -ne 0 ]; then echo "SETUP CHECK FAILED"; exit 1; fi
echo "SETUP CHECK PASSED"
