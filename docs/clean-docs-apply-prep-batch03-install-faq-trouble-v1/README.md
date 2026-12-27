# Clean Public Docs Apply Preparation Pack — Batch 03: Install / FAQ / Troubleshooting (EN/JA, 12/68 → 18/68)

This staging preparation pack packages the final clean-repo apply-ready files for **Batch 03** following `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`), `theme_index` **7–9** (**Install**, **FAQ**, **Troubleshooting** × EN/JA = 6 documents), sourced from Pre-Apply Readiness Batch 03 (`#1380`). It advances clean-apply readiness from **12/68 → 18/68** (actual clean-repo applied count remains `0/68` until placeholders are resolved at Phase B).

## Contents (10 Files)

- **Final Apply-Ready Files for `pgextwin/catalog-clean-candidate` (6 files)**:
  - `files/catalog-clean-candidate/site/en/docs/install.md` (`site/en/docs/install.md`)
  - `files/catalog-clean-candidate/site/ja/docs/install.md` (`site/ja/docs/install.md`)
  - `files/catalog-clean-candidate/site/en/docs/faq.md` (`site/en/docs/faq.md`)
  - `files/catalog-clean-candidate/site/ja/docs/faq.md` (`site/ja/docs/faq.md`)
  - `files/catalog-clean-candidate/site/en/docs/troubleshooting.md` (`site/en/docs/troubleshooting.md`)
  - `files/catalog-clean-candidate/site/ja/docs/troubleshooting.md` (`site/ja/docs/troubleshooting.md`)
- **Mapping, Placeholder Inventory & Verification (4 files)**:
  - `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Clean repo/path mapping table and complete undetermined placeholder inventory (7 placeholders).
  - `clean-apply-prep-batch03-manifest.json` — Machine-readable manifest (`12/68 → 18/68`, sources `#1380` & `#1395`, previous `#1396`, `#1398`).
  - `test_clean_docs_apply_prep_batch03.py` — Offline `unittest` verification suite (7 test cases).
  - `README.md` — This overview.

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch03-install-faq-trouble-v1/test_clean_docs_apply_prep_batch03.py -v
```

## Guardrails

- Staging draft PR only; **zero direct pushes** to `pgextwin/build-clean-candidate` or `pgextwin/catalog-clean-candidate`.
- New files only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission performed. Phase B remains `0/2`.
