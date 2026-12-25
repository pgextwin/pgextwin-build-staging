# Non-Included 29-Item Page Data Consistency Validator (`not-included-29-validator-v1`)

Offline read-only static validator and execution evidence checking **reasons (`理由`)**, **last-verified dates (`最終確認日`)**, **official links (`公式リンク`)**, and **29-item coverage parity** for pgextwin's non-included / research-only catalog data.

## Governance & Scope Guardrails
- **Mode**: Offline static validator + execution evidence preservation (draft PR only).
- **Governance baseline**: Diagnosed `296/296` slots, repair pending `0`, formal binding `0/296`.
- **No prohibited actions**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, and no production data mutation (`inputsUnchanged: true`, `68` input files audited unchanged).

## Audited Source Snapshot
- **Repository**: `pgextwin/catalog` (`69cebbe314d2f0ae44406d215c6184c30ded020b`)
- **Primary files**: `site/data/not-included.json`, `site/data/landscape-decisions.json`, `identities/*.json` (64 files), `README.md`, `README_ja.md`

## Self-Test Result (`--self-test`)
- **Result**: **PASS (6/6 cases)** — recorded in `self-test.json`.
- Verified detection of: clean 29-item pass, shortfall below 29 (`HOLD`), missing `lastVerified` date, invalid/non-HTTPS `officialUrl`, missing `reason.ja`, and reason text drift vs `landscape-decisions.json`.

## Measured Execution Results
- **Validator Execution Status**: `PASS_VALIDATOR_EXECUTED_FINDINGS_RECORDED`
- **Data Readiness Verdict**: **`HOLD`**

| Metric | Count | Detail |
| --- | ---: | --- |
| Expected target items | 29 | Requested non-included 29-item page target |
| Observed in `site/data/not-included.json` | 13 | `cli-unsupported` (8) + `official-not-adopted-self-built` (5); **shortfall 16** |
| Observed union (`not-included.json` ∪ `research-only identities`) | 23 | Adds 10 extra `research-only` identities (`pgroonga` overlaps); **shortfall 6** (`HOLD`) |
| Observed items passed all checks | 6 | `oracle_fdw`, `pg_crash`, `pg_sphere`, `pg_trickle`, `pgrouting`, `postgis` |
| Observed items with issues | 17 | 13 `not-included.json` items + 4 `research-only:candidate` items |
| Total findings recorded | 37 | Across `targetCount` (1), `lastVerifiedDate` (20), `reason` (16), `officialLink` (0) |

### Findings Breakdown by Code
| Code | Count | Affected Items |
| --- | ---: | --- |
| `NOT_INCLUDED_DATE_MISSING` | 13 | All 13 items in `site/data/not-included.json` lack a direct `lastVerified`/`lastReviewed` field |
| `NO_VERIFIED_DATE_ANYWHERE` | 7 | `pg_lockout`, `pg_prohibit_commands`, `pgagent`, `edb_language_pack`, `asp_bluefin`, `postgresql_minor_updates`, `edb_commercial_tools` (no date in `identities/` either) |
| `REASON_JA_DRIFT_VS_LANDSCAPE_DECISIONS` | 8 | All 8 `cli-unsupported` items differ in `reason.ja` vs `site/data/landscape-decisions.json` |
| `REASON_EN_DRIFT_VS_LANDSCAPE_DECISIONS` | 4 | `pgagent`, `edb_language_pack`, `postgresql_minor_updates`, `edb_commercial_tools` differ in `reason.en` |
| `CANDIDATE_REASON_JA_MISSING` | 4 | `hll`, `ip4r`, `pg_uuidv7`, `semver` (English `candidateRationale` only; no JA page reason) |
| `TARGET_29_SHORTFALL` | 1 | Public catalog union has 23/29 items (shortfall 6; `not-included.json` alone has 13/29, shortfall 16) |
| `officialLink` issues | 0 | All 23 observed items have valid `https://` official URLs and 13/13 `not-included.json` URLs match `README.md` / `README_ja.md` |

## Unobserved / Missing Inputs (Explicitly Recorded)
1. **`TARGET_29_REMAINING_ITEMS_UNMATERIALIZED_IN_PUBLIC_CATALOG`**: 6 items vs. union (or 16 items vs. `site/data/not-included.json`) are not present in public `pgextwin/catalog` and were not fabricated.
2. **`LAST_VERIFIED_DATE_SCHEMA_FIELD_MISSING_IN_NOT_INCLUDED_JSON`**: `site/data/not-included.json` does not yet define `lastVerified`/`lastReviewed`.
3. **`LIVE_OFFICIAL_URL_HTTP_CHECK_NOT_EXECUTED`**: Offline static check verified HTTPS URL syntax and README parity only; live HTTP 200 reachability was not fetched.
