#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

require_kube_context
k get secret argocd-initial-admin-secret -n argocd -o json | "$PYTHON" -c 'import sys,json,base64; print(base64.b64decode(json.load(sys.stdin)["data"]["password"]).decode())'
