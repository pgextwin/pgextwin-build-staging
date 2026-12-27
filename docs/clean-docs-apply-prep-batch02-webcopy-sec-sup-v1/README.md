# Clean Public Docs Apply Preparation Pack — Batch 02: Website Copy / SECURITY / SUPPORT (EN/JA, 6/68 → 12/68)

This staging preparation pack packages the final clean-repo apply-ready files for **Batch 02** following `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`), `theme_index` **4–6** (**Website Copy**, **SECURITY**, **SUPPORT** × EN/JA = 6 documents), sourced from Pre-Apply Readiness Batch 02 (`#1378`). It advances clean-apply readiness from **6/68 → 12/68** (actual clean-repo applied count remains `0/68` until placeholders are resolved at Phase B).

## Contents (10 Files)

- **Final Apply-Ready Files for `pgextwin/catalog-clean-candidate` (2 files)**:
  - `files/catalog-clean-candidate/docs/website/website-copy-en.md` (`docs/website/website-copy-en.md`, HTML integration target: `site/en/index.html`)
  - `files/catalog-clean-candidate/docs/website/website-copy-ja.md` (`docs/website/website-copy-ja.md`, HTML integration target: `site/ja/index.html`)
- **Final Apply-Ready Files for `pgextwin/build-clean-candidate` (4 files)**:
  - `files/build-clean-candidate/SECURITY.md` (`SECURITY.md`)
  - `files/build-clean-candidate/SECURITY_ja.md` (`SECURITY_ja.md`)
  - `files/build-clean-candidate/SUPPORT.md` (`SUPPORT.md`)
  - `files/build-clean-candidate/SUPPORT_ja.md` (`SUPPORT_ja.md`)
- **Mapping, Placeholder Inventory & Verification (4 files)**:
  - `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Clean repo/path mapping table and complete undetermined placeholder inventory (10 placeholders).
  - `clean-apply-prep-batch02-manifest.json` — Machine-readable manifest (`6/68 → 12/68`, sources `#1378` & `#1395`, previous `#1396`).
  - `test_clean_docs_apply_prep_batch02.py` — Offline `unittest` verification suite (7 test cases).
  - `README.md` — This overview.

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch02-webcopy-sec-sup-v1/test_clean_docs_apply_prep_batch02.py -v
```

## Guardrails

- Staging draft PR only; **zero direct pushes** to `pgextwin/build-clean-candidate` or `pgextwin/catalog-clean-candidate`.
- New files only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission performed. Phase B remains `0/2`.
