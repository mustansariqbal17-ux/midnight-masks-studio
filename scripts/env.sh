#!/usr/bin/env bash
# Source this from the repository root: source scripts/env.sh
set -euo pipefail
if [ -n "${BASH_VERSION:-}" ]; then
  _ENV_SRC="${BASH_SOURCE[0]}"
elif [ -n "${ZSH_VERSION:-}" ]; then
  _ENV_SRC="${(%):-%x}"
else
  _ENV_SRC="$0"
fi
ROOT="$(cd "$(dirname "$_ENV_SRC")/.." && pwd)"
unset _ENV_SRC
if [ -f "$ROOT/config.env" ]; then
  # shellcheck disable=SC1091
  source "$ROOT/config.env"
fi
export PYTHON="${PYTHON:-$ROOT/.venv/bin/python}"
if [ -z "${BLENDER_BIN:-}" ]; then
  for cand in "$ROOT/tools/blender/Blender.app/Contents/MacOS/Blender" "/Applications/Blender.app/Contents/MacOS/Blender" "/Applications/Blender 4.5.app/Contents/MacOS/Blender" "/usr/bin/blender" "$(command -v blender 2>/dev/null || true)"; do
    if [ -n "$cand" ] && [ -x "$cand" ]; then export BLENDER_BIN="$cand"; break; fi
  done
fi
export REPO_ROOT="$ROOT"
export BANK_PROJECT="$ROOT/projects/city-bank-heist"
