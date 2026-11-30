#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# Allow WAIT_TIMEOUT=300 bash scripts/13-wait-revision.sh ... to override .env.
diploma_wait_timeout_override="${WAIT_TIMEOUT-}"
source "${ROOT_DIR}/versions.env"
if [[ -f "${ROOT_DIR}/.env" ]]; then
  set -a
  source "${ROOT_DIR}/.env"
  set +a
fi
export CLUSTER_NAME="${CLUSTER_NAME:-online-boutique-gitops}"
export GITOPS_REPO_URL="${GITOPS_REPO_URL:-https://github.com/UPORABNIK/online-boutique-gitops.git}"
export GITOPS_BRANCH="${GITOPS_BRANCH:-main}"
export ARGOCD_PORT="${ARGOCD_PORT:-8080}"
export FRONTEND_PORT="${FRONTEND_PORT:-8081}"
export WAIT_TIMEOUT="${diploma_wait_timeout_override:-${WAIT_TIMEOUT:-600}}"
unset diploma_wait_timeout_override
export APP_NAMESPACE=online-boutique ARGOCD_NAMESPACE=argocd
export PATH="${ROOT_DIR}/.tools/bin:${PATH}"
export PYTHON="${PYTHON:-python3}"
export KUBECONFIG="${ROOT_DIR}/.tools/kubeconfig"
require_cmd() { command -v "$1" >/dev/null || { echo "Manjka orodje: $1" >&2; exit 1; }; }
require_kube_context() {
  require_cmd kubectl
  kubectl --context "kind-${CLUSTER_NAME}" get namespace kube-system >/dev/null
}
k() { kubectl --context "kind-${CLUSTER_NAME}" "$@"; }
