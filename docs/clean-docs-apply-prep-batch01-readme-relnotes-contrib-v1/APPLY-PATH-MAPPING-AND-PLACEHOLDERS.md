# Clean Apply Prep Batch 01 — Target Path Mapping & Undetermined Placeholder Inventory

- **Clean Apply Batch**: 01 (`0/68 → 6/68` when applied by Claude to clean repos)
- **Sources**:
  - Pre-Apply Readiness Batch 01: PR `#1375` (`36cd0538b8125e6d6b2e2c7f72b5fbf15953f197`)
  - Required 68-Doc Apply-Manifest v11: PR `#1395` (`3ae2451128ad770f72b90ff2b28e90897d6137b7`)
- **Clean Repository Baselines (Read-Only Snapshot)**:
  - `pgextwin/build-clean-candidate` (ID `1512723678`, HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`)
  - `pgextwin/catalog-clean-candidate` (ID `1512723737`, HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) — **0 files targeted in Batch 01** (Batch 01 covers build-repo README, Release Notes, and CONTRIBUTING).

## 1. Target Path Mapping Table（適用先パス対応表）

| # | Doc ID | Theme (`theme_index`) | Staged Apply-Ready File (This Pack) | Target Clean Repo | Target Path in Clean Repo | Action on Apply | Pre-Apply Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `readme-en` | README (`1`) | `files/build-clean-candidate/README.md` | `pgextwin/build-clean-candidate` | `README.md` | `replace_existing` | `#1375` (`#1312`) |
| 2 | `readme-ja` | README (`1`) | `files/build-clean-candidate/README_ja.md` | `pgextwin/build-clean-candidate` | `README_ja.md` | `replace_existing` | `#1375` (`#1312`) |
| 3 | `release-notes-en` | Release Notes (`2`) | `files/build-clean-candidate/docs/releases/release-notes-en.md` | `pgextwin/build-clean-candidate` | `docs/releases/release-notes-en.md` | `create_new` | `#1375` (`#1312`) |
| 4 | `release-notes-ja` | Release Notes (`2`) | `files/build-clean-candidate/docs/releases/release-notes-ja.md` | `pgextwin/build-clean-candidate` | `docs/releases/release-notes-ja.md` | `create_new` | `#1375` (`#1312`) |
| 5 | `contributing-en` | CONTRIBUTING (`3`) | `files/build-clean-candidate/CONTRIBUTING.md` | `pgextwin/build-clean-candidate` | `CONTRIBUTING.md` | `create_new` | `#1375` (`#1317`) |
| 6 | `contributing-ja` | CONTRIBUTING (`3`) | `files/build-clean-candidate/CONTRIBUTING_ja.md` | `pgextwin/build-clean-candidate` | `CONTRIBUTING_ja.md` | `create_new` | `#1375` (`#1317`) |

- **Sanitization applied for clean-repo readiness**: Removed internal staging/rehearsal PR references (`#1312`, `#1317`, `#1319`, `#1321`, `#1324`, `#1326`, `#1327`, `#1331`, `#1340`, `#1374`, `#1308`, `#1309`, `#1123`) and staging-only draft banners from the 6 final files while preserving all verified CLI 1.0 facts, relative links (`LICENSE`, `THIRD-PARTY-NOTICES.md`, `README.md` ⇔ `README_ja.md`, `CONTRIBUTING.md` ⇔ `CONTRIBUTING_ja.md`, `docs/releases/release-notes-en.md` ⇔ `docs/releases/release-notes-ja.md`), and undetermined placeholders.

## 2. Undetermined Placeholder Inventory（未確定プレースホルダ一覧）

Zero fabrication policy: every placeholder below remains **未確定（Undetermined / `null` in JSON）** until formal Phase B cutover and release publication.

| Placeholder | Status | Appears In | Populate When |
| --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | Undetermined (`null`) | All 6 files (`README.md`, `README_ja.md`, `CONTRIBUTING.md`, `CONTRIBUTING_ja.md`, `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md`) | Public website domain/base URL is finalized at Phase B publication |
| `{{BUILD_RELEASES_URL}}` | Undetermined (`null`) | `README.md`, `README_ja.md` | Final public `pgextwin` build repository Releases URL is live |
| `{{BUILD_ISSUES_URL}}` | Undetermined (`null`) | `CONTRIBUTING.md`, `CONTRIBUTING_ja.md` | Final public `pgextwin` build repository Issues URL is live |
| `{{RELEASE_TAG}}` | Undetermined (`null`) | `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md` | Formal release tag is cut |
| `{{RELEASE_DATE}}` | Undetermined (`null`) | `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md` | Formal release date is finalized |
| `{{CLI_RELEASE_TAG}}` | Undetermined (`null`) | `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md` | Formal CLI release tag is cut |
| `{{PUBLISHED_COMBINATION_COUNT}}` | Undetermined (`null`) | `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md` | Final published extension × PostgreSQL count is verified from signed catalog |
| `{{CLI_EXE_URL}}` | Undetermined (`null`) | `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md` | Signed CLI executable release asset URL is published |
| `{{CLI_SHA256}}` | Undetermined (`null`) | `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md` | Signed CLI executable SHA-256 checksum is computed from release artifact |
| `{{SIGNED_CATALOG_SHA256}}` | Undetermined (`null`) | `docs/releases/release-notes-en.md`, `docs/releases/release-notes-ja.md` | Signed `pgextwin.catalog.feed/v1` SHA-256 checksum is computed at publication |
