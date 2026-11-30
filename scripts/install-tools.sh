#!/usr/bin/env bash
# Installs binaries only under this repository. Docker is installed separately.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/lib.sh"
case "$(uname -s)" in Linux) os=linux;; Darwin) os=darwin;; *) echo 'Podprt je Linux ali macOS.' >&2; exit 1;; esac
case "$(uname -m)" in x86_64) arch=amd64;; aarch64|arm64) arch=arm64;; *) exit 1;; esac
mkdir -p "$ROOT_DIR/.tools/bin" "$ROOT_DIR/.tools/downloads"
cd "$ROOT_DIR/.tools/downloads"
check() {
  "$PYTHON" - "$1" "$2" <<'PY'
import hashlib,sys
from pathlib import Path
actual=hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()
expected=Path(sys.argv[2]).read_text().split()[0]
if actual!=expected:raise SystemExit('SHA256 se ne ujema: '+sys.argv[1])
PY
}
file="helm-${HELM_VERSION}-${os}-${arch}.tar.gz"
curl -fsSL "https://get.helm.sh/$file" -o "$file"
curl -fsSL "https://get.helm.sh/$file.sha256sum" -o "$file.sha256sum"
check "$file" "$file.sha256sum"
tar -xzf "$file"
install -m 0755 "$os-$arch/helm" "$ROOT_DIR/.tools/bin/helm"
if [[ "${1:-}" == helm-only ]]; then exit 0; fi
curl -fsSL "https://github.com/kubernetes-sigs/kind/releases/download/${KIND_VERSION}/kind-${os}-${arch}" -o kind
curl -fsSL "https://github.com/kubernetes-sigs/kind/releases/download/${KIND_VERSION}/kind-${os}-${arch}.sha256sum" -o kind.sha256sum
check kind kind.sha256sum
install -m 0755 kind "$ROOT_DIR/.tools/bin/kind"
curl -fsSL "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/${os}/${arch}/kubectl" -o kubectl
curl -fsSL "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/${os}/${arch}/kubectl.sha256" -o kubectl.sha256
check kubectl kubectl.sha256
install -m 0755 kubectl "$ROOT_DIR/.tools/bin/kubectl"
echo 'Orodja so v .tools/bin; projektne skripte jih uporabljajo samodejno.'
