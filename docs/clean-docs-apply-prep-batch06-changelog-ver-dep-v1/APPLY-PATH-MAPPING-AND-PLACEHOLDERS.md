# Clean Apply Prep Batch 06 — Target Path Mapping, Placeholder Inventory & Fact/Dedup Summary

- **Clean Apply Prep Batch**: 06 (`30/68 → 36/68` ready for clean-repo application once placeholders are resolved; actual clean-repo applied count remains `0/68` until applied)
- **Theme Selection Authority**: `required-68-docs-apply-manifest-skeleton.json` **v11** (`#1395`, HEAD `3ae2451128ad770f72b90ff2b28e90897d6137b7`), `theme_index` **16–18** = **Changelog / Versioning Policy / Deprecation & End-of-Life Policy** (all sourced from Pre-Apply Batch 06 `#1386`).
- **Sources**:
  - Pre-Apply Readiness Batch 06: PR `#1386` (`76b651c00118474c642453eeb8d7bccf2e207413`)
  - Required 68-Doc Apply-Manifest v11: PR `#1395` (`3ae2451128ad770f72b90ff2b28e90897d6137b7`)
  - Previous Clean Apply Prep Batches: `#1396` (Batch 01), `#1398` (Batch 02), `#1399` (Batch 03), `#1400` (Batch 04), `#1402` (Batch 05)
- **Clean Repository Baselines (Read-Only Snapshot)**:
  - `pgextwin/build-clean-candidate` (ID `1512723678`, HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`) — **all 6 files apply**
  - `pgextwin/catalog-clean-candidate` (ID `1512723737`, HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) — **all 6 files apply**

## 1. Target Path Mapping Table（適用先パス対応表）

| # | Doc ID | Theme (`theme_index`) | Staged Apply-Ready File (This Pack) | Target Clean Repos | Target Path in Each Clean Repo | Action on Apply | Pre-Apply Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `changelog-en` | Changelog (`16`) | `files/shared-2repo/CHANGELOG.md` | `build-clean-candidate`, `catalog-clean-candidate` | `CHANGELOG.md` | `create_new` | `#1386` (`#1324`) |
| 2 | `changelog-ja` | Changelog (`16`) | `files/shared-2repo/CHANGELOG_ja.md` | `build-clean-candidate`, `catalog-clean-candidate` | `CHANGELOG_ja.md` | `create_new` | `#1386` (`#1324`) |
| 3 | `versioning-en` | Versioning Policy (`17`) | `files/shared-2repo/docs/VERSIONING.md` | `build-clean-candidate`, `catalog-clean-candidate` | `docs/VERSIONING.md` | `create_new` | `#1386` (`#1324`) |
| 4 | `versioning-ja` | Versioning Policy (`17`) | `files/shared-2repo/docs/VERSIONING_ja.md` | `build-clean-candidate`, `catalog-clean-candidate` | `docs/VERSIONING_ja.md` | `create_new` | `#1386` (`#1324`) |
| 5 | `deprecation-en` | Deprecation & EOL Policy (`18`) | `files/shared-2repo/docs/DEPRECATION.md` | `build-clean-candidate`, `catalog-clean-candidate` | `docs/DEPRECATION.md` | `create_new` | `#1386` (`#1324`) |
| 6 | `deprecation-ja` | Deprecation & EOL Policy (`18`) | `files/shared-2repo/docs/DEPRECATION_ja.md` | `build-clean-candidate`, `catalog-clean-candidate` | `docs/DEPRECATION_ja.md` | `create_new` | `#1386` (`#1324`) |

## 2. Undetermined Placeholder Inventory（未確定プレースホルダ一覧）

Zero fabrication policy: every placeholder below remains **未確定（Undetermined / `null` in JSON）** until formal Phase B cutover and release publication.

| Placeholder | Status | Appears In | Populate When |
| --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | Undetermined (`null`) | All 6 files (`changelog-en/ja`, `versioning-en/ja`, `deprecation-en/ja`) | Public website domain/base URL is finalized at Phase B publication |
| `{{RELEASE_TAG}}` | Undetermined (`null`) | `changelog-en`, `changelog-ja` | Formal release tag is cut |
| `{{RELEASE_DATE}}` | Undetermined (`null`) | `changelog-en`, `changelog-ja` | Formal release date is finalized |
| `{{CLI_VERSION}}` | Undetermined (`null`) | `changelog-en`, `changelog-ja`, `versioning-en`, `versioning-ja` | Formal CLI semantic version tag (`cli-v<MAJOR>.<MINOR>.<PATCH>`) is cut |
| `{{DEPRECATION_NOTICE_WINDOW}}` | Undetermined (`null`) | `deprecation-en`, `deprecation-ja` | Advance deprecation notice period is formally approved |

## 3. Fact Verification, Deduplication & Cross-Link Summary（事実照合・重複吸収・相互リンク確認）

- **Fact verification**: Verified against CLI 1.0 contract (`pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`: `pgextwin list`, `download`, `verify`, `--version`, `COMMAND --help`, `pgextwin.catalog.feed/v1`, PG `15`–`19`, `x64`/`x86`, origins `central`/`external`/`standalone`, categories `extensions`/`spatial`/`tools`/`drivers`) and `#1386`.
- **Deduplication boundaries**:
  - `CHANGELOG.md` / `CHANGELOG_ja.md` tracks ongoing repository release history (distinct from single-release launch notes in `docs/releases/release-notes-en.md` / `release-notes-ja.md` from `#1396`).
  - `docs/VERSIONING.md` / `docs/VERSIONING_ja.md` owns semantic versioning and feed schema increment rules.
  - `docs/DEPRECATION.md` / `docs/DEPRECATION_ja.md` owns PostgreSQL EOL, upstream discontinuation (pointing to the 29-item Non-included list in `website-copy`), and emergency withdrawal (pointing to `SECURITY.md` from `#1398`).
- **Sanitization & relative links**: Removed internal staging PR numbers (`#1324`), candidate repo names (`build-clean-candidate`, `catalog-clean-candidate`), internal dev path `tools/registry-v1/README.md`, and Phase B draft banners from all 6 clean files; preserved relative cross-links (`CHANGELOG.md` ⇔ `docs/VERSIONING.md` ⇔ `docs/DEPRECATION.md`) and EN↔JA bilingual pair links.
