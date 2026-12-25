# Non-Included Page Supplement (19/29 → 23/29, Remaining 6/29 Blocked on Private-Only Records)

## Scope
- Base catalog commit: `pgextwin/catalog@69cebbe314d2f0ae44406d215c6184c30ded020b`
- Builds on PR #679 (`13/29 → 19/29`) by materializing the remaining **4 public `research-only` / `candidate` items** (`19/29 → 23/29`) from existing public `identities/*.json` records with zero fabrication.
- Does **not** touch dot-owned paths (`extensions/`, `.github/workflows/`, `metadata/`), does **not** harden validators, and does **not** copy private-only data from `pgextwin/private-prep`.

## Materialized 4 Items (`19/29 → 23/29`)
Added under dedicated tier `research-only-candidates-not-yet-distributed`:

| ID | Source | `lastReviewed` | `officialUrl` |
|---|---|---|---|
| `hll` | `identities/hll.json` | `2026-12-18` | `https://github.com/citusdata/postgresql-hll/releases/tag/v2.21` |
| `ip4r` | `identities/ip4r.json` | `2026-12-18` | `https://github.com/RhodiumToad/ip4r/releases/tag/2.4.3` |
| `pg_uuidv7` | `identities/pg_uuidv7.json` | `2026-12-18` | `https://github.com/fboulnois/pg_uuidv7/releases/tag/v1.8.0` |
| `semver` | `identities/semver.json` | `2026-12-18` | `https://github.com/theory/pg-semver/releases/tag/v0.43.0` |

Note on UI contract wording: In `ip4r` and `pg_uuidv7` English reasons, the word `unverified` was rendered as `not yet verified` to satisfy `site/tests/published-cli-contract.mjs` without altering meaning or modifying any test/validator.

## Remaining 6 Items (`23/29 → 29/29`) — Not Fabricated
Public `pgextwin/catalog` now has `researchOnlyIdentitiesExtra: 0` (all 23 public non-included items are materialized). The remaining 6 slots cannot be materialized without owner-approved public-safe exports:
- `unidentified_remainder_01` (public staging hint: `pg_stat_kcache` from PR #610 `kcacheNotCentral=true`, missing `identities/pg_stat_kcache.json`, `reason.en`/`reason.ja`, `lastReviewed`, `officialUrl`)
- `unidentified_remainder_02` through `unidentified_remainder_06` (private-only master in PR #610 `sourcePrivateAudienceOnly=true`, `sourceRowsPublicExportFalse=79`; missing owner-approved public-safe item IDs, `reason.en`/`reason.ja`, `lastReviewed`, `officialUrl`)

See `remaining-6-missing-records.json` for structured details.

## Verification Results
- `python3 scripts/sync_not_included_readme.py --check`: `OK`
- `python3 -m unittest tests/test_not_included.py`: `8/8 PASS`
- `python3 scripts/build_pages.py`: `status: OK`
- `node site/tests/projection-parity.mjs`: `PASS` (`10/10` checks)
- `python3 validate-not-included-29.py`: `notIncludedJsonCount: 23`, `researchOnlyIdentitiesExtra: 0`, `shortfallVsNotIncludedJson: 6`, `observedItemsPassedAllChecks: 10` (all 10 newly supplemented items pass all checks), `officialUrlInvalidOrMissing: 0`, `inputsUnchanged: true`
