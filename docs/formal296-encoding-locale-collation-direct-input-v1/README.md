# Frozen `095ebfc6` 296-Slot Windows UTF-8 Encoding, Locale / Collation & Unicode Round-Trip Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows UTF-8 encoding, locale/collation & Unicode round-trip direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `d099cf08b06ba298ae8c8972a0dae8fd18d6e757ea0934ed638f42b52a3fe449`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - Target encoding: `UTF8` (expected Unicode sample `日本語-é-α` UTF-8 byte length: `15` bytes — verified by test below)

## Contents
1. `formal296-encoding-locale-collation.jsonl`: 296 canonical direct-input rows with `pg_database` encoding/locale check SQL, Unicode round-trip SQL, `pg_collation` version check SQL, Windows PowerShell `PGCLIENTENCODING=UTF8` probe templates, provenance pins, and zeroed receipt templates.
2. `formal296-encoding-locale-collation-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_encoding_locale_collation.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `encodingLocaleExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
