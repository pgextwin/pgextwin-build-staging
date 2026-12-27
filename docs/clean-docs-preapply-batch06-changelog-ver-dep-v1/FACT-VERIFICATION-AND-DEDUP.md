# Fact-Verification Table, Duplicate Absorption Map & Cross-Link Matrix (Batch 06: Changelog / Versioning / Deprecation)

## 1. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Field Checked | Source Evidence | Verification Status | Pre-Apply Action Taken |
| --- | --- | --- | --- | --- |
| `changelog-en`, `changelog-ja` | Clean 2-repo scope (`pgextwin/build-clean-candidate`, `pgextwin/catalog-clean-candidate`), PG `15`–`19`, 29 reviewed non-included items, verified CLI 1.0 contract (`list`/`download`/`verify`/`--version`/`COMMAND --help`, `pgextwin.catalog.feed/v1`) | PR `#1324` (`165133ad0595be7fb833349d7256aef3ac374c53`), `tools/registry-v1/README.md` (`74edabec2c13`), Batch 02 `#1378` (`website-copy-en/ja.md`) | **Verified (Refined)** | Clarified clean candidate repo names prior to Phase B cutover; removed external Keep a Changelog URLs and replaced assumed web slugs `{{SITE}}en/` / `{{SITE}}ja/` with undetermined `{{SITE_BASE_URL}}` (`target_web_slug: null`). |
| `versioning-en`, `versioning-ja` | Semantic Versioning (`cli-v<MAJOR>.<MINOR>.<PATCH>`), `tools/registry-v1/README.md` contract surface, PG majors `15`–`19`, architectures `x64`/`x86`, origins (`central`/`external`/`standalone`), categories (`extensions`/`spatial`/`tools`/`drivers`), `pgextwin.catalog.feed/v1` | PR `#1324`, `tools/registry-v1/README.md` (`74edabec2c13`) | **Verified** | Aligned CLI command list, architecture/origin/category tokens, and feed schema identifier verbatim with verified CLI 1.0 contract. |
| `deprecation-en`, `deprecation-ja` | PG `15`–`19` lifecycle tied to upstream PGDG EOL, Non-included list transparency on upstream archival/license change, advance notice before CLI/feed major removal, immutable published SHA-256 records with explicit withdrawal logging | PR `#1324`, Batch 02 `#1378` (`SECURITY.md`, `website-copy-en/ja.md`) | **Verified** | Preserved immutability and explicit withdrawal policy; linked emergency security withdrawal to `SECURITY.md` / `SECURITY_ja.md` (`#1378`). |
| All 6 docs | Release tag, release date, initial CLI version, deprecation notice window duration, public site base URL & slugs | Phase B `0/2` (not yet published) | **Undetermined** | Kept strictly as `{{RELEASE_TAG}}`, `{{RELEASE_DATE}}`, `{{CLI_VERSION}}`, `{{DEPRECATION_NOTICE_WINDOW}}`, `{{SITE_BASE_URL}}` (`null` in apply index; zero fabricated dates, tags, or SLA windows). |

## 2. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Duplicate / Secondary Side (重複側の扱い) | Resolution Applied in Batch 06 |
| --- | --- | --- | --- |
| Chronological repo change log vs. per-release narrative highlights | `CHANGELOG_en/ja.md` (Batch 06, chronological record) vs. `RELEASE_NOTES_en/ja.md` (`#1375`, Batch 01, release highlights) | Cross-referenced pair | Separated roles clearly and added direct cross-links instead of duplicating release highlight prose. |
| Authoritative Deprecation & EOL Policy vs. operational lifecycle/rollback guides | `DEPRECATION_en/ja.md` (Batch 06, concise policy) | `#1351` (Part 27: Support Lifecycle & EOL) & `#1357` (Part 33: Downgrade & Rollback / Version Pinning) | `DEPRECATION_en/ja.md` defines the binding policy rules; operational upgrade/rollback procedures remain in `#1351` and `#1357`. |
| Feed schema versioning & release mechanics | `VERSIONING_en/ja.md` (Batch 06, versioning contract) | `#1342` (Part 19: Release Checklist / Publishing) & `#1351` (Part 27: Signed Feed & Proofs) | `VERSIONING_en/ja.md` defines SemVer and feed schema rules concisely and references `tools/registry-v1/README.md` without duplicating release checklists. |
| 29 reviewed non-included items | `website-copy-en/ja.md` (`#1378`) | `CHANGELOG_en/ja.md`, `DEPRECATION_en/ja.md` (`#1324`) | Both documents reference `website-copy-en/ja.md` (`#1378`) concisely without duplicating the 29-item list. |
| Emergency security withdrawal & disclosure | `SECURITY.md` / `SECURITY_ja.md` (`#1378`) | `DEPRECATION_en/ja.md` (`#1324`) | `DEPRECATION_en/ja.md` routes security withdrawal handling directly to `SECURITY.md` / `SECURITY_ja.md` (`#1378`). |

## 3. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Document | EN↔JA Bilingual Pair Link | Batch 06 Cross-Links | Batch 01–05 & Docs Hub Links (Verified Filenames) |
| --- | --- | --- | --- |
| `drafts/CHANGELOG_en.md` | `CHANGELOG_ja.md` | `VERSIONING_en.md`, `DEPRECATION_en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `RELEASE_NOTES_en.md` (`#1375`), `CONTRIBUTING.md` (`#1375`), `website-copy-en.md` (`#1378`), `SECURITY.md` (`#1378`), `SUPPORT.md` (`#1378`), `terms-en.md` (`#1385`) |
| `drafts/CHANGELOG_ja.md` | `CHANGELOG_en.md` | `VERSIONING_ja.md`, `DEPRECATION_ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `RELEASE_NOTES_ja.md` (`#1375`), `CONTRIBUTING_ja.md` (`#1375`), `website-copy-ja.md` (`#1378`), `SECURITY_ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`), `terms-ja.md` (`#1385`) |
| `drafts/VERSIONING_en.md` | `VERSIONING_ja.md` | `CHANGELOG_en.md`, `DEPRECATION_en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `RELEASE_NOTES_en.md` (`#1375`), `CONTRIBUTING.md` (`#1375`), `SECURITY.md` (`#1378`), `SUPPORT.md` (`#1378`), `terms-en.md` (`#1385`) |
| `drafts/VERSIONING_ja.md` | `VERSIONING_en.md` | `CHANGELOG_ja.md`, `DEPRECATION_ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `RELEASE_NOTES_ja.md` (`#1375`), `CONTRIBUTING_ja.md` (`#1375`), `SECURITY_ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`), `terms-ja.md` (`#1385`) |
| `drafts/DEPRECATION_en.md` | `DEPRECATION_ja.md` | `CHANGELOG_en.md`, `VERSIONING_en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `RELEASE_NOTES_en.md` (`#1375`), `website-copy-en.md` (`#1378`), `SECURITY.md` (`#1378`), `SUPPORT.md` (`#1378`), `terms-en.md` (`#1385`) |
| `drafts/DEPRECATION_ja.md` | `DEPRECATION_en.md` | `CHANGELOG_ja.md`, `VERSIONING_ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `RELEASE_NOTES_ja.md` (`#1375`), `website-copy-ja.md` (`#1378`), `SECURITY_ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`), `terms-ja.md` (`#1385`) |
