#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

require_kube_context
"$PYTHON" "$ROOT_DIR/scripts/observe.py" wait "${1:?Navedi celoten GitOps commit SHA}"
