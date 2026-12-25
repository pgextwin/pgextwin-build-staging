# Non-Included 29-Item Page: 16-Item Shortfall Supplement & Unidentified Remainder (HOLD) v1

## Scope & Governance
- **Purpose**: Mechanically determine how much of the **16-item shortfall** (`29 - 13 = 16`) for the non-included 29-item page can be supplemented using **only existing public `pgextwin/catalog` (`69cebbe314d2f0ae44406d215c6184c30ded020b`) and `pgextwin/pgextwin-build-staging` (PR `#610`, `ff42ff7ec262302ba10b31d45927767f41328c79`) records**.
- **Strict Constraints**: Zero new external lookups, zero fabrication of missing items/dates/URLs, zero formal binding (`0/296`), zero publication, zero signing, zero merge, zero `workflow_dispatch`, zero production data mutation.
- **Governance Baseline**: Diagnosed `296/296`, Repair pending `0`, Formal binding `0/296`.
- **Verifier Script**: `scripts/resolve-not-included-16-gap.py` (Python 3 stdlib only, read-only with SHA-256 input immutability check across 68 tracked files, built-in `--self-test` **8/8 PASS**).

## Summary Counts

| Category | Count | Details / Verdict |
|---|---:|---|
| Target non-included total (`PR #610: nonIncluded29`) | **29** | Authoritative target count from staging PR `#610` |
| Already materialized in `site/data/not-included.json` | **13** | `cli-unsupported`: 8, `official-not-adopted-self-built`: 5 |
| **Shortfall to resolve (`不足16件`)** | **16** | `29 - 13 = 16` |
| **Fully supplementable (`not-planned`)** | **6** | EN+JA reason, valid `YYYY-MM-DD` `lastReviewed`, valid `https://` official URL all present in `identities/*.json` |
| **Data-complete / scope-HOLD (`candidate`)** | **4** | EN+JA rationale (`candidateRationale`), valid `YYYY-MM-DD` `lastReviewed`, valid `https://` release URL all present; **HOLD** on whether `status="candidate"` belongs in the 29-item excluded page |
| Incomplete public candidates | **0** | No public `research-only` identity outside `not-included.json` lacked required fields |
| **Unidentified remainder (`未特定残・HOLD`)** | **6** (or **10** if 4 `candidate` excluded) | Absent from public catalog/staging; private master is `sourcePrivateAudienceOnly: true` (`sourceRowsPublicExportFalse: 79`) |
| Excluded CLI-supported external packages (not counted in 16) | **4** | `pg_jis`, `pg_show_plans` (`direct-get.json`), `pgbouncer`, `psqlodbc` (`standalone-get.json`) — CLI-supported, not excluded |
| Unmaterialized staging hint (within 6 HOLD slots) | **1** | `pg_stat_kcache` (`kcacheNotCentral: true` in PR `#610`, no public `identities/pg_stat_kcache.json` / reason / date / URL; not fabricated) |

## 1. Fully Supplementable Candidates (`not-planned`: 6/16)

All 6 items have explicit `notPlannedReason` (EN), `notPlannedReasonJa` (JA), `reasonCode: "existing-windows-distribution"`, valid `lastReviewed`, and verified `https://` official URLs in `identities/*.json`:

| ID | Source File | `lastReviewed` | Official URL (`windowsBinarySources[0].url`) |
|---|---|---|---|
| `oracle_fdw` | `identities/oracle_fdw.json` | `2026-10-08` | `https://github.com/laurenz/oracle_fdw/releases/tag/ORACLE_FDW_2_9_0` |
| `pg_crash` | `identities/pg_crash.json` | `2026-12-17` | `https://repository.cybertec.at/windows/public/` |
| `pg_sphere` | `identities/pg_sphere.json` | `2026-12-13` | `https://postgis.net/documentation/getting_started/install_windows/released_versions/` |
| `pg_trickle` | `identities/pg_trickle.json` | `2026-12-25` | `https://github.com/trickle-labs/pg-trickle/releases/tag/v0.110.0` |
| `pgrouting` | `identities/pgrouting.json` | `2026-11-13` | `https://postgis.net/documentation/getting_started/install_windows/released_versions/` |
| `postgis` | `identities/postgis.json` | `2026-12-17` | `https://postgis.net/documentation/getting_started/install_windows/released_versions/` |

Full EN/JA reason texts are recorded verbatim in `supplement-candidates.json`.

## 2. Data-Complete but Scope-HOLD Candidates (`candidate`: 4/16)

All 4 items have bilingual EN/JA `candidateRationale`, valid `lastReviewed` (`2026-12-18`), and verified `https://` upstream release URLs (`evidenceUrls[0]`), but carry `research.status == "candidate"` and `windowsBinarySources: []`:

| ID | Source File | `lastReviewed` | Official Release URL (`evidenceUrls[0]`) | HOLD Code |
|---|---|---|---|---|
| `hll` | `identities/hll.json` | `2026-12-18` | `https://github.com/citusdata/postgresql-hll/releases/tag/v2.21` | `CANDIDATE_INCLUSION_SCOPE_HOLD` |
| `ip4r` | `identities/ip4r.json` | `2026-12-18` | `https://github.com/RhodiumToad/ip4r/releases/tag/2.4.3` | `CANDIDATE_INCLUSION_SCOPE_HOLD` |
| `pg_uuidv7` | `identities/pg_uuidv7.json` | `2026-12-18` | `https://github.com/fboulnois/pg_uuidv7/releases/tag/v1.8.0` | `CANDIDATE_INCLUSION_SCOPE_HOLD` |
| `semver` | `identities/semver.json` | `2026-12-18` | `https://github.com/theory/pg-semver/releases/tag/v0.43.0` | `CANDIDATE_INCLUSION_SCOPE_HOLD` |

## 3. Unidentified Remainder (`未特定残・HOLD`: 6 slots, or 10 if `candidate` excluded)

- **`UNIDENTIFIED_REMAINDER_HOLD` (6 slots)**: Public `pgextwin/catalog` and public `pgextwin/pgextwin-build-staging` do not expose the identities, reasons, last-verified dates, or official URLs of the remaining 6 items. PR `#610` explicitly notes that the authoritative master (`sha256: bbcb6e440e43065e4c4d81cbfbd2cec1bc077e659dada369162c3a76d4f465c8`) is private-only (`sourcePrivateAudienceOnly: true`, `sourceRowsPublicExportFalse: 79`, `noPrivateContentExported: true`).
- **`STAGING_HINT_UNMATERIALIZED_IN_PUBLIC_CATALOG` (`pg_stat_kcache`)**: PR `#610` records `kcacheNotCentral: true`, but `identities/pg_stat_kcache.json` does not exist in public `pgextwin/catalog`, and no bilingual reason, `lastReviewed`, or official URL is present in public records. Recorded as a hint within the 6 HOLD slots without fabrication.

## Files Included
- `scripts/resolve-not-included-16-gap.py` — Read-only resolver & self-test script
- `docs/not-included-16-gap-supplement-v1/README.md` — This report
- `docs/not-included-16-gap-supplement-v1/summary.json` — Machine-readable summary & HOLDs
- `docs/not-included-16-gap-supplement-v1/supplement-candidates.json` — 6 fully supplementable + 4 scope-HOLD candidates + 4 excluded CLI-supported external packages
- `docs/not-included-16-gap-supplement-v1/unidentified-remainder-hold.json` — 6 unidentified remainder HOLD slots + `pg_stat_kcache` unmaterialized hint
- `docs/not-included-16-gap-supplement-v1/self-test.json` — Built-in synthetic self-test evidence (`8/8` PASS)
