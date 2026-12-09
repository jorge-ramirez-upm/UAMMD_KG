#!/usr/bin/env bash
set -euo pipefail
export MPLBACKEND=Agg
exec env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
  /usr/bin/python3 "$(dirname -- "$0")/run.py" "$@"
