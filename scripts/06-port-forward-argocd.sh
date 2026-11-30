#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

require_kube_context
echo "Argo CD: https://localhost:${ARGOCD_PORT}"
k port-forward svc/argocd-server -n argocd "${ARGOCD_PORT}:443" --address 127.0.0.1
