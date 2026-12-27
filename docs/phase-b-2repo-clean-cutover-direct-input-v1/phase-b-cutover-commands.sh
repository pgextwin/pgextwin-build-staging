#!/usr/bin/env bash
set -euo pipefail

# Phase B 2-Repo Clean Cutover Direct-Input Runner
# DRY-RUN BY DEFAULT. Requires BOTH --g1-confirmed AND --execute during Muse's authorized post-G1 cutover turn.
# Never run before G1 final confirmation.

OLD_BUILD_ID=1405931353
OLD_CATALOG_ID=1405939279
CLEAN_BUILD_ID=1512723678
CLEAN_CATALOG_ID=1512723737

EXECUTE=0
G1_CONFIRMED=0

for arg in "$@"; do
  case "$arg" in
    --execute) EXECUTE=1 ;;
    --g1-confirmed) G1_CONFIRMED=1 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

if [[ "$EXECUTE" -eq 1 && "$G1_CONFIRMED" -ne 1 ]]; then
  echo "ABORT: --execute requires explicit --g1-confirmed after G1 final confirmation." >&2
  exit 1
fi

run_cmd() {
  if [[ "$EXECUTE" -eq 1 ]]; then
    "$@"
  else
    echo "[DRY-RUN] $*"
  fi
}

# Preflight ID verification (when executing)
if [[ "$EXECUTE" -eq 1 ]]; then
  test "$(gh api repos/pgextwin/build --jq '.id')" = "$OLD_BUILD_ID"
  test "$(gh api repos/pgextwin/catalog --jq '.id')" = "$OLD_CATALOG_ID"
  test "$(gh api repos/pgextwin/build-clean-candidate --jq '.id')" = "$CLEAN_BUILD_ID"
  test "$(gh api repos/pgextwin/catalog-clean-candidate --jq '.id')" = "$CLEAN_CATALOG_ID"
fi

# Unit 1: build pair cutover (rename old -> build-dev & privatize FIRST to avoid name collision)
run_cmd gh repo rename build-dev --repo pgextwin/build --yes
run_cmd gh repo edit pgextwin/build-dev --visibility private --accept-visibility-change-consequences
run_cmd gh repo rename build --repo pgextwin/build-clean-candidate --yes
run_cmd gh repo edit pgextwin/build --visibility public --accept-visibility-change-consequences

# Unit 2: catalog pair cutover (rename old -> catalog-dev & privatize FIRST to avoid name collision)
run_cmd gh repo rename catalog-dev --repo pgextwin/catalog --yes
run_cmd gh repo edit pgextwin/catalog-dev --visibility private --accept-visibility-change-consequences
run_cmd gh repo rename catalog --repo pgextwin/catalog-clean-candidate --yes
run_cmd gh repo edit pgextwin/catalog --visibility public --accept-visibility-change-consequences

# Post-cutover read-only verification
run_cmd gh api repos/pgextwin/build-dev --jq '{full_name,id,visibility,private}'
run_cmd gh api repos/pgextwin/build --jq '{full_name,id,visibility,private}'
run_cmd gh api repos/pgextwin/catalog-dev --jq '{full_name,id,visibility,private}'
run_cmd gh api repos/pgextwin/catalog --jq '{full_name,id,visibility,private}'
