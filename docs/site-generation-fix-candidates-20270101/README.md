# Site Generation Fix Candidates (2027-01-01)

- **Status**: Staging draft candidate only (not applied to `pgextwin/catalog`, not merged, not published)
- **Target Repository & Base Commit**: `pgextwin/catalog` @ `ea8a8715b4ecfb2584d6df335e077994287a4fce`
- **Target File**: `tools/site/build_site.py` (`+31 / -11`; regenerates `site/assets/filter.js`, `site/{en,ja}/index.html`, `site/{en,ja}/cli.html`; `build_site.py --check` `PASS` across all 55 files)

## Addressed Issues

### 1. `catalog_pg_specific_install_examples` (P1)
- **Root cause**:
  - `pkg_block()` picked `pg = majors[-1]` (PG19) but selected `route = max(p["routes"], key=lambda r: len(r["pgMajors"] or []))`. For single-major-per-route extensions (`pg_hint_plan`, `pgaudit`), `max()` tied at length 1 and returned the first (PG15) route (`1.5.4` / `1.7.2`) instead of the PG19 route (`1.9.0` / `19.0`).
  - Online standard `pgextwin install` examples in `pkg_block()` (78 per language), `index.html` Quickstart (1 per language, total 79), and `cli.html` Quickstart (2 per language) still included `--proof-dir`.
- **Fix in `build_site.py.patch`**:
  - Select the route matching `origin` and the chosen `pg` (ordered by `priority`), deriving `version` and `packagingRevision` from that matching route.
  - Omit `--proof-dir` from the online standard `pgextwin install` examples in `pkg_block()`, `index.html`, and `cli.html`.

### 2. `cli_external_category_selection` (P2)
- **Root cause**:
  - Cards were tagged only with a single package-level `data-origin` (`central` if any route is central), so hybrid package `pg_show_plans` (external `cybertec` PG15–18 prio 10 + central `pgextwin-build` PG15–19 prio 20) was excluded whenever the user filtered by `origin=external`.
- **Fix in `build_site.py.patch`**:
  - Pass `providers` to `pkg_block()` and emit slot-level filter attributes `data-origins`, `data-pg-central`, and `data-pg-external` alongside existing `data-origin` and `data-pg`.
  - Update `filter.js` to match `pkg-origin` against `data-origins` and `pkg-pg` against `data-pg-central` (when `central` is selected), `data-pg-external` (when `external` is selected), or `data-pg` (when all origins are selected).

## Mechanical Reconciliation Summary (`mechanical-reconciliation.json`)

| Check | Before (EN / JA) | After (EN / JA) | Result |
|---|---:|---:|---|
| `index.html` install examples count | 79 / 79 | 79 / 79 | PASS |
| `index.html` PG vs `(version, revision)` mismatches | 2 / 2 (`pg_hint_plan` 1.5.4, `pgaudit` 1.7.2) | 0 / 0 (`pg_hint_plan` 1.9.0, `pgaudit` 19.0) | PASS |
| `index.html` `--proof-dir` in online standard examples | 79 / 79 | 0 / 0 | PASS |
| `cli.html` `--proof-dir` in online standard examples | 2 / 2 | 0 / 0 | PASS |
| External filter counts (PG15 / PG16 / PG17 / PG18 / PG19) | `4 / 4 / 4 / 5 / 2` | `5 / 5 / 5 / 6 / 2` (`pg_show_plans` PG15–18 included, PG19 excluded) | PASS |
| Central filter counts (PG15 / PG16 / PG17 / PG18 / PG19) | `69 / 71 / 71 / 77 / 59` | `69 / 71 / 71 / 77 / 59` (unchanged) | PASS |
| `build_site.py --check` | `PASS (55 files)` | `PASS (55 files)` | PASS |
