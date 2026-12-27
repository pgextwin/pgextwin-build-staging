# Clean Public Docs Apply Preparation Pack — Batch 06: Changelog / Versioning Policy / Deprecation Policy (EN/JA, 30/68 → 36/68)

This staging preparation pack packages the final clean-repo apply-ready files for **Batch 06** following `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`), `theme_index` **16–18** (**Changelog**, **Versioning Policy**, **Deprecation & End-of-Life Policy** × EN/JA = 6 documents), sourced from Pre-Apply Readiness Batch 06 (`#1386`). It advances clean-apply readiness from **30/68 → 36/68** (actual clean-repo applied count remains `0/68` until placeholders are resolved at Phase B).

## Contents (10 Files)

- **Final Apply-Ready Files Shared by `pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate` (6 files)**:
  - `files/shared-2repo/CHANGELOG.md` (`CHANGELOG.md`)
  - `files/shared-2repo/CHANGELOG_ja.md` (`CHANGELOG_ja.md`)
  - `files/shared-2repo/docs/VERSIONING.md` (`docs/VERSIONING.md`)
  - `files/shared-2repo/docs/VERSIONING_ja.md` (`docs/VERSIONING_ja.md`)
  - `files/shared-2repo/docs/DEPRECATION.md` (`docs/DEPRECATION.md`)
  - `files/shared-2repo/docs/DEPRECATION_ja.md` (`docs/DEPRECATION_ja.md`)
- **Mapping, Placeholder Inventory, Fact/Dedup Summary & Verification (4 files)**:
  - `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md`
  - `clean-apply-prep-batch06-manifest.json`
  - `test_clean_docs_apply_prep_batch06.py`
  - `README.md`

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch06-changelog-ver-dep-v1/test_clean_docs_apply_prep_batch06.py -v
```

## Guardrails

- Staging draft PR only; **zero direct pushes** to `pgextwin/build-clean-candidate` or `pgextwin/catalog-clean-candidate`.
- New files only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission performed. Phase B remains `0/2`.
