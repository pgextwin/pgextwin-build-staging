# Clean Apply Prep Batch 12 (Final, 66/68 → 68/68): Documentation Hub (EN/JA)

This final pack completes clean-repository apply preparation for all **68/68** required public documents (`theme_index` 34, `docs-hub` EN/JA 2 documents), sourced from Pre-Apply Readiness Batch 12 (`#1395`, HEAD `3ae2451128ad770f72b90ff2b28e90897d6137b7`) and original draft `#1374`:

1. **Documentation Hub (EN)** (`site/en/docs/index.md`)
2. **Documentation Hub (JA)** (`site/ja/docs/index.md`)

Both documents target `pgextwin/catalog-clean-candidate`. Clean-apply readiness reaches **68/68** (`remaining_prep_docs: 0`; actual clean-repo applied count remains **0/68** until Phase B placeholder resolution).

## Pack Contents (6 New Files)

- `README.md` — Overview and offline test command.
- `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Target clean-repo path mapping, undetermined placeholders, fact-verification table, duplicate absorption map, EN↔JA cross-link matrix, and full Batch 01–12 (68/68) rollup.
- `clean-apply-prep-batch12-manifest.json` — Machine-readable apply index and placeholder inventory (`null` for all undetermined values).
- `files/catalog-clean-candidate/site/en/docs/index.md`
- `files/catalog-clean-candidate/site/ja/docs/index.md`
- `test_clean_docs_apply_prep_batch12.py` — Offline `unittest` verification suite (7 tests).

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch12-docs-hub-v1/test_clean_docs_apply_prep_batch12.py -v
```

## Guardrails

- Staging draft PR only; new files only; zero edits to existing files; no new free-theme drafting.
- Undetermined placeholders (`{{SITE_BASE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{REVIEW_DATE}}`) are preserved as `null` / undetermined without fabrication.
- No direct push to clean repos, formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission.
