#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

if [[ "${1:-}" != "--confirm-delete" ]]; then
  echo "Odstranitev testne gruče in vseh njenih podatkov: $0 --confirm-delete" >&2; exit 1
fi
require_cmd kind
kind delete cluster --name "$CLUSTER_NAME"
