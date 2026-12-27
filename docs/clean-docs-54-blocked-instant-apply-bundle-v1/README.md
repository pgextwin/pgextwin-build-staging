# Clean-Apply Instant Bundle: 54 Remaining Blocked Public Documents (68 Write-Slots; Ready Stays `14/68`)
# 公開ドキュメント clean 本適用 即時適用バンドル：残54文書（68配置先・ready `14/68` 維持）

## Re-Audit Verdict (EN) / 再監査結果 (JA)
- **Ready-to-apply numerator / 適用可能入力**: Stays honestly at **`14/68` (`+0` newly ready)** — re-auditing all 24 undetermined tokens confirmed 0 additional whole documents can be finalized from public/canonical facts without fabrication or weakening meaning. (`feature_request_{en,ja}.md` in `issue-templates` have 0 file-level tokens after `#1414`, but their sibling `bug_report_{en,ja}.md` still require `{{CLI_RELEASE_VERSION}}`, so the whole logical documents stay in blocked `54/68`.)
- **Combined instant-apply coverage / `#1415` との合算網羅率**: Extends `#1415` (`14/68` docs, `16` write-slots) with all **54 remaining blocked documents** (`56` pre-resolved templates, **68 unique repo write-slots**) → **68/68 documents / 84/84 unique write-slots** with 0 path collisions.
- **Live status / 実適用状態**: Actual clean-repo application and live public pages remain **`0/68`** unchanged.

## Destination Breakdown (68 Write-Slots) / 適用先別内訳（68配置先）
| Destination / 適用先 | Target Repository (Checked Live HEAD) | Write-Slots | `overwrite` | `create` |
|---|---|---:|---:|---:|
| **build** | `pgextwin/build-clean-candidate` (`7c0402135dfc`) | 18 | 0 | 18 |
| **catalog (repo)** | `pgextwin/catalog-clean-candidate` (`0d3ccb8b4a25`) | 14 | 0 | 14 |
| **catalog (Website)** | `pgextwin/catalog-clean-candidate` (`0d3ccb8b4a25`) | 36 | 0 | 36 |
| **Total (this PR)** | 2 repositories | **68** | **0** | **68** |

## Blocked 54/68 Breakdown by Resolution Condition (6 Groups / 24 Tokens)
| Condition Group | Tokens | Docs Blocked | Docs Solely Blocked (Unlock Immediately on Group Resolution) |
|---|---:|---:|---:|
| `phase_b_endpoints` | 3 (`{{SIGNED_FEED_ENDPOINT_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{EXIT_CODE_SPEC_URL}}`) | 4 | 0 |
| `cli_1_0_release` | 7 (`{{CLI_RELEASE_VERSION}}`, `{{CLI_VERSION}}`, `{{CLI_RELEASE_TAG}}`, `{{RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_SHA256}}`) | 40 | 28 |
| `signed_feed_v1` | 2 (`{{SIGNED_CATALOG_SHA256}}`, `{{PUBLISHED_COMBINATION_COUNT}}`) | 2 | 0 |
| `dates_and_policy` | 5 (`{{RELEASE_DATE}}`, `{{EFFECTIVE_DATE}}`, `{{REVIEW_DATE}}`, `{{DEPRECATION_NOTICE_WINDOW}}`, `{{SECURITY_RESPONSE_SLA}}`) | 14 | 4 |
| `contact_emails_and_ga` | 5 (`{{SECURITY_CONTACT_EMAIL}}`, `{{CONDUCT_CONTACT_EMAIL}}`, `{{PRIVACY_CONTACT_EMAIL}}`, `{{ACCESSIBILITY_CONTACT_EMAIL}}`, `{{GA_ID}}`) | 8 | 4 |
| `github_features` | 2 (`{{DISCUSSIONS_URL}}`, `{{SECURITY_ADVISORY_URL}}`) | 6 | 2 |

## Parameterized Resolver & Verification / 解決ツール・検証コマンド
1. **Dry-run template & manifest integrity check (no writes)**:
   ```bash
   python3 docs/clean-docs-54-blocked-instant-apply-bundle-v1/resolve_and_apply_54_blocked_docs.py --check-templates
   ```
2. **Parameterized dry-run or apply once condition group values are provided**:
   ```bash
   python3 docs/clean-docs-54-blocked-instant-apply-bundle-v1/resolve_and_apply_54_blocked_docs.py \
     --values /path/to/resolved-24.json --dry-run
   ```
3. **Run offline verification tests (including simulated resolution of all 6 condition groups)**:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-54-blocked-instant-apply-bundle-v1/test_clean_docs_54_instant_apply_bundle.py
   ```
