#!/usr/bin/env bash
set -euo pipefail
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
unset PYTHONHOME PYTHONPATH
exec /usr/bin/python3 -u "${BASH_SOURCE[0]%/*}/workflow.py" "$@" </dev/null
