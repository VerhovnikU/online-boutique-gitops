#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

printf 'Na osebnem računalniku: ssh -N -L %s:127.0.0.1:%s -L %s:127.0.0.1:%s %s\n' "$ARGOCD_PORT" "$ARGOCD_PORT" "$FRONTEND_PORT" "$FRONTEND_PORT" "${1:-uporabnik@streznik}"
echo 'Na strežniku v dveh terminalih zaženi skripti 06 in 07.'
