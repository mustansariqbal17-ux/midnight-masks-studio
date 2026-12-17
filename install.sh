#!/usr/bin/env bash
# Midnight Masks studio installer: macOS Apple Silicon is the tested target.
# It installs Python dependencies, Blender 4.5.9 LTS, the local Piper voice and
# the faster-whisper base.en model. No API keys or other AI models are needed
# to rebuild the included film.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
if [ -f "$ROOT/config.env" ]; then
  # Reuse an existing local Blender path on reruns; never read secrets from it.
  # shellcheck disable=SC1091
  source "$ROOT/config.env"
fi
BL_VERSION="4.5.9"
BL_HASH_ARM="e3a3d7aac381fb4e4d05197f99cd8899484d7e8bc4497c134066e6733f372238"
BL_HASH_X64="00c8a433504291374bfa045c0c2d708a779f8abc8400b4718fdd11c117486fa4"
PIPER_ONNX_URL="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high/en_US-ljspeech-high.onnx"
PIPER_JSON_URL="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high/en_US-ljspeech-high.onnx.json"
PIPER_ONNX_SHA="5d4f08ba6a2a48c44592eed3ce56bf85e9de3dd4e20df90541ae68a8310c029a"

say(){ printf '\n== %s ==\n' "$*"; }
need(){ command -v "$1" >/dev/null 2>&1 || { echo "Missing required command: $1"; exit 2; }; }

say "Checking system tools"
need curl
need ffmpeg
command -v ffprobe >/dev/null 2>&1 || { echo "Missing required command: ffprobe"; exit 2; }
case "$(uname -s)" in Darwin) ;; *) echo "This installer is tested on macOS. On Linux set BLENDER_BIN to Blender 4.5.9 and run the Python steps manually."; esac

say "Creating isolated Python environment"
if command -v uv >/dev/null 2>&1; then
  if [ ! -x "$ROOT/.venv/bin/python" ]; then uv venv --python 3.12 "$ROOT/.venv"; fi
  uv pip install --python "$ROOT/.venv/bin/python" --upgrade pip >/dev/null 2>&1 || true
  uv pip install --python "$ROOT/.venv/bin/python" -r "$ROOT/requirements.txt"
else
  PY="${PYTHON_BIN:-}"
  if [ -z "$PY" ]; then
    for p in python3.12 python3.11 python3.10 python3; do
      if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; assert sys.version_info >= (3,10)' 2>/dev/null; then PY="$p"; break; fi
    done
  fi
  [ -n "$PY" ] || { echo "Need Python 3.10+ or uv. Install uv (https://docs.astral.sh/uv/) or Python 3.12 and rerun."; exit 2; }
  [ -x "$ROOT/.venv/bin/python" ] || "$PY" -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/python" -m pip install --upgrade pip
  "$ROOT/.venv/bin/python" -m pip install -r "$ROOT/requirements.txt"
fi
PYTHON="$ROOT/.venv/bin/python"

say "Locating Blender ${BL_VERSION} LTS"
BLENDER_BIN="${BLENDER_BIN:-}"
if [ -z "$BLENDER_BIN" ]; then
  for cand in "/Applications/Blender.app/Contents/MacOS/Blender" "/Applications/Blender 4.5.app/Contents/MacOS/Blender" "$ROOT/tools/blender/Blender.app/Contents/MacOS/Blender"; do
    if [ -x "$cand" ]; then BLENDER_BIN="$cand"; break; fi
  done
