#!/usr/bin/env bash
set -euo pipefail

# Ordinary-180 Batch 1 (30 slots) bound to pgextwin/build-clean-candidate@f285ef1c57b9bc5035a545d015216cee22e2f301
# DRY-RUN BY DEFAULT. Pass --execute only during Muse's authorized dispatch turn.

REPO="pgextwin/build-clean-candidate"
EXPECTED_HEAD="f285ef1c57b9bc5035a545d015216cee22e2f301"
EXPECTED_WF_GIT_SHA="bd4a209aacb70da64a1d562e90611fe57220ae86"
WORKFLOW="build-extension.yml"
EXTENSIONS=(anon credcheck duckdb_fdw index_advisor ip4r pg_background)
MAJORS=(15 16 17 18 19)

EXECUTE=0
SINGLE_SLOT=0
SKIP_LIVE_CHECK=0

for arg in "$@"; do
  case "$arg" in
    --execute) EXECUTE=1 ;;
    --single-slot) SINGLE_SLOT=1 ;;
    --skip-live-check) SKIP_LIVE_CHECK=1 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

if [[ "$SKIP_LIVE_CHECK" -eq 0 ]]; then
  LIVE_HEAD="$(gh api "repos/${REPO}/commits/main" --jq '.sha')"
  if [[ "$LIVE_HEAD" != "$EXPECTED_HEAD" ]]; then
    echo "ABORT: ${REPO} main HEAD is ${LIVE_HEAD}, expected ${EXPECTED_HEAD}" >&2
    exit 1
  fi
  LIVE_WF_SHA="$(gh api "repos/${REPO}/contents/.github/workflows/${WORKFLOW}?ref=${EXPECTED_HEAD}" --jq '.sha')"
  if [[ "$LIVE_WF_SHA" != "$EXPECTED_WF_GIT_SHA" ]]; then
    echo "ABORT: ${WORKFLOW} git SHA is ${LIVE_WF_SHA}, expected ${EXPECTED_WF_GIT_SHA}" >&2
    exit 1
  fi
  echo "PREFLIGHT OK: ${REPO}@${EXPECTED_HEAD} (${WORKFLOW} git_sha=${EXPECTED_WF_GIT_SHA})"
fi

run_or_print() {
  if [[ "$EXECUTE" -eq 1 ]]; then
    "$@"
  else
    printf '[DRY-RUN] %q ' "$@"
    printf '\n'
  fi
}

if [[ "$SINGLE_SLOT" -eq 1 ]]; then
  for ext in "${EXTENSIONS[@]}"; do
    for major in "${MAJORS[@]}"; do
      run_or_print gh workflow run "$WORKFLOW" --repo "$REPO" --ref main -f "extension=${ext}" -f "pg_majors=${major}"
    done
  done
else
  for ext in "${EXTENSIONS[@]}"; do
    run_or_print gh workflow run "$WORKFLOW" --repo "$REPO" --ref main -f "extension=${ext}" -f "pg_majors=15,16,17,18,19"
  done
fi
