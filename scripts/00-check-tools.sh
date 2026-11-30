#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

for tool in docker kind kubectl helm git curl "$PYTHON"; do require_cmd "$tool"; done
docker info --format 'Docker {{.ServerVersion}}; CPU {{.NCPU}}; RAM {{.MemTotal}} B'
kind version
kubectl version --client=true
helm version --short
"$PYTHON" --version
if [[ "$(uname -m)" != x86_64 ]]; then echo 'ARM: pred izvedbo preveri podporo vseh izvornih slik; osnovni scenarij je Ubuntu x86_64.'; fi
