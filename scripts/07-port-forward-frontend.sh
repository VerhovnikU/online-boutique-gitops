#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

require_kube_context
echo "Trgovina: http://localhost:${FRONTEND_PORT}"
k port-forward svc/frontend -n online-boutique "${FRONTEND_PORT}:80" --address 127.0.0.1
