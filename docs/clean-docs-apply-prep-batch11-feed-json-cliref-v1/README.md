# Clean Apply Prep Batch 11 (60/68 → 66/68): Reference Catalog & Signed Feed / API JSON Automation / CLI 1.0 Full Reference (EN/JA)

This pack prepares the clean-repository apply-ready files for **Batch 11** (`theme_index` 31–33, EN/JA 6 documents) of the 68 required public documents, sourced from Pre-Apply Readiness Batch 11 (`#1393`, HEAD `54ba3f662e9b3315effb72cc207d1a89207ef967`) and Apply-Manifest v11 (`#1395`):

1. **Reference: Catalog & Signed Feed** (`site/en/docs/reference-catalog-feed.md`, `site/ja/docs/reference-catalog-feed.md`)
2. **API Reference: JSON Output & Automation** (`site/en/docs/api-json-automation.md`, `site/ja/docs/api-json-automation.md`)
3. **CLI 1.0 Full Reference** (`site/en/docs/cli-reference.md`, `site/ja/docs/cli-reference.md`)

All 6 documents target `pgextwin/catalog-clean-candidate`. Clean-apply readiness advances from **60/68 → 66/68** (actual clean-repo applied count remains **0/68** until Phase B placeholder resolution; only `theme_index` 34 `docs-hub` EN/JA 2 documents remain for Batch 12).

## Pack Contents (10 New Files)

- `README.md` — Overview and offline test command.
- `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Target clean-repo path mapping, undetermined placeholders, fact-verification table, duplicate absorption map, and EN↔JA cross-link matrix.
- `clean-apply-prep-batch11-manifest.json` — Machine-readable apply index and placeholder inventory (`null` for all undetermined values).
- `files/catalog-clean-candidate/site/en/docs/reference-catalog-feed.md`
- `files/catalog-clean-candidate/site/ja/docs/reference-catalog-feed.md`
- `files/catalog-clean-candidate/site/en/docs/api-json-automation.md`
- `files/catalog-clean-candidate/site/ja/docs/api-json-automation.md`
- `files/catalog-clean-candidate/site/en/docs/cli-reference.md`
- `files/catalog-clean-candidate/site/ja/docs/cli-reference.md`
- `test_clean_docs_apply_prep_batch11.py` — Offline `unittest` verification suite (7 tests).

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch11-feed-json-cliref-v1/test_clean_docs_apply_prep_batch11.py -v
```

## Guardrails

- Staging draft PR only; new files only; zero edits to existing files; no new free-theme drafting.
- Undetermined placeholders (`{{SITE_BASE_URL}}`, `{{CLI_RELEASE_VERSION}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{EXIT_CODE_SPEC_URL}}`) are preserved as `null` / undetermined without fabrication.
- No direct push to clean repos, formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission.
