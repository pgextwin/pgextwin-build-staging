# Frozen `095ebfc6` 296-Slot Windows Generated Columns Safety Direct-Input Pack

- **Scope distinction**: Identity columns (`GENERATED ALWAYS/BY DEFAULT AS IDENTITY`) are already covered in `#1170` (`sequences & identity columns`), so this pack is scoped strictly to computed **generated columns** (`GENERATED ALWAYS AS (...) STORED` across all 296 slots, plus `VIRTUAL` generated columns on PG 18–19 = 115 slots).
- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows generated columns safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `e12dbea92b4a5bd5cd7054cb09e78918885a75b2a0188c9752ee2c2bbafe3409`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - PG 18–19 `VIRTUAL` generated-column slots: `115`
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-generated-columns-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `GENERATED ALWAYS AS (...) STORED` columns, `UPDATE` recomputation, `pg_attribute.attgenerated = 's'` & `pg_attrdef` catalog checks, index scan on stored generated column, PG 18–19 `VIRTUAL` generated column probe, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-generated-columns-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_generated_columns_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `generatedColumnsExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
