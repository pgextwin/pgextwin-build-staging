# Fact-Verification Table, Duplicate Absorption Map & Cross-Link Matrix (Batch 08: Getting Started / Quickstart / CLI Quick Reference)

## 1. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Field Checked | Source Evidence | Verification Status | Pre-Apply Action Taken |
| --- | --- | --- | --- | --- |
| `getting-started-en`, `getting-started-ja` | Non-invasive download/verify boundary, PG majors `15`–`19`, architectures `x64`/`x86`, origins (`central`/`external`/`standalone`/`all`), categories (`extensions`/`spatial`/`tools`/`drivers`), `standalone` filter behavior, `pgextwin.catalog.feed/v1` | PR `#1327` (`437d2f4413e3ecd3e28712e9fae6bb2817bd5744`), `tools/registry-v1/README.md` (`74edabec2c13`) | **Verified** | Added explicit `pgextwin.catalog.feed/v1` and CLI 1.0 command surface; replaced ungrounded `{{*_URL}}` placeholders with verified document filenames and added EN↔JA bilingual links. |
| `quickstart-en`, `quickstart-ja` | 4-step workflow (`--version`, `list --pg 17 --arch x64`, `download NAME --pg 17 --arch x64 --output my_ext_pg17`, `verify my_ext_pg17`), ASCII `--output DIR` & Windows reserved device names, receipt + signed feed proof only on full success, `--json` flag | PR `#1327` (`437d2f4413e3ecd3e28712e9fae6bb2817bd5744`), `tools/registry-v1/README.md` (`74edabec2c13`), Batch 07 `#1387` | **Verified** | Preserved 4-step sequence; added `pgextwin list --help`, `pgextwin.catalog.feed/v1`, explicit reserved device names, and verified cross-links. |
| `cli-quick-reference-en`, `cli-quick-reference-ja` | Exact CLI 1.0 synopsis (`list`, `download NAME`, `download --all`, `verify DIR`, `COMMAND --help`, `--version`), option table, first-run checklist; **UTF-8 mojibake in `#1327` `cli-quick-reference-ja.md`** (`新規の`) | PR `#1327` (`437d2f4413e3ecd3e28712e9fae6bb2817bd5744`), `tools/registry-v1/README.md` (`74edabec2c13`) | **Verified (Defect Fixed)** | Fixed corrupted UTF-8 replacement character (`新規の` → `新規の`); added `pgextwin.catalog.feed/v1` and verified cross-links; replaced `{{INSTALL_GUIDE_URL}}` with `install-en.md` / `install-ja.md`. |
| All 6 docs | CLI release version, CLI download URL, public website base URL & web slugs | Phase B `0/2` (not yet published) | **Undetermined** | Kept `{{CLI_RELEASE_VERSION}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{SITE_BASE_URL}}` strictly undetermined (`null` in apply index; `target_web_slug: null`). |

## 2. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Duplicate / Secondary Side (重複側の扱い) | Resolution Applied in Batch 08 |
| --- | --- | --- | --- |
| Conceptual overview vs. hands-on 4-step run vs. compact syntax card | `getting-started-en/ja.md` (overview), `quickstart-en/ja.md` (4-step tutorial), `cli-quick-reference-en/ja.md` (synopsis + checklist) | Mutually cross-linked Batch 08 triad | Kept each document focused on its distinct onboarding role without duplicating full prose across all three. |
| Detailed single/bulk download rules & directory verification failure recovery | `download-en/ja.md` & `verify-en/ja.md` (`#1387`, Batch 07) | Batch 08 onboarding docs (`#1327`) | Batch 08 keeps concise first-run essentials and links directly to `download-en/ja.md` and `verify-en/ja.md` (`#1387`). |
| Manual installation, FAQ, and troubleshooting | `install-en/ja.md`, `faq-en/ja.md`, `troubleshooting-en/ja.md` (`#1380`, Batch 03) | Batch 08 onboarding docs (`#1327`) | Replaced ungrounded URL tokens with verified filenames pointing directly to Batch 03 docs (`#1380`). |
| PowerShell / CI-CD automation pipelines & exhaustive CLI reference | `#1350` (Part 26: PowerShell / CI-CD / Multi-Version) & upcoming Batch 11 (`#1331`, `cli-reference`) | `cli-quick-reference-en/ja.md` (`#1327`) | `cli-quick-reference-en/ja.md` remains a 1-page quick synopsis and checklist, leaving full flag/schema details to `#1331` and CI pipelines to `#1350`. |

## 3. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Document | EN↔JA Bilingual Pair Link | Batch 08 Cross-Links | Batch 01–07 & Docs Hub Links (Verified Filenames) |
| --- | --- | --- | --- |
| `drafts/website/getting-started-en.md` | `getting-started-ja.md` | `quickstart-en.md`, `cli-quick-reference-en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `download-en.md` (`#1387`), `verify-en.md` (`#1387`), `install-en.md` (`#1380`), `upgrade-uninstall-en.md` (`#1387`), `faq-en.md` (`#1380`), `troubleshooting-en.md` (`#1380`) |
| `drafts/website/getting-started-ja.md` | `getting-started-en.md` | `quickstart-ja.md`, `cli-quick-reference-ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `download-ja.md` (`#1387`), `verify-ja.md` (`#1387`), `install-ja.md` (`#1380`), `upgrade-uninstall-ja.md` (`#1387`), `faq-ja.md` (`#1380`), `troubleshooting-ja.md` (`#1380`) |
| `drafts/website/quickstart-en.md` | `quickstart-ja.md` | `getting-started-en.md`, `cli-quick-reference-en.md` | `docs-hub-en.md` (`#1374`), `download-en.md` (`#1387`), `verify-en.md` (`#1387`), `install-en.md` (`#1380`), `faq-en.md` (`#1380`), `troubleshooting-en.md` (`#1380`) |
| `drafts/website/quickstart-ja.md` | `quickstart-en.md` | `getting-started-ja.md`, `cli-quick-reference-ja.md` | `docs-hub-ja.md` (`#1374`), `download-ja.md` (`#1387`), `verify-ja.md` (`#1387`), `install-ja.md` (`#1380`), `faq-ja.md` (`#1380`), `troubleshooting-ja.md` (`#1380`) |
| `drafts/website/cli-quick-reference-en.md` | `cli-quick-reference-ja.md` | `getting-started-en.md`, `quickstart-en.md` | `docs-hub-en.md` (`#1374`), `download-en.md` (`#1387`), `verify-en.md` (`#1387`), `install-en.md` (`#1380`), `upgrade-uninstall-en.md` (`#1387`), `VERSIONING_en.md` (`#1386`) |
| `drafts/website/cli-quick-reference-ja.md` | `cli-quick-reference-en.md` | `getting-started-ja.md`, `quickstart-ja.md` | `docs-hub-ja.md` (`#1374`), `download-ja.md` (`#1387`), `verify-ja.md` (`#1387`), `install-ja.md` (`#1380`), `upgrade-uninstall-ja.md` (`#1387`), `VERSIONING_ja.md` (`#1386`) |
