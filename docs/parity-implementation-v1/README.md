# Parity Implementation (`0/4` → `4/4`) — Candidate Staging Draft

Candidate-branch-equivalent staging implementation resolving all **4/4** canonical parity findings (`HOLD-IMPL-02` / PR `#625`) across Catalog, CLI, and Website against `pgextwin/catalog@69cebbe314d2f0ae44406d215c6184c30ded020b`, verified with the existing unmodified `scripts/validate-parity-and-site-filters.py` (SHA-256 `4c4a832f298b26700f07efa9bf33e34c16717ea17ed9ed3cdf8bf1f0305887a8`, no new pass/fail gate introduced).

## Grounding (`C33 / N15 / D6 / R8 / P1 = 63 extensions / 296 slots`)
Derived from existing records (`PR #576` `formal-candidate-scope-review.json`):
- **Central 63 extensions**: `C: 33`, `N: 15`, `D: 6`, `R: 8`, `P: 1` (total `63`)
- **Catalog 53 packages (`packages/*.json`)**: `C: 26` (`25` central + `sslutils`), `N: 14`, `D: 6`, `R: 6`, `P: 1` (`anon`) (total `53`; full mapping in `parity-classification-63-and-53.json`).

## Implementation Summary (4/4 Layers)
1. **Catalog (`packages/*.json` 53 files + schemas)**: Added canonical `"parity"` (`C`/`N`/`D`/`R`/`P`) to all `53/53` packages and updated `schema/package-ledger.schema.json` and `schema/extension.schema.json`.
2. **CLI (`dotnet/src/PgExtWin.Catalog/CatalogReader.cs`, `dotnet/src/PgExtWin.Cli/{CommandHelp,CliJsonContext,Program}.cs`, `dotnet/tests/PgExtWin.Contract.Tests/Program.cs`)**: Implemented `--parity C|N|D|R|P` on `list`/`search` with fail-closed validation (exit `2` on non-canonical values), JSON/text parity output, and 9 new contract tests.
3. **Website Filters (`scripts/package_ledger.py`, `scripts/build_pages.py`)**: Forwarded `"parity"` into `filters.*.json` `extensions[]` (`53/53` rows matching catalog counts).
4. **Website UI (`site/templates/home.html`, `site/i18n/ui.json`, `site/assets/site.js`)**: Added `#parity-filter` (`C`/`N`/`D`/`R`/`P`, EN/JA synced) and wired client-side filtering, reset, and `?parity=` URL state.

## Verification Results
- **Existing Validator (`python3 scripts/validate-parity-and-site-filters.py`)**:
  - Self-test: **PASS (`7/7`)**
  - Parity axis: **PASS (`4/4` resolved, `parityFindingsCount: 0`)** — Catalog `53/53` (`0` drift), CLI `--parity` `C/N/D/R/P` (`0` drift), Website `filters.*.json` `53/53` (exact count match), Website `#parity-filter` EN/JA present (`0` drift).
  - Existing filter axis: **PASS (`7/7`, `0` failed)**
  - Overall verdict: **PASS** (`inputsUnchanged: true`, `67` files audited unchanged).
- **.NET Build & Tests (`.NET SDK 11.0.100`)**:
  - `dotnet build dotnet/PgExtWin.slnx`: **PASS (`0 Warning(s), 0 Error(s)`)**
  - `dotnet test dotnet/PgExtWin.slnx --no-build`: **PASS (exit 0)**
  - `dotnet run --no-build --project dotnet/tests/PgExtWin.Contract.Tests`: **PASS (`531` local read-only contract checks; +9 new parity checks)**
  - Live CLI `--parity` smoke: `C=26`, `N=14`, `D=6`, `R=6`, `P=1`, invalid `c`/`compat` → exit `2`.
- **Catalog Schema & Site Regression Checks**:
  - `python3 scripts/validate_catalog.py`: **PASS (`53` records)**
  - `python3 -m unittest tests/test_validate_catalog.py tests/test_build_pages_cli_items.py tests/test_site_metadata.py`: **PASS (`43/43`)**
  - `node site/tests/projection-parity.mjs`: **PASS (`10/10`)**

## Governance Guardrails
- Draft PR on staging only; candidate patch against `pgextwin/catalog@69cebbe314d2f0ae44406d215c6184c30ded020b` is preserved in `catalog-parity.patch`.
- **NO** production merge, **NO** formal binding, **NO** publication, **NO** signing, **NO** `workflow_dispatch`, **NO** dot-side PR modifications.
