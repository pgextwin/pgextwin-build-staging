# Clean Apply Prep Batch 04 — Target Path Mapping & Undetermined Placeholder Inventory

- **Clean Apply Prep Batch**: 04 (`18/68 → 24/68` ready for clean-repo application once placeholders are resolved; actual clean-repo applied count remains `0/68` until applied)
- **Theme Selection Authority**: `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`, HEAD `3ae2451128ad770f72b90ff2b28e90897d6137b7`), `theme_index` **10–12** = **Code of Conduct / Issue Templates / Pull Request Template** (all sourced from Pre-Apply Batch 04 `#1382`).
- **Sources**:
  - Pre-Apply Readiness Batch 04: PR `#1382` (`2755e15ad26e3740464372fd3a94f4673d1a129b`)
  - Required 68-Doc Apply-Manifest v11: PR `#1395` (`3ae2451128ad770f72b90ff2b28e90897d6137b7`)
  - Previous Clean Apply Prep Batches: `#1396` (Batch 01), `#1398` (Batch 02), `#1399` (Batch 03)
- **Clean Repository Baselines (Read-Only Snapshot)**:
  - `pgextwin/build-clean-candidate` (ID `1512723678`, HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`) — **all 6 logical documents (8 files) apply**
  - `pgextwin/catalog-clean-candidate` (ID `1512723737`, HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) — **all 6 logical documents (8 files) apply**

## 1. Target Path Mapping Table（適用先パス対応表）

All 6 logical documents in Batch 04 (`issue-templates-en/ja` are split into drop-in GitHub `.github/ISSUE_TEMPLATE/` files `bug_report_*` + `feature_request_*`) apply identically to **both** clean repositories (`pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate`).

| # | Doc ID | Theme (`theme_index`) | Staged Apply-Ready File(s) (This Pack) | Target Clean Repos | Target Path(s) in Each Clean Repo | Action on Apply | Pre-Apply Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `code-of-conduct-en` | Code of Conduct (`10`) | `files/shared-2repo/CODE_OF_CONDUCT.md` | `build-clean-candidate`, `catalog-clean-candidate` | `CODE_OF_CONDUCT.md` | `create_new` | `#1382` (`#1321`) |
| 2 | `code-of-conduct-ja` | Code of Conduct (`10`) | `files/shared-2repo/CODE_OF_CONDUCT_ja.md` | `build-clean-candidate`, `catalog-clean-candidate` | `CODE_OF_CONDUCT_ja.md` | `create_new` | `#1382` (`#1321`) |
| 3 | `issue-templates-en` | Issue Templates (`11`) | `files/shared-2repo/.github/ISSUE_TEMPLATE/bug_report_en.md`, `feature_request_en.md` | `build-clean-candidate`, `catalog-clean-candidate` | `.github/ISSUE_TEMPLATE/bug_report_en.md`, `.github/ISSUE_TEMPLATE/feature_request_en.md` | `create_new` | `#1382` (`#1321`) |
| 4 | `issue-templates-ja` | Issue Templates (`11`) | `files/shared-2repo/.github/ISSUE_TEMPLATE/bug_report_ja.md`, `feature_request_ja.md` | `build-clean-candidate`, `catalog-clean-candidate` | `.github/ISSUE_TEMPLATE/bug_report_ja.md`, `.github/ISSUE_TEMPLATE/feature_request_ja.md` | `create_new` | `#1382` (`#1321`) |
| 5 | `pr-template-en` | Pull Request Template (`12`) | `files/shared-2repo/.github/PULL_REQUEST_TEMPLATE.md` | `build-clean-candidate`, `catalog-clean-candidate` | `.github/PULL_REQUEST_TEMPLATE.md` | `create_new` | `#1382` (`#1321`) |
| 6 | `pr-template-ja` | Pull Request Template (`12`) | `files/shared-2repo/.github/PULL_REQUEST_TEMPLATE_ja.md` | `build-clean-candidate`, `catalog-clean-candidate` | `.github/PULL_REQUEST_TEMPLATE_ja.md` | `create_new` | `#1382` (`#1321`) |

- **Sanitization applied for clean-repo readiness**: Removed internal staging/rehearsal PR references (`#1321`, `#1374`, `#1375`, `#1378`, `#1380`), staging commit SHAs, candidate repo names (`build-clean-candidate`, `catalog-clean-candidate`), and staging draft banners from all 8 final files while preserving all verified CLI 1.0 facts, relative links, and undetermined placeholders.

## 2. Undetermined Placeholder Inventory（未確定プレースホルダ一覧）

Zero fabrication policy: every placeholder below remains **未確定（Undetermined / `null` in JSON）** until formal Phase B cutover and release publication.

| Placeholder | Status | Appears In | Populate When |
| --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | Undetermined (`null`) | All 6 logical documents (8 files) | Public website domain/base URL is finalized at Phase B publication |
| `{{CONDUCT_CONTACT_EMAIL}}` | Undetermined (`null`) | `code-of-conduct-en`, `code-of-conduct-ja` | Designated private Code of Conduct contact email is finalized |
| `{{CLI_RELEASE_TAG}}` | Undetermined (`null`) | `issue-templates-en`, `issue-templates-ja` (`bug_report_en.md`, `bug_report_ja.md`) | Formal CLI release tag is cut |
