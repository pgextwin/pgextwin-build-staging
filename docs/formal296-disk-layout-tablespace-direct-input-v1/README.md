# Frozen `095ebfc6` 296-Slot Windows Disk-Footprint, `lib`/`share` Install-Layout & Tablespace Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows disk-footprint, `lib`/`share` install-layout & tablespace direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `2b147ed88e2ea7edd3c0d75b4197859b3fbf417a4bf53c005715b01c728c6267`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-disk-layout-tablespace.jsonl`: 296 canonical direct-input rows with expected `share/extension/<ext>.control` & `lib/*<ext>*.dll` layout templates, PowerShell disk-footprint measurement commands, `pg_total_relation_size` extension storage SQL, `pg_tablespace` catalog SQL, provenance pins, and zeroed receipt templates.
2. `formal296-disk-layout-tablespace-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_disk_layout_tablespace.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `footprintMeasuredCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
