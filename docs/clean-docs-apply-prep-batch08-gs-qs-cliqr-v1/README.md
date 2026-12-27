# Clean Apply Prep Batch 08 (42/68 → 48/68): Getting Started / Quickstart / CLI Quick Reference (EN/JA)

This pack prepares the clean-repository apply-ready files for **Batch 08** (`theme_index` 22–24, EN/JA 6 documents) of the 68 required public documents, sourced from Pre-Apply Readiness Batch 08 (`#1389`, HEAD `e08383a316dba0d6c65f3470f3af44b802927425`) and Apply-Manifest v11 (`#1395`):

1. **Getting Started** (`site/en/docs/getting-started.md`, `site/ja/docs/getting-started.md`)
2. **Quickstart Guide** (`site/en/docs/quickstart.md`, `site/ja/docs/quickstart.md`)
3. **CLI Quick Reference & First-Run Checklist** (`site/en/docs/cli-quick-reference.md`, `site/ja/docs/cli-quick-reference.md`)

All 6 documents target `pgextwin/catalog-clean-candidate`. Clean-apply readiness advances from **42/68 → 48/68** (actual clean-repo applied count remains **0/68** until Phase B placeholder resolution).

## Pack Contents (10 New Files)

- `README.md` — Overview and offline test command.
- `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Target clean-repo path mapping, undetermined placeholders, fact-verification table, duplicate absorption map, and EN↔JA cross-link matrix.
- `clean-apply-prep-batch08-manifest.json` — Machine-readable apply index and placeholder inventory (`null` for all undetermined values).
- `files/catalog-clean-candidate/site/en/docs/getting-started.md`
- `files/catalog-clean-candidate/site/ja/docs/getting-started.md`
- `files/catalog-clean-candidate/site/en/docs/quickstart.md`
- `files/catalog-clean-candidate/site/ja/docs/quickstart.md`
- `files/catalog-clean-candidate/site/en/docs/cli-quick-reference.md`
- `files/catalog-clean-candidate/site/ja/docs/cli-quick-reference.md`
- `test_clean_docs_apply_prep_batch08.py` — Offline `unittest` verification suite (7 tests).

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch08-gs-qs-cliqr-v1/test_clean_docs_apply_prep_batch08.py -v
```

## Guardrails

- Staging draft PR only; new files only; zero edits to existing files; no new free-theme drafting.
- Undetermined placeholders (`{{SITE_BASE_URL}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`) are preserved as `null` / undetermined without fabrication.
- No direct push to clean repos, formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission.
