#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

"$PYTHON" "$ROOT_DIR/scripts/edit-values.py" loadgenerator "${1:-false}"
echo 'Preglej diff, nato commit in push. Najprej dokaži obstoj pri true, šele nato odstranjevanje pri false.'
