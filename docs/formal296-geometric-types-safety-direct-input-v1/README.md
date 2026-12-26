# Frozen `095ebfc6` 296-Slot Windows Geometric Types Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows geometric types (`point`/`line`/`lseg`/`box`/`path`/`polygon`/`circle`) safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `dc131d55ee5c34844100d8a533f626c878d30f28f6142a44a5c6f1d5194e987b`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-geometric-types-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `point`/`line`/`lseg`/`box`/`path`/`polygon`/`circle` setup, distance `<->`, containment `<@`, `length`, `area`, `isclosed`, `npoints`, `radius`, `center`, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-geometric-types-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_geometric_types_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `geometricTypesExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