fi
if [ -z "$BLENDER_BIN" ] || [ ! -x "$BLENDER_BIN" ]; then
  if [ "$(uname -s)" != "Darwin" ]; then
    echo "Set BLENDER_BIN=/path/to/blender and rerun. Download: https://download.blender.org/release/Blender4.5/"; exit 2
  fi
  arch="$(uname -m)"; fname="blender-${BL_VERSION}-macos-arm64.dmg"; hash="$BL_HASH_ARM"
  if [ "$arch" != "arm64" ]; then fname="blender-${BL_VERSION}-macos-x64.dmg"; hash="$BL_HASH_X64"; fi
  mkdir -p "$ROOT/tools/blender_dl" "$ROOT/tools/blender"
  dmg="$ROOT/tools/blender_dl/$fname"
  if [ ! -f "$dmg" ]; then
    say "Downloading Blender ${BL_VERSION} (about 300 MB)"
    curl -fL --retry 3 -o "$dmg" "https://download.blender.org/release/Blender4.5/$fname"
  fi
  echo "Verifying Blender SHA-256"
  actual="$(shasum -a 256 "$dmg" | awk '{print $1}')"
  [ "$actual" = "$hash" ] || { echo "Blender checksum mismatch: $actual"; exit 3; }
  mnt="$(mktemp -d)"
  hdiutil attach -nobrowse -quiet -mountpoint "$mnt" "$dmg"
  rm -rf "$ROOT/tools/blender/Blender.app"
  cp -R "$mnt/Blender.app" "$ROOT/tools/blender/Blender.app"
  hdiutil detach -quiet "$mnt" || true; rmdir "$mnt" || true
  BLENDER_BIN="$ROOT/tools/blender/Blender.app/Contents/MacOS/Blender"
fi
[ -x "$BLENDER_BIN" ] || { echo "Blender executable not found: $BLENDER_BIN"; exit 2; }
"$BLENDER_BIN" --version | head -1

say "Installing the local Piper narrator"
mkdir -p "$ROOT/models/piper/en_US-ljspeech-high"
PIPER="$ROOT/models/piper/en_US-ljspeech-high/en_US-ljspeech-high.onnx"
if [ -n "${PIPER_MODEL_SRC:-}" ] && [ -f "${PIPER_MODEL_SRC}" ]; then
  cp "$PIPER_MODEL_SRC" "$PIPER"
  [ -f "${PIPER_MODEL_SRC}.json" ] && cp "${PIPER_MODEL_SRC}.json" "$PIPER.json"
else
  [ -f "$PIPER" ] || curl -fL --retry 3 -o "$PIPER" "$PIPER_ONNX_URL"
  [ -f "$PIPER.json" ] || curl -fL --retry 3 -o "$PIPER.json" "$PIPER_JSON_URL"
fi
[ -f "$PIPER.json" ] || { echo "Missing Piper config JSON"; exit 3; }
actual="$(shasum -a 256 "$PIPER" | awk '{print $1}')"
[ "$actual" = "$PIPER_ONNX_SHA" ] || { echo "Piper checksum mismatch: $actual"; exit 3; }
echo "Piper voice: $PIPER"

say "Preparing local faster-whisper base.en"
if [ -n "${WHISPER_MODEL_SRC:-}" ] && [ -d "${WHISPER_MODEL_SRC}" ]; then
  rm -rf "$ROOT/models/whisper-base.en"; mkdir -p "$ROOT/models/whisper-base.en"
  # copy dereferenced model files (HuggingFace snapshots are symlink trees)
  find -L "${WHISPER_MODEL_SRC}" -maxdepth 1 -type f -exec cp {} "$ROOT/models/whisper-base.en/" \;
else
  "$PYTHON" - <<'PY'
from pathlib import Path
from faster_whisper import WhisperModel
root = Path('models/whisper'); root.mkdir(parents=True, exist_ok=True)
# Constructing the model downloads it once if absent; it is local afterwards.
WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4, download_root=str(root))
print('whisper model ready in', root.resolve())
PY
fi

say "Writing local configuration"
cat > "$ROOT/config.env" <<EOF
# Generated by install.sh. Local absolute paths only; git-ignored.
BLENDER_BIN="$BLENDER_BIN"
PYTHON="$PYTHON"
EOF
chmod +x "$ROOT"/*.sh "$ROOT/scripts/"*.sh 2>/dev/null || true

say "Verifying the install"
"$ROOT/scripts/check_setup.sh"
say "Installed. Rebuild the film with: ./make_midnight_masks.sh --final"
