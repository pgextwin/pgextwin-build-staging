# Fact-Verification Table, Duplicate Absorption Map & Cross-Link Matrix (Batch 02: Website Copy / SECURITY / SUPPORT)

## 1. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Field Checked | Source Evidence | Verification Status | Pre-Apply Action Taken |
| --- | --- | --- | --- | --- |
| `website-copy-en`, `website-copy-ja` | CLI subcommand list (`list`, `download`, `verify`, `--version`, `COMMAND --help`) | `pgextwin/catalog-clean-candidate/tools/registry-v1/README.md` (`74edabec2c13`) | **Mismatch found in `#1312`** (`#1312` Website Copy listed unsupported `install` subcommand and "Find, verify, and install") | Removed `install`; updated headline/lead to reflect non-invasive catalog browsing, downloading, and offline verification (`pgextwin.catalog.feed/v1`). |
| `website-copy-en`, `website-copy-ja` | Target HTML files, catalog baseline SHA, SEO snippet pairing & `Non-included (29 items)` preservation | PR `#1312` (`baa36b8a...`), `#1307` (`seo-external-6-clean-catalog-0d3ccb8b-apply-input-v1`), `pgextwin/catalog-clean-candidate@0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` | **Verified** | Preserved exact target paths (`site/en/index.html`, `site/ja/index.html`), `#1307` `noindex` guard until Phase B cutover, and `Non-included (29 items)` section transition note. |
| `support-en`, `support-ja` | CLI phrasing ("if installed via CLI") | PR `#1317` (`faf1aca5...`) vs. CLI 1.0 contract (`74edabec2c13`) | **Imprecise wording in `#1317`** | Refined to "if staged via CLI (`pgextwin --version` and `pgextwin verify DIR --json` output)" so non-invasive CLI boundaries stay consistent. |
| `security-en`, `security-ja` | Scope split between `build` repo and `catalog` repo + upstream vulnerability reporting | PR `#1317` (`faf1aca53ba08bfbdb4a1869d4d6d5cbcb6510a0`) | **Verified** | Preserved repo scope boundaries and added explicit `pgextwin.catalog.feed/v1` reference. |
| All 6 docs | Public site URL, CLI release tag/SHA-256, security advisory URL, security contact email, response SLA, GitHub Issues/Discussions URLs | Phase B `0/2` (not yet published) | **Undetermined** | Kept strictly as `{{SITE_BASE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SECURITY_CONTACT_EMAIL}}`, `{{SECURITY_RESPONSE_SLA}}`, `{{BUILD_ISSUES_URL}}`, `{{CATALOG_ISSUES_URL}}`, `{{DISCUSSIONS_URL}}` (and `null` in apply index). |

## 2. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Duplicate / Secondary Side (重複側の扱い) | Resolution Applied in Batch 02 |
| --- | --- | --- | --- |
| Full CLI syntax & quickstart walkthrough | `#1327` (`quickstart-en/ja.md`), `#1331` (`cli-reference-en/ja.md`), `#1374` (`docs-hub-en/ja.md`) | `website-copy-en/ja.md` (`#1312`) | Website Copy keeps high-level hero/lead & value summary only and points to `docs-hub-en/ja.md`. |
| Frequently asked questions & detailed troubleshooting steps | `#1319` (`faq-en/ja.md`, `troubleshooting-en/ja.md`) | `SUPPORT.md` / `SUPPORT_ja.md` (`#1317`) | SUPPORT focuses strictly on triage channels, required diagnostic fields, and scope boundaries, linking to `faq` / `troubleshooting`. |
| Contribution rules & PR workflow | `#1375` (`CONTRIBUTING.md` / `CONTRIBUTING_ja.md`, Batch 01) | `SECURITY.md`, `SUPPORT.md` | Cross-linked to Batch 01 `CONTRIBUTING` instead of repeating PR guidelines. |
| Vulnerability disclosure instructions | `SECURITY.md` / `SECURITY_ja.md` (this pack) | `SUPPORT.md` / `SUPPORT_ja.md`, `CONTRIBUTING` (`#1375`) | SUPPORT explicitly redirects security reports to `SECURITY.md` / `SECURITY_ja.md`. |
| Full 68-document apply-manifest skeleton | `required-68-docs-apply-manifest-skeleton.json` (this pack) | Individual per-batch indexes | Absorbed and unified all 34 themes (68 docs) with exact Batch 01 (`6`), Batch 02 (`6`), and pending (`56`) status tracking. |

## 3. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Document | EN↔JA Bilingual Pair Link | Batch 02 Cross-Links | Canonical Neighbor Links (Verified Filenames) |
| --- | --- | --- | --- |
| `drafts/website/website-copy-en.md` | `website-copy-ja.md` | `SECURITY.md`, `SUPPORT.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `release-notes-en.md` (`#1375`), `CONTRIBUTING.md` (`#1375`) |
| `drafts/website/website-copy-ja.md` | `website-copy-en.md` | `SECURITY_ja.md`, `SUPPORT_ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `release-notes-ja.md` (`#1375`), `CONTRIBUTING_ja.md` (`#1375`) |
| `drafts/clean-build/SECURITY.md` | `SECURITY_ja.md` | `SUPPORT.md`, `website-copy-en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `CONTRIBUTING.md` (`#1375`) |
| `drafts/clean-build/SECURITY_ja.md` | `SECURITY.md` | `SUPPORT_ja.md`, `website-copy-ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `CONTRIBUTING_ja.md` (`#1375`) |
| `drafts/clean-build/SUPPORT.md` | `SUPPORT_ja.md` | `SECURITY.md`, `website-copy-en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `CONTRIBUTING.md` (`#1375`), `faq-en.md` (`#1319`), `troubleshooting-en.md` (`#1319`) |
| `drafts/clean-build/SUPPORT_ja.md` | `SUPPORT.md` | `SECURITY_ja.md`, `website-copy-ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `CONTRIBUTING_ja.md` (`#1375`), `faq-ja.md` (`#1319`), `troubleshooting-ja.md` (`#1319`) |
