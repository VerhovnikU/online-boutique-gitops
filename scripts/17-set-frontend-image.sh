#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

"$PYTHON" "$ROOT_DIR/scripts/edit-values.py" image "${1:?Repozitorij slike}" "${2:?Tag}" "${3:-}"
