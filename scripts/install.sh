#!/usr/bin/env bash
# Pasang skill net-hunt-id dari clone ini tanpa perlu pip/pipx.
# Contoh: bash scripts/install.sh --target all
#         bash scripts/install.sh --dest ./.claude/skills --force
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python3}"

if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "error: $PYTHON tidak ditemukan; butuh Python >= 3.10" >&2
  exit 2
fi

PYTHONPATH="$ROOT/src${PYTHONPATH:+:$PYTHONPATH}" "$PYTHON" -m nh skills install "$@"

if ! command -v nh >/dev/null 2>&1; then
  echo
  echo "CLI 'nh' belum ada di PATH. Pasang dengan:"
  echo "  pipx install \"$ROOT\""
fi
