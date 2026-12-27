# Clean Public Docs Apply Preparation Pack — Batch 01: README / Release Notes / CONTRIBUTING (EN/JA, 0/68 → 6/68)

This staging preparation pack packages the final clean-repo apply-ready files for **Batch 01** (`theme_index` 1–3: **README**, **Release Notes**, **CONTRIBUTING** × EN/JA = 6 documents), sourced from Pre-Apply Readiness Batch 01 (`#1375`) and Apply-Manifest v11 (`#1395`). Once reviewed and applied to `pgextwin/build-clean-candidate`, clean-repo public documentation application advances from **0/68 → 6/68**.

## Contents (10 Files)

- **Final Apply-Ready Files for `pgextwin/build-clean-candidate` (6 files)**:
  - `files/build-clean-candidate/README.md` (`replace_existing` → `README.md`)
  - `files/build-clean-candidate/README_ja.md` (`replace_existing` → `README_ja.md`)
  - `files/build-clean-candidate/docs/releases/release-notes-en.md` (`create_new` → `docs/releases/release-notes-en.md`)
  - `files/build-clean-candidate/docs/releases/release-notes-ja.md` (`create_new` → `docs/releases/release-notes-ja.md`)
  - `files/build-clean-candidate/CONTRIBUTING.md` (`create_new` → `CONTRIBUTING.md`)
  - `files/build-clean-candidate/CONTRIBUTING_ja.md` (`create_new` → `CONTRIBUTING_ja.md`)
- **Mapping, Placeholder Inventory & Verification (4 files)**:
  - `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Target clean repo/path mapping table (`build-clean-candidate` vs `catalog-clean-candidate`) and complete undetermined placeholder inventory.
  - `clean-apply-prep-batch01-manifest.json` — Machine-readable manifest (`0/68 → 6/68`, sources `#1375` & `#1395`, all 10 undetermined placeholders explicitly `null`).
  - `test_clean_docs_apply_prep_batch01.py` — Offline `unittest` verification suite (7 test cases).
  - `README.md` — This overview.

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch01-readme-relnotes-contrib-v1/test_clean_docs_apply_prep_batch01.py -v
```

## Guardrails

- Staging draft PR only; **zero direct pushes** to `pgextwin/build-clean-candidate` or `pgextwin/catalog-clean-candidate`.
- New files only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission performed. Phase B remains `0/2`.
