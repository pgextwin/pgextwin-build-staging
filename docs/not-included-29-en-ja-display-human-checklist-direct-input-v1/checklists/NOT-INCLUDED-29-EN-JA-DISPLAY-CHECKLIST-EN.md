# Non-Included 29 Items — Human-Executable EN/JA Display Verification Checklist (EN)

- **Verification timestamp (UTC)**: `{{DISPLAY_VERIFY_EXECUTED_AT_UTC}}`
- **Cutover release date**: `{{CUTOVER_RELEASE_DATE}}`
- **Post-patch commit SHA**: `{{POST_PATCH_CANDIDATE_COMMIT_SHA}}`
- **Operator sign-off**: `{{PUBLIC_VERIFY_OPERATOR_SIGN_OFF}}`
- **Public target URLs (null until Phase B cutover)**:
  - EN site: `{{PUBLIC_EN_NON_INCLUDED_URL}}`
  - JA site: `{{PUBLIC_JA_NON_INCLUDED_URL}}`
  - EN README: `{{PUBLIC_CATALOG_README_EN_URL}}`
  - JA README: `{{PUBLIC_CATALOG_README_JA_URL}}`
- **Authoritative refs**: `#1500` (`4d6a25a1`), `#1433` (`9e062c8a`), `#1468` (`dc965eb2`), `#1474` (`1b2edbb5`)

---

### - [ ] `NI-1`: Total Count & 0-Duplicate / 0-Missing Reconciliation (8 Existing + 21 New = 29)
- **Target**: All 4 rendered surfaces (`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`) plus read-only `site/data/not-included.json`.
- **Procedure**: Count every bullet under `## Non-included` / `## 非収録` on all 4 surfaces and reconcile the parenthesized `(id)` list against the 29 canonical IDs below.
- **Expected Result**: Exact `29` items per surface (`8` existing + `21` newly reflected), `0` duplicate IDs, and `0` missing IDs.
- **Evidence to Record**: Surface count output (`29/29` × 4 surfaces) and `verify_not_included_21_catalog_patch.py --phase postapply` PASS log.
- **Handling on Mismatch**: Halt public launch announcement; re-check `#1500` patch application and revert via `git apply -R` if corrupted.

### - [ ] `NI-2`: Existing 8 Items Preserved Intact (EN/JA)
- **Target**: Canonical existing 8 IDs on all 4 surfaces:
  - `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `pgagent`, `edb_language_pack`, `asp_bluefin`, `postgresql_minor_updates`, `edb_commercial_tools`
- **Procedure**: Confirm all 8 existing items remain rendered in both EN and JA with unaltered public-safe descriptions and official HTTPS links.
- **Expected Result**: `8/8` existing items present on EN and JA surfaces with zero regression or broken HTML entities.
- **Evidence to Record**: Verified 8/8 ID checklist and EN/JA visual check.
- **Handling on Mismatch**: Stop cutover progression and restore baseline from `#1500` preimage before re-applying.

### - [ ] `NI-3`: Newly Reflected 21 Items & `lastReviewedOn` Parity (EN/JA)
- **Target**: Canonical 21 IDs reflected by `#1500` across all 4 surfaces (84 item-surface slots):
  - `semver`, `pg_uuidv7`, `hll`, `pg_jsonschema`, `periods`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `sslutils`, `file_textarray_fdw`, `pldotnet`, `timescaledb_toolkit`, `plpgsql_sec`, `pg_statsinfo`, `documentdb`, `citus`, `pg_similarity`, `pg_mooncake`, `pgsodium`, `vectors`, `pg_net`
- **Procedure**: Verify every one of the 21 items displays `displayName`, `(id)`, public-safe `reason`, `lastReviewedOn` (EN: `(Last checked: YYYY-MM-DD)` / JA: `（最終確認日: YYYY-MM-DD）`), and `officialUrl` (`https://`) identically in date and URL across EN and JA.
- **Expected Result**: `21/21` items present on all 4 surfaces (`84/84` slots) with matching `lastReviewedOn` and `officialUrl` between EN and JA.
- **Evidence to Record**: Postapply verification output (`84/84` slots PASS) and EN/JA spot screenshots.
- **Handling on Mismatch**: Do not publish; fix `#1500` patch discrepancy and re-run `postapply` verification.

### - [ ] `NI-4`: Separation of Official-Watch 5 & Exclusion of `pg_stat_kcache`
- **Target**: `## Non-included` / `## 非収録` section vs `## Official builds under observation` / `## 公式配布物の確認対象` section.
- **Procedure**: Confirm the 5 official-watch IDs (`timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`) appear ONLY in the official-watch section (never inside the 29 non-included items), and confirm `pg_stat_kcache` appears `0` times anywhere.
- **Expected Result**: `0` official-watch-5 leaks into the 29 non-included items; `0` occurrences of `pg_stat_kcache`.
- **Evidence to Record**: Section-scoped grep/verifier output confirming `0` leaks.
- **Handling on Mismatch**: Block release immediately and remove any misclassified entry.

### - [ ] `NI-5`: Public-Safe Fields Only & Zero Forbidden Leakage
- **Target**: Rendered text on `{{PUBLIC_EN_NON_INCLUDED_URL}}`, `{{PUBLIC_JA_NON_INCLUDED_URL}}`, `{{PUBLIC_CATALOG_README_EN_URL}}`, and `{{PUBLIC_CATALOG_README_JA_URL}}`.
- **Procedure**: Scan all 4 surfaces for unresolved `{{...}}` tokens, `mailto:` / personal emails, private master notes, or legacy `-dev` / `-staging` / `-clean-candidate` links.
- **Expected Result**: `0` unresolved tokens, `0` `mailto:` links, and `0` private/internal notes exposed.
- **Evidence to Record**: Automated scan exit code `0` and `0`-match summary.
- **Handling on Mismatch**: Abort launch progression immediately and scrub leaked content.

### - [ ] `NI-6`: Unauthenticated Browser Rendering & Language Switch Check
- **Target**: Logged-out EN/JA site pages and repository READMEs.
- **Procedure**: Open all 4 URLs in a logged-out incognito browser, verify UTF-8 Japanese rendering, clickable HTTPS links, and EN/JA cross-navigation (confirming `noindex` is preserved on private preview and removed only on formal Phase B public cutover).
- **Expected Result**: Clean HTTP 200 rendering in EN and JA with zero garbled characters or broken links.
- **Evidence to Record**: Logged-out HTTP 200 log and EN/JA screenshots with UTC timestamp.
- **Handling on Mismatch**: Hold announcements/SEO and resolve Pages/Markdown rendering issue before re-checking.
