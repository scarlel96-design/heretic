#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 (3.10+) not found on PATH." >&2
  exit 1
fi

exec python3 desktop.py
