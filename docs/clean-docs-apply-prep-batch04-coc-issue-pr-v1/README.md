# Clean Public Docs Apply Preparation Pack — Batch 04: Code of Conduct / Issue Templates / Pull Request Template (EN/JA, 18/68 → 24/68)

This staging preparation pack packages the final clean-repo apply-ready files for **Batch 04** following `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`), `theme_index` **10–12** (**Code of Conduct**, **Issue Templates**, **Pull Request Template** × EN/JA = 6 logical documents, materialized as 8 drop-in GitHub repository files), sourced from Pre-Apply Readiness Batch 04 (`#1382`). It advances clean-apply readiness from **18/68 → 24/68** (actual clean-repo applied count remains `0/68` until placeholders are resolved at Phase B).

## Contents (12 Files)

- **Final Apply-Ready Files Shared by `pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate` (8 files = 6 logical documents)**:
  - `files/shared-2repo/CODE_OF_CONDUCT.md` (`CODE_OF_CONDUCT.md`)
  - `files/shared-2repo/CODE_OF_CONDUCT_ja.md` (`CODE_OF_CONDUCT_ja.md`)
  - `files/shared-2repo/.github/ISSUE_TEMPLATE/bug_report_en.md` (`.github/ISSUE_TEMPLATE/bug_report_en.md`)
  - `files/shared-2repo/.github/ISSUE_TEMPLATE/feature_request_en.md` (`.github/ISSUE_TEMPLATE/feature_request_en.md`)
  - `files/shared-2repo/.github/ISSUE_TEMPLATE/bug_report_ja.md` (`.github/ISSUE_TEMPLATE/bug_report_ja.md`)
  - `files/shared-2repo/.github/ISSUE_TEMPLATE/feature_request_ja.md` (`.github/ISSUE_TEMPLATE/feature_request_ja.md`)
  - `files/shared-2repo/.github/PULL_REQUEST_TEMPLATE.md` (`.github/PULL_REQUEST_TEMPLATE.md`)
  - `files/shared-2repo/.github/PULL_REQUEST_TEMPLATE_ja.md` (`.github/PULL_REQUEST_TEMPLATE_ja.md`)
- **Mapping, Placeholder Inventory & Verification (4 files)**:
  - `APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md` — Clean repo/path mapping table and complete undetermined placeholder inventory (3 placeholders).
  - `clean-apply-prep-batch04-manifest.json` — Machine-readable manifest (`18/68 → 24/68`, sources `#1382` & `#1395`, previous `#1396`, `#1398`, `#1399`).
  - `test_clean_docs_apply_prep_batch04.py` — Offline `unittest` verification suite (7 test cases).
  - `README.md` — This overview.

## Verification

```bash
python3 -m unittest docs/clean-docs-apply-prep-batch04-coc-issue-pr-v1/test_clean_docs_apply_prep_batch04.py -v
```

## Guardrails

- Staging draft PR only; **zero direct pushes** to `pgextwin/build-clean-candidate` or `pgextwin/catalog-clean-candidate`.
- New files only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository mutation, or upstream submission performed. Phase B remains `0/2`.
