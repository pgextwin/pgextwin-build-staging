# Frozen `095ebfc6` 296-Slot Windows `bytea` & Binary Encoding/Hash Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `bytea` & binary encoding/hash safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Requested window functions safety is already covered by draft PR `#1168` (`rehearsal/formal296-aggregate-window-safety-direct-input-v1`); switched to unimplemented `bytea` & binary encoding/hash functions safety.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `9bd37f0ebc66f68569a89663c31f99a4674bca8ba4e6fbf5a695d23404738c33`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-bytea-binary-encoding-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `bytea` NUL/CRLF binary I/O, `encode`/`decode` (`hex` & `base64`) round-trip, `octet_length`/`get_byte`/`set_byte`/`substring`/`position` binary operations, `sha256`/`md5` digest verification, 4 KiB TOAST/detoast round-trip, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-bytea-binary-encoding-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_bytea_binary_encoding_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `byteaBinaryEncodingExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
