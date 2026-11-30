#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib.sh"

url="http://127.0.0.1:${FRONTEND_PORT}"
require_cmd curl
mkdir -p "$ROOT_DIR/evidence"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
file="$ROOT_DIR/evidence/${stamp}-http.txt"
for path in / /_healthz; do
  code="$(curl --fail --silent --show-error --max-time 20 --output /dev/null --write-out '%{http_code}' "$url$path")"
  printf '%s %s %s\n' "$(date -u +%FT%TZ)" "$path" "$code" | tee -a "$file"
done
echo 'To preveri samo HTTP odziv. Košarico in testni nakup preveri ročno po navodilih.'
