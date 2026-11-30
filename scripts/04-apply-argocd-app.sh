#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

require_kube_context
if grep -q 'UPORABNIK' "$ROOT_DIR/argocd/online-boutique-application.yaml"; then echo 'Najprej nastavi .env in izvedi skripto 03.' >&2; exit 1; fi
k create namespace online-boutique --dry-run=client -o yaml | k apply -f -
k apply -f "$ROOT_DIR/argocd/online-boutique-project.yaml"
k apply -f "$ROOT_DIR/argocd/online-boutique-application.yaml"
k get application online-boutique -n argocd
