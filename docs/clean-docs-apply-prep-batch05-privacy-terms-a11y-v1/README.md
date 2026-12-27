# Clean Public Docs Apply Preparation Pack — Batch 05: Privacy Policy / Terms of Use / Accessibility Statement (EN/JA, 24/68 → 30/68)

This staging preparation pack packages the final clean-repo apply-ready files for **Batch 05** following `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`), `theme_index` **13–15** (**Privacy Policy**, **Terms of Use**, **Accessibility Statement** × EN/JA = 6 documents), sourced from Pre-Apply Readiness Batch 05 (`#1385`). It advances clean-apply readiness from **24/68 → 30/68** (actual clean-repo applied count remains `0/68` until placeholders are resolved at Phase B).

## Contents (10 Files)

- **Final Apply-Ready Files for `pgextwin/catalog-clean-candidate` (6 files)**:
  - `files/catalog-clean-candidate/site/en/docs/privacy.md` (`site/en/docs/privacy.md`)
  - `files/catalog-clean-candidate/site/ja/docs/privacy.md` (`site/ja/docs/privacy.md`)
  - `files/catalog-clean-candidate/site/en/docs/terms.md` (`site/en/docs/terms.md`)
  - `files/catalog-clean-candidate/site/ja/docs/terms.md` (`site/ja/docs/terms.md`)
  - `files/catalog-clean-candidate/site/en/docs/accessibility.md` (`site/en/docs/accessibility.md`)
  - `files/catalog-clean-candidate/site/ja/docs/accessibility.md` (`site/ja/docs/accessibility.md`)
- **Mapping, Placeholder Inventory & Verification (4 files)**:
  - `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Clean repo/path mapping table and complete undetermined placeholder inventory (6 placeholders).
  - `clean-apply-prep-batch05-manifest.json` — Machine-readable manifest (`24/68 → 30/68`, sources `#1385` & `#1395`, previous `#1396`, `#1398`, `#1399`, `#1400`).
  - `test_clean_docs_apply_prep_batch05.py` — Offline `unittest` verification suite (7 test cases).
  - `README.md` — This overview.

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch05-privacy-terms-a11y-v1/test_clean_docs_apply_prep_batch05.py -v
```

## Guardrails

- Staging draft PR only; **zero direct pushes** to `pgextwin/build-clean-candidate` or `pgextwin/catalog-clean-candidate`.
- New files only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission performed. Phase B remains `0/2`.
