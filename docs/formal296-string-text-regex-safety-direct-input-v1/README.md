# Frozen `095ebfc6` 296-Slot Windows String/Text-Function & Regular-Expression Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows string/text-function & regular-expression safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `40e8f8025201924432d09adeb8351ce1a61590b7f76e4989b95b2ca42b4e5c09`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-string-text-regex-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `btrim`/`char_length`/`strpos`/`substr`/`replace`/`split_part`/`format`, `LIKE`/`ILIKE`/`SIMILAR TO` with explicit `ESCAPE`, POSIX regex operators (`~`, `~*`, `!~`), `regexp_match`, `regexp_replace`, `regexp_count`, and `regexp_split_to_table` round-trip SQL, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-string-text-regex-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_string_text_regex_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `stringTextRegexExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
