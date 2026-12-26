# Frozen `095ebfc6` 296-Slot CLI (`pgextwin.exe`) Install & PostgreSQL 15–19 SQL Smoke-Test Direct-Input Matrix (`0/296 -> 296/296`)

## Numerator Impact
- **Frozen-`095ebfc6` 296-slot CLI install & PostgreSQL SQL smoke-test verification direct-input coverage**: **`0/296 -> 296/296` (+296)** across all **63 extensions** (PG15–19).
- **Execution & formal counters (unchanged)**: `executedCount = 0/296`, `formalVerificationPassedCount = 0/296`, `formalCatalogInclusionCount = 0/296`.

## Purpose & Non-Duplication
Immediately downstream of `#1087` (post-build catalog-v4 & release-manifest assembly direct input) and `#1082` (28 bridge edges), this pack provides Muse's machine-readable **per-slot `pgextwin.exe` install, verify, PostgreSQL SQL smoke-test, and uninstall direct-input matrix** for all 296 frozen `095ebfc6` slots:
- Exact per-slot `pgextwin install` / `list` / `verify` / `uninstall` command sequences with bridge central-provider prerequisites ordered first (`12` slots).
- Exact PostgreSQL SQL smoke-test statements (`pg_available_extensions`, `CREATE EXTENSION ... CASCADE`, `pg_extension`, `DROP EXTENSION`) and `shared_preload_libraries` flags (`100` slots).
- Expected package member checks (native DLL vs. SQL-only `62` slots, plus `NOTICE` + validated SPDX 2.3 sidecar for all `83` NOTICE slots) and explicit `HOLD-OWN-01` Policy A gate on `timeseries|15..18` (`4` slots).
- Zero fabricated execution results (`executionStatus = NOT_EXECUTED_DIRECT_INPUT_ONLY`).

## Breakdown by PostgreSQL Major Version

| PG Major | Slots |
|---|---:|
| PG15 | 59 |
| PG16 | 61 |
| PG17 | 61 |
| PG18 | 62 |
| PG19 | 53 |

## Frozen Candidate Anchors
- **Frozen HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **Matrix JSONL SHA-256**: `ba8d6af3267885ba2c1e8310883d080740af2c7c3eac2ce840957a2b139fe7d2`

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/cli-install-smoke-matrix-296-frozen-095ebfc6-direct-input-v1/test_cli_install_smoke_matrix_296.py
```
