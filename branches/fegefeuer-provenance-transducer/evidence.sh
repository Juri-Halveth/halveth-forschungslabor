#!/usr/bin/env bash
set -eu
cd_script="$(cd -- "$(dirname -- "$0")" && pwd)"
py="${PYTHON:-python3}"
if ! command -v "$py" >/dev/null && [ -z "${PYTHON:-}" ]; then py=python; fi
exec "$py" -B "$cd_script/evidence.py" "$@"
