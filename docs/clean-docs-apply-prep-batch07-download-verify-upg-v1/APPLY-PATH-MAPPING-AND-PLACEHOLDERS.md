# Apply Path Mapping, Undetermined Placeholders, Fact-Verification & Cross-Link Matrix (Clean Apply Prep Batch 07: Download / Verify / Upgrade & Uninstall)

## 1. Target Clean Repository & Path Mapping（適用先パス対応表）

All 6 documents (`theme_index` 19–21, EN/JA) target `pgextwin/catalog-clean-candidate` under `site/{en,ja}/docs/`, matching the website documentation directory convention established in Clean Apply Prep Batches 03 (`#1399`) and 05 (`#1402`).

| Theme Index | Theme ID | Doc ID | Language | Staged Clean File (This Pack) | Target Clean Repository | Target Apply Path | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 19 | `download` | `download-en` | `en` | `files/catalog-clean-candidate/site/en/docs/download.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/download.md` | Create |
| 19 | `download` | `download-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/download.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/download.md` | Create |
| 20 | `verify` | `verify-en` | `en` | `files/catalog-clean-candidate/site/en/docs/verify.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/verify.md` | Create |
| 20 | `verify` | `verify-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/verify.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/verify.md` | Create |
| 21 | `upgrade-uninstall` | `upgrade-uninstall-en` | `en` | `files/catalog-clean-candidate/site/en/docs/upgrade-uninstall.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/upgrade-uninstall.md` | Create |
| 21 | `upgrade-uninstall` | `upgrade-uninstall-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/upgrade-uninstall.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/upgrade-uninstall.md` | Create |

## 2. Undetermined Placeholders Inventory（未確定プレースホルダ一覧）

Zero values are fabricated. All 3 placeholders remain strictly undetermined (`null` in `clean-apply-prep-batch07-manifest.json`) until Phase B publication, and clean-repo application MUST NOT occur until resolved.

| Placeholder Token | JSON Value | Status | Used In | Resolution Gate |
| --- | --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | `null` | `undetermined` | All 6 docs (`download-en/ja`, `verify-en/ja`, `upgrade-uninstall-en/ja`) | Phase B public website URL confirmation |
| `{{CLI_RELEASE_VERSION}}` | `null` | `undetermined` | `download-en`, `download-ja` | Phase B first public CLI release tag |
| `{{CLI_RELEASE_DOWNLOAD_URL}}` | `null` | `undetermined` | `download-en`, `download-ja` | Phase B official CLI binary download URL |

## 3. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Contract Verified | Source Evidence | Status | Clean-Prep Sanitization Applied |
| --- | --- | --- | --- | --- |
| `download-en`, `download-ja` | CLI 1.0 commands (`pgextwin list`, `pgextwin download`, `pgextwin --version`, `pgextwin download --help`), `--origin` (`central`/`external`/`standalone`/`all`), `--category` (`extensions`/`spatial`/`tools`/`drivers`), `--pg` (`15`–`19`), `--arch` (`x64`/`x86`), `standalone` included only without numeric `--pg`, `--output DIR` brand-new ASCII name & Windows reserved names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`), receipt + signed `pgextwin.catalog.feed/v1` proof written only on full success | Pre-Apply Batch 07 (`#1387`, `977beb653f64a97f7f4f5be81b2666272d257f65`), Apply-Manifest v11 (`#1395`), CLI 1.0 contract (`pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`) | **Verified** | Stripped staging PR refs (`#1326`, `#1387`), draft banners, and Phase B status line; converted doc links to clean `site/{en,ja}/docs/` relative paths. |
| `verify-en`, `verify-ja` | Read-only local verification (`pgextwin verify DIR [--json]`), validates entire directory with no architecture filter, validates signed `pgextwin.catalog.feed/v1` proof + receipt + SHA-256 original file bytes; UTF-8 mojibake from `#1326` already fixed in `#1387` (`配置しない** でください`) | Pre-Apply Batch 07 (`#1387`), CLI 1.0 contract (`74edabec2c13`) | **Verified** | Stripped staging PR refs and draft banners; verified clean UTF-8; aligned cross-links to `site/{en,ja}/docs/`. |
| `upgrade-uninstall-en`, `upgrade-uninstall-ja` | Non-invasive CLI boundary (no automated install/upgrade/uninstall), manual DLL/`.control`/`.sql` replacement, `ALTER EXTENSION ... UPDATE`, PG `15`–`19` major upgrade workflow, `DROP EXTENSION`, `shared_preload_libraries` cleanup; UTF-8 mojibake from `#1326` already fixed in `#1387` (`ファイルを`) | Pre-Apply Batch 07 (`#1387`), Batch 03 (`#1399`), Batch 06 (`#1403`) | **Verified** | Stripped staging PR refs and draft banners; linked `../../../docs/VERSIONING{,_ja}.md` and `../../../docs/DEPRECATION{,_ja}.md`. |

