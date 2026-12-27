# Clean Apply Prep Batch 03 — Target Path Mapping & Undetermined Placeholder Inventory

- **Clean Apply Prep Batch**: 03 (`12/68 → 18/68` ready for clean-repo application once placeholders are resolved; actual clean-repo applied count remains `0/68` until applied)
- **Theme Selection Authority**: `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`, HEAD `3ae2451128ad770f72b90ff2b28e90897d6137b7`), `theme_index` **7–9** = **Install / FAQ / Troubleshooting** (all sourced from Pre-Apply Batch 03 `#1380`).
- **Sources**:
  - Pre-Apply Readiness Batch 03: PR `#1380` (`9c0f2293a61e10cb9946fd32c96faf3a0810532d`)
  - Required 68-Doc Apply-Manifest v11: PR `#1395` (`3ae2451128ad770f72b90ff2b28e90897d6137b7`)
  - Previous Clean Apply Prep Batches: `#1396` (Batch 01), `#1398` (Batch 02)
- **Clean Repository Baselines (Read-Only Snapshot)**:
  - `pgextwin/build-clean-candidate` (ID `1512723678`, HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`) — **0 files targeted in Batch 03**
  - `pgextwin/catalog-clean-candidate` (ID `1512723737`, HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) — **6 files targeted in Batch 03** (`site/en/docs/{install,faq,troubleshooting}.md`, `site/ja/docs/{install,faq,troubleshooting}.md`)

## 1. Target Path Mapping Table（適用先パス対応表）

| # | Doc ID | Theme (`theme_index`) | Staged Apply-Ready File (This Pack) | Target Clean Repo | Target Path in Clean Repo | Action on Apply | Pre-Apply Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `install-en` | Install (`7`) | `files/catalog-clean-candidate/site/en/docs/install.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/install.md` | `create_new` | `#1380` (`#1319`) |
| 2 | `install-ja` | Install (`7`) | `files/catalog-clean-candidate/site/ja/docs/install.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/install.md` | `create_new` | `#1380` (`#1319`) |
| 3 | `faq-en` | FAQ (`8`) | `files/catalog-clean-candidate/site/en/docs/faq.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/faq.md` | `create_new` | `#1380` (`#1319`) |
| 4 | `faq-ja` | FAQ (`8`) | `files/catalog-clean-candidate/site/ja/docs/faq.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/faq.md` | `create_new` | `#1380` (`#1319`) |
| 5 | `troubleshooting-en` | Troubleshooting (`9`) | `files/catalog-clean-candidate/site/en/docs/troubleshooting.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/troubleshooting.md` | `create_new` | `#1380` (`#1319`) |
| 6 | `troubleshooting-ja` | Troubleshooting (`9`) | `files/catalog-clean-candidate/site/ja/docs/troubleshooting.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/troubleshooting.md` | `create_new` | `#1380` (`#1319`) |

- **Sanitization applied for clean-repo readiness**: Removed internal staging/rehearsal PR references (`#1319`, `#1326`, `#1327`, `#1331`, `#1340`, `#1347`, `#1356`, `#1374`, `#1375`, `#1378`), staging commit SHAs (`e707f346...`, `74edabec2c13`), internal dev paths, and staging draft banners from all 6 final files while preserving all verified CLI 1.0 facts, relative EN↔JA and sibling links (`../../ja/docs/*.md`, `../../en/docs/*.md`, `install.md`, `faq.md`, `troubleshooting.md`), and undetermined placeholders.

## 2. Undetermined Placeholder Inventory（未確定プレースホルダ一覧）

Zero fabrication policy: every placeholder below remains **未確定（Undetermined / `null` in JSON）** until formal Phase B cutover and release publication.

| Placeholder | Status | Appears In | Populate When |
| --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | Undetermined (`null`) | All 6 files (`install-en`, `install-ja`, `faq-en`, `faq-ja`, `troubleshooting-en`, `troubleshooting-ja`) | Public website domain/base URL is finalized at Phase B publication |
| `{{CLI_RELEASE_TAG}}` | Undetermined (`null`) | `install-en`, `install-ja` | Formal CLI release tag is cut |
| `{{CLI_EXE_URL}}` | Undetermined (`null`) | `install-en`, `install-ja` | Signed CLI executable release asset URL is published |
| `{{CLI_SHA256}}` | Undetermined (`null`) | `install-en`, `install-ja` | Signed CLI executable SHA-256 checksum is computed from release artifact |
| `{{CATALOG_ISSUES_URL}}` | Undetermined (`null`) | `troubleshooting-en`, `troubleshooting-ja` | Final public `pgextwin` catalog repository Issues URL is live |
| `{{BUILD_ISSUES_URL}}` | Undetermined (`null`) | `troubleshooting-en`, `troubleshooting-ja` | Final public `pgextwin` build repository Issues URL is live |
| `{{DISCUSSIONS_URL}}` | Undetermined (`null`) | `troubleshooting-en`, `troubleshooting-ja` | Final public GitHub Discussions URL is live |
