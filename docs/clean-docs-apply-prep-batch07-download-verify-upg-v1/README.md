# Clean Apply Prep Batch 07 (36/68 → 42/68): Download / Verify / Upgrade & Uninstall (EN/JA)

This pack prepares the clean-repository apply-ready files for **Batch 07** (`theme_index` 19–21, EN/JA 6 documents) of the 68 required public documents, sourced from Pre-Apply Readiness Batch 07 (`#1387`, HEAD `977beb653f64a97f7f4f5be81b2666272d257f65`) and Apply-Manifest v11 (`#1395`):

1. **Download Guide** (`site/en/docs/download.md`, `site/ja/docs/download.md`)
2. **Verify Guide** (`site/en/docs/verify.md`, `site/ja/docs/verify.md`)
3. **Upgrade & Uninstall Guide** (`site/en/docs/upgrade-uninstall.md`, `site/ja/docs/upgrade-uninstall.md`)

All 6 documents target `pgextwin/catalog-clean-candidate`. Clean-apply readiness advances from **36/68 → 42/68** (actual clean-repo applied count remains **0/68** until Phase B placeholder resolution).

## Pack Contents (10 New Files)

- `README.md` — Overview and offline test command.
- `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Target clean-repo path mapping, undetermined placeholders, fact-verification table, duplicate absorption map, and EN↔JA cross-link matrix.
- `clean-apply-prep-batch07-manifest.json` — Machine-readable apply index and placeholder inventory (`null` for all undetermined values).
- `files/catalog-clean-candidate/site/en/docs/download.md`
- `files/catalog-clean-candidate/site/ja/docs/download.md`
- `files/catalog-clean-candidate/site/en/docs/verify.md`
- `files/catalog-clean-candidate/site/ja/docs/verify.md`
- `files/catalog-clean-candidate/site/en/docs/upgrade-uninstall.md`
- `files/catalog-clean-candidate/site/ja/docs/upgrade-uninstall.md`
- `test_clean_docs_apply_prep_batch07.py` — Offline `unittest` verification suite (7 tests).

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch07-download-verify-upg-v1/test_clean_docs_apply_prep_batch07.py -v
```

## Guardrails

- Staging draft PR only; new files only; zero edits to existing files; no new free-theme drafting.
- Undetermined placeholders (`{{SITE_BASE_URL}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`) are preserved as `null` / undetermined without fabrication.
- No direct push to clean repos, formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission.
