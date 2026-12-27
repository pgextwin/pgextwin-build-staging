# Clean Apply Prep Batch 10 (54/68 → 60/68): Use Cases / CLI Examples / Operational Recipes (EN/JA)

This pack prepares the clean-repository apply-ready files for **Batch 10** (`theme_index` 28–30, EN/JA 6 documents) of the 68 required public documents, sourced from Pre-Apply Readiness Batch 10 (`#1392`, HEAD `6b05a8464a199f4222d28c19fe5dcaa78b079ce8`) and Apply-Manifest v11 (`#1395`):

1. **Use Cases** (`site/en/docs/use-cases.md`, `site/ja/docs/use-cases.md`)
2. **CLI Examples** (`site/en/docs/examples.md`, `site/ja/docs/examples.md`)
3. **Operational Recipes** (`site/en/docs/recipes.md`, `site/ja/docs/recipes.md`)

All 6 documents target `pgextwin/catalog-clean-candidate`. Clean-apply readiness advances from **54/68 → 60/68** (actual clean-repo applied count remains **0/68** until Phase B placeholder resolution).

## Pack Contents (10 New Files)

- `README.md` — Overview and offline test command.
- `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Target clean-repo path mapping, undetermined placeholders, fact-verification table, duplicate absorption map, and EN↔JA cross-link matrix.
- `clean-apply-prep-batch10-manifest.json` — Machine-readable apply index and placeholder inventory (`null` for all undetermined values).
- `files/catalog-clean-candidate/site/en/docs/use-cases.md`
- `files/catalog-clean-candidate/site/ja/docs/use-cases.md`
- `files/catalog-clean-candidate/site/en/docs/examples.md`
- `files/catalog-clean-candidate/site/ja/docs/examples.md`
- `files/catalog-clean-candidate/site/en/docs/recipes.md`
- `files/catalog-clean-candidate/site/ja/docs/recipes.md`
- `test_clean_docs_apply_prep_batch10.py` — Offline `unittest` verification suite (7 tests).

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch10-usecases-ex-rec-v1/test_clean_docs_apply_prep_batch10.py -v
```

## Guardrails

- Staging draft PR only; new files only; zero edits to existing files; no new free-theme drafting.
- Undetermined placeholders (`{{SITE_BASE_URL}}`, `{{CLI_RELEASE_VERSION}}`) are preserved as `null` / undetermined without fabrication.
- No direct push to clean repos, formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission.
