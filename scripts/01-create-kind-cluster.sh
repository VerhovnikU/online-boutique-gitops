#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

require_cmd kind
require_cmd docker
mkdir -p "${ROOT_DIR}/.tools"
export KIND_EXPERIMENTAL_PROVIDER=docker
if kind get clusters | grep -qx "${CLUSTER_NAME}"; then
  kind export kubeconfig --name "$CLUSTER_NAME" --kubeconfig "$KUBECONFIG"
else
  kind create cluster --name "$CLUSTER_NAME" --image "$KIND_NODE_IMAGE" \
    --config "$ROOT_DIR/kind/kind-config.yaml" --kubeconfig "$KUBECONFIG" --wait 180s
fi
require_kube_context
k wait --for=condition=Ready nodes --all --timeout=180s
k get nodes -o wide
