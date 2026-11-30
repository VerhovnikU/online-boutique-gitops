#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/lib.sh"
target="${1:?Navedi novo mapo, na primer ../online-boutique-app}"
if [[ -e "$target" ]]; then echo 'Ciljna mapa že obstaja; ne prepisujem je.' >&2; exit 1; fi
git clone --branch "$BOUTIQUE_VERSION" --single-branch https://github.com/GoogleCloudPlatform/microservices-demo.git "$target"
git -C "$target" checkout -b main "$BOUTIQUE_COMMIT"
git -C "$target" remote rename origin upstream
if [[ -d "$target/.github/workflows" ]]; then
  mv "$target/.github/workflows" "$target/.github/upstream-workflows-disabled"
fi
mkdir -p "$target/.github/workflows"
cp "$ROOT_DIR/examples/app-repo-workflows/build-frontend-and-update-gitops.yml" "$target/.github/workflows/"
echo 'Pripravljeno. Preglej spremembe, naredi commit, dodaj svoj origin in objavi main po navodilih.'
