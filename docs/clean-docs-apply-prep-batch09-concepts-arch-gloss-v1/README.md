# Clean Apply Prep Batch 09 (48/68 → 54/68): Core Concepts / Architecture Overview / Glossary (EN/JA)

This pack prepares the clean-repository apply-ready files for **Batch 09** (`theme_index` 25–27, EN/JA 6 documents) of the 68 required public documents, sourced from Pre-Apply Readiness Batch 09 (`#1391`, HEAD `07b9e0e51b3177f160fd9921e70f5f8207d79122`) and Apply-Manifest v11 (`#1395`):

1. **Core Concepts** (`site/en/docs/concepts.md`, `site/ja/docs/concepts.md`)
2. **Architecture Overview** (`site/en/docs/architecture-overview.md`, `site/ja/docs/architecture-overview.md`)
3. **Glossary** (`site/en/docs/glossary.md`, `site/ja/docs/glossary.md`)

All 6 documents target `pgextwin/catalog-clean-candidate`. Clean-apply readiness advances from **48/68 → 54/68** (actual clean-repo applied count remains **0/68** until Phase B placeholder resolution).

## Pack Contents (10 New Files)

- `README.md` — Overview and offline test command.
- `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Target clean-repo path mapping, undetermined placeholders, fact-verification table, duplicate absorption map, and EN↔JA cross-link matrix.
- `clean-apply-prep-batch09-manifest.json` — Machine-readable apply index and placeholder inventory (`null` for all undetermined values).
- `files/catalog-clean-candidate/site/en/docs/concepts.md`
- `files/catalog-clean-candidate/site/ja/docs/concepts.md`
- `files/catalog-clean-candidate/site/en/docs/architecture-overview.md`
- `files/catalog-clean-candidate/site/ja/docs/architecture-overview.md`
- `files/catalog-clean-candidate/site/en/docs/glossary.md`
- `files/catalog-clean-candidate/site/ja/docs/glossary.md`
- `test_clean_docs_apply_prep_batch09.py` — Offline `unittest` verification suite (7 tests).

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch09-concepts-arch-gloss-v1/test_clean_docs_apply_prep_batch09.py -v
```

## Guardrails

- Staging draft PR only; new files only; zero edits to existing files; no new free-theme drafting.
- Undetermined placeholders (`{{SITE_BASE_URL}}`, `{{BUILD_REPO_URL}}`, `{{CATALOG_REPO_URL}}`, `{{CLI_RELEASE_VERSION}}`) are preserved as `null` / undetermined without fabrication.
- No direct push to clean repos, formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission.
