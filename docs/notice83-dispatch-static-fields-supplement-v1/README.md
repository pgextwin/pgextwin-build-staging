# Final Dispatch Input Audit & NOTICE-83 Static Fields Supplement (v1)

- **Target Live Candidate**: `pgextwin/private-prep@candidate/final-296-v1` HEAD `3525b403ee04f0a4150b42670fbd0a0f23b75715`
- **Cohort Audit Results**:
  - **bridge 28/28** (PR `#881`, HEAD `7e1504b23dcc0bfe88fb2a0ae3589b850ac3d724`): static input gaps **0** (all 28 edges / 12 runtime owners / 12 producer ops complete; candidate repo still requires `#847`+`#850` apply before live rollover dispatch).
  - **`plpgsql_check` 5/5** (PR `#880` HEAD `ea34571c3f4ecb3c82eb1cb692f78d28a1a61da7` + PR `#883` HEAD `a5b7c6b2aa753e0600f21b7bf1d44b75b058ebcf`): static input gaps **0** (all 5 slots include `planned_scope`, `source_intake_mode`, `effective_recipe_sha256`, `sdkExpected`, 2 pinned tool wheels, and expected verdict).
  - **NOTICE 83/83** (PR `#883`, HEAD `a5b7c6b2aa753e0600f21b7bf1d44b75b058ebcf`): static per-slot `planned_scope`, `source_intake_mode`, `sdkUrl`, `needsWinflex` (8 slots), `needsCurl` (5 slots), and `adapterExternalFetchKind` (15 slots: 5 `h3-core-cmake-fetchcontent` + 10 `meson-ninja-pypi-wheels`) were absent from `#883` `slots-88.jsonl` and are **83/83 supplemented** verbatim in `notice83-static-dispatch-fields.jsonl` from `pgextwin/private-prep@3525b403ee04f0a4150b42670fbd0a0f23b75715`.

## Extra Receipt / Fetch Flags Summary (NOTICE 83)

| Flag / Category | Count | Slots |
| --- | ---: | --- |
| `needsWinflex` (`--winflex-receipt`) | 8 | `pg_tle\|15..19`, `pg_hint_plan\|17..19` |
| `needsCurl` (`--curl-receipt`) | 5 | `http\|15..19` |
| `adapterExternalFetchKind=h3-core-cmake-fetchcontent` | 5 | `h3\|15..19` |
| `adapterExternalFetchKind=meson-ninja-pypi-wheels` | 10 | 10 slots in `notice-61-slot-manifest.json` |

## Non-Fabricable Prerequisites (Operator / Maintainer Supplied)
- **Bridge 28 candidate wiring**: PR `#847` + PR `#850` applied to `pgextwin/private-prep@candidate/final-296-v1` + 296 `effective-recipes.json` recomputation.
- **Per-slot dispatch-time dynamic inputs (all cohorts)**: `live-preflight.json`, `sdk-receipt.json`, `isolation-receipt.json`, fresh genuine per-slot `approval.json`, locally packed `sdk_preflight` / `private_input_envelope`, plus `winflex-receipt.json` (8 NOTICE slots) and `curl-receipt.json` (5 NOTICE slots).

## Offline Check
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/notice83-dispatch-static-fields-supplement-v1/test_notice83_static_supplement.py
```
