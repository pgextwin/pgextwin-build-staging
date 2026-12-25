# Non-Included Page Data Supplement (`13/29` → `19/29`) — Candidate Staging Draft

Directly materializes the **6** existing-record-supplementable `not-planned` items (identified in PR `#627`) into `site/data/not-included.json` against `pgextwin/catalog@69cebbe314d2f0ae44406d215c6184c30ded020b`, raising non-included page coverage from **13/29** to **19/29** without fabrication or new external lookups.

## 6 Supplemented Items (`tier: not-planned-existing-windows-distribution`)
All 6 items use verbatim EN/JA reasons (`notPlannedReason` / `notPlannedReasonJa`), `lastReviewed` ISO dates, and `https://` official URLs from `pgextwin/catalog` `identities/*.json`:

| # | ID | Display Name | `lastReviewed` | Official URL | Source |
|---:|---|---|---|---|---|
| 1 | `oracle_fdw` | `oracle_fdw` | `2026-10-08` | `https://github.com/laurenz/oracle_fdw/releases/tag/ORACLE_FDW_2_9_0` | `identities/oracle_fdw.json` |
| 2 | `pg_crash` | `pg_crash` | `2026-12-17` | `https://repository.cybertec.at/windows/public/` | `identities/pg_crash.json` |
| 3 | `pg_sphere` | `pgSphere` | `2026-12-13` | `https://postgis.net/documentation/getting_started/install_windows/released_versions/` | `identities/pg_sphere.json` |
| 4 | `pg_trickle` | `pg_trickle` | `2026-12-25` | `https://github.com/trickle-labs/pg-trickle/releases/tag/v0.110.0` | `identities/pg_trickle.json` |
| 5 | `pgrouting` | `pgRouting` | `2026-11-13` | `https://postgis.net/documentation/getting_started/install_windows/released_versions/` | `identities/pgrouting.json` |
| 6 | `postgis` | `PostGIS` | `2026-12-17` | `https://postgis.net/documentation/getting_started/install_windows/released_versions/` | `identities/postgis.json` |

## Tier Breakdown (`19/29`) & Remaining 10 Items
- `cli-unsupported`: **8** (unchanged)
- `official-not-adopted-self-built`: **5** (unchanged)
- `not-planned-existing-windows-distribution`: **6** (newly supplemented)
- **Remaining 10/29 (not fabricated)**: 4 `candidate` items (`hll`, `ip4r`, `pg_uuidv7`, `semver` — scope HOLD on whether `status="candidate"` belongs on the excluded page) + 6 private-only unidentified items.

## Verification Results
- `python3 scripts/sync_not_included_readme.py --check`: **OK** (`README.md` & `README_ja.md` synced cleanly; patch preserved in `catalog-not-included-19.patch`)
- `python3 -m unittest tests/test_not_included.py`: **PASS (`8/8`)**
- `python3 scripts/build_pages.py --inputs site/inputs.json`: **OK**
- `node site/tests/projection-parity.mjs`: **PASS (`10/10` checks)** — all 19 items rendered in both `en/index.html` and `ja/index.html`
- Existing unmodified `validate-not-included-29.py` (PR `#623`): `notIncludedJsonCount: 19` (`shortfallVsNotIncludedJson: 16 -> 10`), `observedItemsPassedAllChecks: 6` (all 6 newly added items passed 100% of checks with `0` findings), `officialUrlInvalidOrMissing: 0`, `inputsUnchanged: true` (`68` files).

## Guardrails
- Draft PR on staging only. No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no validator hardening/cross-review, no dot-side PR modifications.
