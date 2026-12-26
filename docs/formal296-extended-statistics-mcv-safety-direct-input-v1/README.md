# Frozen `095ebfc6` 296-Slot Windows Extended Multivariate Statistics (`CREATE STATISTICS` / MCV / `pg_stats_ext`) Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows extended multivariate statistics (`CREATE STATISTICS` / MCV / `pg_stats_ext`) safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Confirmed both LISTEN/NOTIFY (`#1159`) and 2PC/prepared transactions (`#1156`) already exist in open draft PRs; switched to unimplemented **Windows extended multivariate statistics (`CREATE STATISTICS` / `ndistinct`, `dependencies`, `mcv`, expression statistics, `pg_stats_ext`, `pg_stats_ext_exprs`) safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `65fc89f6b56794c1e9b5a0d92742ec43c460d60be449364a930803fc4abab7c6`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-extended-statistics-mcv-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CREATE STATISTICS ... (ndistinct, dependencies, mcv)`, expression statistics, `ANALYZE`, `pg_statistic_ext` / `pg_stats_ext` / `pg_stats_ext_exprs` inspection, `ALTER STATISTICS ... SET STATISTICS 200`, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-extended-statistics-mcv-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_extended_statistics_mcv_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `extendedStatisticsMcvExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
