# Parity (`--parity`: `C`/`N`/`D`/`R`/`P`) & Website Filter Consistency Validator (`parity-and-site-filters-validator-v1`)

Offline read-only validator and execution evidence checking cross-layer consistency across:
1. **Catalog authoritative packages** (`pgextwin/catalog` `packages/*.json`, 53 packages)
2. **CLI** (`dotnet/src/PgExtWin.Cli/*.cs`)
3. **Website search/filter layer** (`site/assets/site.js`, built `filters.*.json`, `en/index.html`, `ja/index.html`, `en/cli.html`, `ja/cli.html`)

## Governance & Scope Guardrails
- **Mode**: Offline static validator + execution evidence preservation (draft PR only).
- **Governance baseline**: Diagnosed `296/296` slots, repair pending `0`, formal binding `0/296`.
- **No prohibited actions**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, and no production data mutation (`inputsUnchanged: true`, `64` files audited unchanged).

## Audited Source Snapshot
- **Repository**: `pgextwin/catalog` (`69cebbe314d2f0ae44406d215c6184c30ded020b`) + offline static site build (`scripts/build_pages.py --inputs site/inputs.json`)
- **Scanned**: `53` catalog packages, `53` Website extension filter entries, `74` Website landscape entries, `64` audited input files.

## Self-Test Result (`--self-test`)
- **Result**: **PASS (7/7 cases)** — recorded in `self-test.json`.
- Verified detection of: clean 3-layer `C`/`N`/`D`/`R`/`P` pass, missing catalog `parity`, missing CLI `--parity`, missing CLI parity code (`P`), notation drift (`c`/`compat`), catalog-vs-Website parity count mismatch, and missing Website `#parity-filter` UI control.

## Measured Execution Results
- **Validator Execution Status**: `PASS_VALIDATOR_EXECUTED_FINDINGS_RECORDED`
- **Parity Axis (`--parity`: `C`/`N`/`D`/`R`/`P`) Verdict**: **`HOLD` (`4` missing-implementation findings)**
- **Existing Implemented Filter/Classification Axis Verdict**: **PASS (`7/7` checks passed, `0` failed)**

### 1. Parity (`C`/`N`/`D`/`R`/`P`) Cross-Layer Audit (`HOLD`)
| Layer | Check | Result | Detail |
| --- | --- | --- | --- |
| Catalog (`packages/*.json`) | `CATALOG_PARITY_FIELD_MISSING` | **HOLD** | `0/53` packages have `parity` field (`53/53` missing; `0` notation drift) |
| CLI (`dotnet/src/PgExtWin.Cli/*.cs`) | `CLI_PARITY_FLAG_MISSING` | **HOLD** | `--parity` flag is not yet implemented (`0` codes) |
| Website (`filters.*.json`) | `WEBSITE_FILTERS_PARITY_FIELD_MISSING` | **HOLD** | `0/53` extension filter rows have `parity` field (`53/53` missing) |
| Website (`en/index.html`, `ja/index.html`) | `WEBSITE_PARITY_FILTER_CONTROL_MISSING` | **HOLD** | `#parity-filter` UI control is not yet present |

### 2. Existing Implemented Filter/Classification Axis (`7/7 PASS`)
- **Roster parity**: Catalog `53` packages == Website `filters.*.json` `53` extensions (`0` missing, `0` extra).
- **Home filters (`#pg-filter`, `#req-filter`, `preload`)**: EN/JA dropdown options 100% consistent (`15–19`; `all`/`no-preload`/`no-archived`/`hybrid`); `preload` values valid (`shared: 17`, `none: 29`, `optional: 5`, `either: 2`).
- **Landscape filters (`#landscape-filter`, `#landscape-source-filter`)**: EN/JA dropdown options 100% consistent with `site.js` route sets (`implemented: 53`, `external-direct: 8`, `external-standalone: 2`, `candidate: 7`, `license-excluded: 3`, `not-planned: 2`; `sourceTypes`: `upstream-official: 5`, `community: 4`, `vendor: 3`).
- **Advisory (`1` item)**: `ZERO_MATCH_DROPDOWN_OPTION` — `cli.html#landscape-source-filter` includes `'package-manager'` with `0` current matching entries in `filters.*.json`.
