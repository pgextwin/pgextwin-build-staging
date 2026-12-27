# SEO External-Measures Execution Direct-Input Pack (6 Measures)

**DRAFT PR ONLY — READ-ONLY RESEARCH ONLY — ACTUAL EXTERNAL EXECUTION `0/6` (NO REGISTRATION, SUBMISSION, PR, OR TAG INSTALLATION PERFORMED).**

## Numerator Impact
- **SEO external-measures execution direct input**: **`0/6 -> 6/6`** (`+6` measures).
- **Actual external SEO measures executed**: **`0/6`** (strictly gated until after formal publication).
- **Official procedure access date**: `2026-12-27`.

## Covered 6 Measures (Strict Execution Order)
1. **Google Search Console** (`google-search-console`)
2. **Bing Webmaster Tools** (`bing-webmaster-tools` — imports verified property/sitemap from #1)
3. **Analytics** (`analytics` — GA4 property, web data stream, `{{GA_ID}}` gtag.js)
4. **winget** (`winget` — `microsoft/winget-pkgs` CLI 1.0 submission)
5. **Scoop** (`scoop` — `ScoopInstaller/Main` popularity-gated or `BucketTemplate` self-hosted bucket)
6. **awesome-postgres** (`awesome-postgres` — `dhamaniasad/awesome-postgres` 1-PR-per-change entry)

## Deduplication Against Existing Staging PRs
- Explicitly reuses (without duplicating files from): `#610`, `#621`, `#830`, `#1093`, `#1103`, `#1292`, `#1307`, and aligns placeholders with `#1414`–`#1417`.
- Does **not** duplicate `#1418`–`#1412`, public-docs preparation, safety packs, NOTICE-bound ready work, or legacy asset rework.

## Files
- `README.md` — Pack overview, numerator impact, and verification command.
- `SEO-6-EXTERNAL-EXECUTION-RUNBOOK.md` — Unified 6-measure execution, verification, and rollback runbook with `2026-12-27` official citations.
- `seo-6-execution-direct-input-manifest.json` — Machine-readable 6-measure direct-input manifest and reuse matrix.
- `test_seo_6_execution_direct_input_pack.py` — Offline `unittest` verification suite.

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/seo-external-6-official-execution-direct-input-pack-v1/test_seo_6_execution_direct_input_pack.py
```