## 4. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Secondary / Absorbed Scope | Clean-Repo Boundary |
| --- | --- | --- | --- |
| Initial manual deployment vs. upgrade/removal | `site/{en,ja}/docs/install.md` (Batch 03 `#1399`) vs. `site/{en,ja}/docs/upgrade-uninstall.md` (Batch 07) | Cross-linked pair | Initial deployment stays in `install.md`; upgrade & removal stay in `upgrade-uninstall.md`. |
| Verification failure recovery vs. full troubleshooting | `site/{en,ja}/docs/troubleshooting.md` & `faq.md` (Batch 03 `#1399`) | `verify.md` | `verify.md` states immediate safe recovery (do not deploy; re-download into `NEW_DIR`) and links to `troubleshooting.md`. |
| PG 15–19 support & deprecation rules | `docs/VERSIONING{,_ja}.md` & `docs/DEPRECATION{,_ja}.md` (Batch 06 `#1403`) | `upgrade-uninstall.md` | `upgrade-uninstall.md` summarizes major-version migration workflow and links to `VERSIONING` / `DEPRECATION`. |

## 5. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Staged File | EN↔JA Bilingual Pair Link | Batch 07 Sibling Links | Prior Batch Clean Relative Links |
| --- | --- | --- | --- |
| `site/en/docs/download.md` | `../../ja/docs/download.md` | `verify.md`, `upgrade-uninstall.md` | `install.md`, `faq.md`, `troubleshooting.md`, `terms.md`, `../../../docs/VERSIONING.md` |
| `site/ja/docs/download.md` | `../../en/docs/download.md` | `verify.md`, `upgrade-uninstall.md` | `install.md`, `faq.md`, `troubleshooting.md`, `terms.md`, `../../../docs/VERSIONING_ja.md` |
| `site/en/docs/verify.md` | `../../ja/docs/verify.md` | `download.md`, `upgrade-uninstall.md` | `install.md`, `faq.md`, `troubleshooting.md`, `terms.md` (+ Security Policy `SECURITY.md` note) |
| `site/ja/docs/verify.md` | `../../en/docs/verify.md` | `download.md`, `upgrade-uninstall.md` | `install.md`, `faq.md`, `troubleshooting.md`, `terms.md` (+ セキュリティポリシー `SECURITY_ja.md` note) |
| `site/en/docs/upgrade-uninstall.md` | `../../ja/docs/upgrade-uninstall.md` | `download.md`, `verify.md` | `install.md`, `faq.md`, `troubleshooting.md`, `terms.md`, `../../../docs/VERSIONING.md`, `../../../docs/DEPRECATION.md` |
| `site/ja/docs/upgrade-uninstall.md` | `../../en/docs/upgrade-uninstall.md` | `download.md`, `verify.md` | `install.md`, `faq.md`, `troubleshooting.md`, `terms.md`, `../../../docs/VERSIONING_ja.md`, `../../../docs/DEPRECATION_ja.md` |
