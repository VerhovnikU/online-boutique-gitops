#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

require_kube_context
k create namespace argocd --dry-run=client -o yaml | k apply -f -
mkdir -p "$ROOT_DIR/.tools/manifests"
curl -fsSL "https://raw.githubusercontent.com/argoproj/argo-cd/${ARGOCD_VERSION}/manifests/install.yaml" -o "$ROOT_DIR/.tools/manifests/argocd-install.yaml"
k apply --server-side -n argocd -f "$ROOT_DIR/.tools/manifests/argocd-install.yaml"
k wait --for=condition=Established crd/applications.argoproj.io crd/appprojects.argoproj.io --timeout=180s
for name in argocd-server argocd-repo-server argocd-redis argocd-applicationset-controller argocd-dex-server argocd-notifications-controller; do
  k rollout status deployment/"$name" -n argocd --timeout=600s
done
k rollout status statefulset/argocd-application-controller -n argocd --timeout=600s
k get pods -n argocd
echo 'Geslo prikaži ločeno s scripts/16-show-admin-password.sh; ne vključi ga v dokaze.'
