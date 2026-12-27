# Clean Apply Prep Batch 05 — Target Path Mapping & Undetermined Placeholder Inventory

- **Clean Apply Prep Batch**: 05 (`24/68 → 30/68` ready for clean-repo application once placeholders are resolved; actual clean-repo applied count remains `0/68` until applied)
- **Theme Selection Authority**: `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`, HEAD `3ae2451128ad770f72b90ff2b28e90897d6137b7`), `theme_index` **13–15** = **Privacy Policy / Terms of Use / Accessibility Statement** (all sourced from Pre-Apply Batch 05 `#1385`).
- **Sources**:
  - Pre-Apply Readiness Batch 05: PR `#1385` (`99cc5a0d4776849cfb38f177efcffda6c9c9e5f3`)
  - Required 68-Doc Apply-Manifest v11: PR `#1395` (`3ae2451128ad770f72b90ff2b28e90897d6137b7`)
  - Previous Clean Apply Prep Batches: `#1396` (Batch 01), `#1398` (Batch 02), `#1399` (Batch 03), `#1400` (Batch 04)
- **Clean Repository Baselines (Read-Only Snapshot)**:
  - `pgextwin/build-clean-candidate` (ID `1512723678`, HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`) — **0 files targeted in Batch 05**
  - `pgextwin/catalog-clean-candidate` (ID `1512723737`, HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) — **6 files targeted in Batch 05** (`site/en/docs/{privacy,terms,accessibility}.md`, `site/ja/docs/{privacy,terms,accessibility}.md`)

## 1. Target Path Mapping Table（適用先パス対応表）

| # | Doc ID | Theme (`theme_index`) | Staged Apply-Ready File (This Pack) | Target Clean Repo | Target Path in Clean Repo | Action on Apply | Pre-Apply Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `privacy-en` | Privacy Policy (`13`) | `files/catalog-clean-candidate/site/en/docs/privacy.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/privacy.md` | `create_new` | `#1385` (`#1322`) |
| 2 | `privacy-ja` | Privacy Policy (`13`) | `files/catalog-clean-candidate/site/ja/docs/privacy.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/privacy.md` | `create_new` | `#1385` (`#1322`) |
| 3 | `terms-en` | Terms of Use (`14`) | `files/catalog-clean-candidate/site/en/docs/terms.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/terms.md` | `create_new` | `#1385` (`#1322`) |
| 4 | `terms-ja` | Terms of Use (`14`) | `files/catalog-clean-candidate/site/ja/docs/terms.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/terms.md` | `create_new` | `#1385` (`#1322`) |
| 5 | `accessibility-en` | Accessibility Statement (`15`) | `files/catalog-clean-candidate/site/en/docs/accessibility.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/accessibility.md` | `create_new` | `#1385` (`#1322`) |
| 6 | `accessibility-ja` | Accessibility Statement (`15`) | `files/catalog-clean-candidate/site/ja/docs/accessibility.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/accessibility.md` | `create_new` | `#1385` (`#1322`) |

- **Sanitization applied for clean-repo readiness**: Removed internal staging/rehearsal PR references (`#1322`, `#1307`), staging status lines, candidate repo names (`build-clean-candidate`, `catalog-clean-candidate`), and Phase B staging references from all 6 final files while preserving all verified CLI 1.0 facts, relative EN↔JA and sibling links, and undetermined placeholders.

## 2. Undetermined Placeholder Inventory（残プレースホルダ一覧）

Zero fabrication policy: every placeholder below remains **未確定（Undetermined / `null` in JSON）** until formal Phase B cutover and release publication.

| Placeholder | Status | Appears In | Populate When |
| --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | Undetermined (`null`) | All 6 files (`privacy-en`, `privacy-ja`, `terms-en`, `terms-ja`, `accessibility-en`, `accessibility-ja`) | Public website domain/base URL is finalized at Phase B publication |
| `{{EFFECTIVE_DATE}}` | Undetermined (`null`) | `privacy-en`, `privacy-ja`, `terms-en`, `terms-ja` | Formal publication / effective date is finalized |
| `{{GA_ID}}` | Undetermined (`null`) | `privacy-en`, `privacy-ja` | Optional aggregate web analytics ID is approved and enabled |
| `{{PRIVACY_CONTACT_EMAIL}}` | Undetermined (`null`) | `privacy-en`, `privacy-ja` | Designated privacy contact email is finalized |
| `{{CATALOG_ISSUES_URL}}` | Undetermined (`null`) | `accessibility-en`, `accessibility-ja` | Final public `pgextwin` catalog repository Issues URL is live |
| `{{ACCESSIBILITY_CONTACT_EMAIL}}` | Undetermined (`null`) | `accessibility-en`, `accessibility-ja` | Designated accessibility contact email is finalized |
