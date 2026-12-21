#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if command -v python3 >/dev/null && python3 -c 'import sys; sys.exit(sys.version_info < (3,11))' 2>/dev/null; then
    py=python3
else
    py=python
fi
exec "$py" -B -X utf8 "$here/spiegel_cli.py" "$@"
