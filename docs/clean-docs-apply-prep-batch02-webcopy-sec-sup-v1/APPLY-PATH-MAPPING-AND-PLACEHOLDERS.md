# Clean Apply Prep Batch 02 — Target Path Mapping & Undetermined Placeholder Inventory

- **Clean Apply Prep Batch**: 02 (`6/68 → 12/68` ready for clean-repo application once placeholders are resolved; actual clean-repo applied count remains `0/68` until applied)
- **Theme Selection Authority**: `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`, HEAD `3ae2451128ad770f72b90ff2b28e90897d6137b7`), `theme_index` **4–6** = **Website Copy / SECURITY / SUPPORT** (all sourced from Pre-Apply Batch 02 `#1378`; note: `CODE_OF_CONDUCT` is `theme_index 10`, Batch 04 `#1382`).
- **Sources**:
  - Pre-Apply Readiness Batch 02: PR `#1378` (`e6d81b9497d8217f25d685fa026025bd1c8cbd2b`)
  - Required 68-Doc Apply-Manifest v11: PR `#1395` (`3ae2451128ad770f72b90ff2b28e90897d6137b7`)
  - Previous Clean Apply Prep Batch 01: PR `#1396` (`d056a4b9d2b32c85e4c21247bb8df69b670aeb02`)
- **Clean Repository Baselines (Read-Only Snapshot)**:
  - `pgextwin/build-clean-candidate` (ID `1512723678`, HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`) — **4 files targeted in Batch 02** (`SECURITY.md`, `SECURITY_ja.md`, `SUPPORT.md`, `SUPPORT_ja.md`)
  - `pgextwin/catalog-clean-candidate` (ID `1512723737`, HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) — **2 files targeted in Batch 02** (`docs/website/website-copy-en.md`, `docs/website/website-copy-ja.md`, plus HTML integration into `site/en/index.html` and `site/ja/index.html`)

## 1. Target Path Mapping Table（適用先パス対応表）

| # | Doc ID | Theme (`theme_index`) | Staged Apply-Ready File (This Pack) | Target Clean Repo | Target Path in Clean Repo | HTML Integration Target | Action on Apply | Pre-Apply Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `website-copy-en` | Website Copy (`4`) | `files/catalog-clean-candidate/docs/website/website-copy-en.md` | `pgextwin/catalog-clean-candidate` | `docs/website/website-copy-en.md` | `site/en/index.html` (overview block above preserved 29-item `Non-included` section) | `create_new_and_integrate_html` | `#1378` (`#1312`) |
| 2 | `website-copy-ja` | Website Copy (`4`) | `files/catalog-clean-candidate/docs/website/website-copy-ja.md` | `pgextwin/catalog-clean-candidate` | `docs/website/website-copy-ja.md` | `site/ja/index.html` (overview block above preserved 29-item `非収録` section) | `create_new_and_integrate_html` | `#1378` (`#1312`) |
| 3 | `security-en` | SECURITY (`5`) | `files/build-clean-candidate/SECURITY.md` | `pgextwin/build-clean-candidate` | `SECURITY.md` | — | `create_new` | `#1378` (`#1317`) |
| 4 | `security-ja` | SECURITY (`5`) | `files/build-clean-candidate/SECURITY_ja.md` | `pgextwin/build-clean-candidate` | `SECURITY_ja.md` | — | `create_new` | `#1378` (`#1317`) |
| 5 | `support-en` | SUPPORT (`6`) | `files/build-clean-candidate/SUPPORT.md` | `pgextwin/build-clean-candidate` | `SUPPORT.md` | — | `create_new` | `#1378` (`#1317`) |
| 6 | `support-ja` | SUPPORT (`6`) | `files/build-clean-candidate/SUPPORT_ja.md` | `pgextwin/build-clean-candidate` | `SUPPORT_ja.md` | — | `create_new` | `#1378` (`#1317`) |

- **Sanitization applied for clean-repo readiness**: Removed internal staging/rehearsal PR references (`#1307`, `#1312`, `#1317`, `#1319`, `#1374`, `#1375`, `#1378`), internal staging SHAs (`0d3ccb8b...`, `0c74bbb33480`, `f0cd3e6f4999`), candidate repo names (`build-clean-candidate`, `catalog-clean-candidate`), and staging-only draft banners from all 6 final files while preserving all verified CLI 1.0 facts, relative links, and undetermined placeholders.

## 2. Undetermined Placeholder Inventory（未確定プレースホルダ一覧）

Zero fabrication policy: every placeholder below remains **未確定（Undetermined / `null` in JSON）** until formal Phase B cutover and release publication.

| Placeholder | Status | Appears In | Populate When |
| --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | Undetermined (`null`) | All 6 files (`website-copy-en`, `website-copy-ja`, `security-en`, `security-ja`, `support-en`, `support-ja`) | Public website domain/base URL is finalized at Phase B publication |
| `{{CLI_RELEASE_TAG}}` | Undetermined (`null`) | `website-copy-en`, `website-copy-ja`, `support-en`, `support-ja` | Formal CLI release tag is cut |
| `{{CLI_EXE_URL}}` | Undetermined (`null`) | `website-copy-en`, `website-copy-ja` | Signed CLI executable release asset URL is published |
| `{{CLI_SHA256}}` | Undetermined (`null`) | `website-copy-en`, `website-copy-ja` | Signed CLI executable SHA-256 checksum is computed from release artifact |
| `{{SECURITY_ADVISORY_URL}}` | Undetermined (`null`) | `security-en`, `security-ja` | Final public GitHub Private Vulnerability Reporting URL is live |
| `{{SECURITY_CONTACT_EMAIL}}` | Undetermined (`null`) | `security-en`, `security-ja` | Designated private security contact email is finalized |
| `{{SECURITY_RESPONSE_SLA}}` | Undetermined (`null`) | `security-en`, `security-ja` | Maintainer security acknowledgment SLA window is approved |
| `{{BUILD_ISSUES_URL}}` | Undetermined (`null`) | `support-en`, `support-ja` | Final public `pgextwin` build repository Issues URL is live |
| `{{DISCUSSIONS_URL}}` | Undetermined (`null`) | `support-en`, `support-ja` | Final public GitHub Discussions URL is live |
| `{{CATALOG_ISSUES_URL}}` | Undetermined (`null`) | `support-en`, `support-ja` | Final public `pgextwin` catalog repository Issues URL is live |
