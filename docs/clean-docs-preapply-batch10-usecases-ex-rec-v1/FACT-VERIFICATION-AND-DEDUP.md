# Fact-Verification Table, Duplicate Absorption Map & Cross-Link Matrix (Batch 10: Use Cases / Examples / Recipes)

## 1. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Field Checked | Source Evidence | Verification Status | Pre-Apply Action Taken |
| --- | --- | --- | --- | --- |
| `use-cases-en`, `use-cases-ja` | 4 operational scenarios (offline/air-gapped staging, CI/CD `--json` pre-verification, multi-version PG `15`–`19` fleet preparation, `standalone` tool acquisition), non-invasive boundary | PR `#1329` (`e2af00dd6d25fa06ab5f41ce389016d8e4ae238b`), `tools/registry-v1/README.md` (`74edabec2c13`) | **Verified** | Cited `pgextwin.catalog.feed/v1` and full verified CLI 1.0 surface; replaced ungrounded `{{INSTALL_GUIDE_URL}}` / `{{WEBSITE_EXAMPLES_*_URL}}` / `{{WEBSITE_RECIPES_*_URL}}` placeholders with verified filenames and added EN↔JA bilingual links. |
| `examples-en`, `examples-ja` | 6 concrete CLI 1.0 command examples (`list --category spatial --pg 17 --arch x64`, `list --origin central --pg 17 --arch x64 --json`, `download NAME --pg 17 --arch x64 --output ...`, `download --all --origin central --pg 17 --arch x64 --category extensions --output ...`, `standalone` list/download, `verify` human & `--json`) | PR `#1329` (`e2af00dd6d25fa06ab5f41ce389016d8e4ae238b`), `tools/registry-v1/README.md` (`74edabec2c13`) | **Verified** | Verified all flags against CLI 1.0 contract; added `pgextwin.catalog.feed/v1`, `--version` / `COMMAND --help` note, and verified cross-links. |
| `recipes-en`, `recipes-ja` | 4 repeatable end-to-end recipes (air-gapped bundle, PG `15`–`19` major-upgrade pre-staging, PowerShell `$LASTEXITCODE` verification gate in CI, safe recovery from interrupted download) | PR `#1329` (`e2af00dd6d25fa06ab5f41ce389016d8e4ae238b`), Batch 03 `#1380`, Batch 07 `#1387` | **Verified** | Added explicit `pgextwin.catalog.feed/v1` and Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`); replaced ungrounded URL tokens with verified filenames. |
| All 6 docs | CLI release version, public website base URL & web slugs | Phase B `0/2` (not yet published) | **Undetermined** | Kept `{{CLI_RELEASE_VERSION}}` and `{{SITE_BASE_URL}}` strictly undetermined (`null` in apply index; `target_web_slug: null`). |

## 2. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Duplicate / Secondary Side (重複側の扱い) | Resolution Applied in Batch 10 |
| --- | --- | --- | --- |
| Scenario overview vs. standalone snippets vs. multi-step recipes | `use-cases-en/ja.md` (scenarios), `examples-en/ja.md` (snippets), `recipes-en/ja.md` (end-to-end workflows) | Mutually cross-linked Batch 10 triad | Kept each document scoped to its distinct practical layer without duplicating prose across all three. |
| Deep air-gapped, proxy/network & supply-chain audit guides | `recipes-en/ja.md` (Batch 10 concise air-gapped bundle recipe) | `#1346` (Part 22: Offline & Air-Gapped / Proxy / Supply-Chain & Audit) & `#1356` (Part 32: Bulk Mirroring) | `recipes-en/ja.md` stays concise on the core transfer bundle workflow; enterprise proxy/mirroring deep dives remain in `#1346` / `#1356`. |
| Deep PowerShell / CI-CD / Multi-Version PG & JSON automation | `recipes-en/ja.md` & `examples-en/ja.md` (Batch 10 starter CI gate & JSON examples) | `#1350` (Part 26: PowerShell / CI-CD / Multi-Version), `#1369` (Part 45: Catalog JSON Automation), upcoming Batch 11 (`#1331`, `api-json-automation`) | Batch 10 provides compact copyable patterns; full JSON schemas and multi-stage CI pipelines stay in `#1331`, `#1350`, and `#1369`. |
| Core download / verify / install / upgrade procedures | Batches 03 & 07 (`#1380`, `#1387`) | Batch 10 practical triad (`#1329`) | Batch 10 links directly to `download-en/ja.md`, `verify-en/ja.md`, `install-en/ja.md`, `upgrade-uninstall-en/ja.md`, and `troubleshooting-en/ja.md`. |

## 3. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Document | EN↔JA Bilingual Pair Link | Batch 10 Cross-Links | Batch 01–09 & Docs Hub Links (Verified Filenames) |
| --- | --- | --- | --- |
| `drafts/website/use-cases-en.md` | `use-cases-ja.md` | `examples-en.md`, `recipes-en.md` | `docs-hub-en.md` (`#1374`), `getting-started-en.md` (`#1389`), `download-en.md` (`#1387`), `verify-en.md` (`#1387`), `install-en.md` (`#1380`), `upgrade-uninstall-en.md` (`#1387`), `architecture-overview-en.md` (`#1391`) |
| `drafts/website/use-cases-ja.md` | `use-cases-en.md` | `examples-ja.md`, `recipes-ja.md` | `docs-hub-ja.md` (`#1374`), `getting-started-ja.md` (`#1389`), `download-ja.md` (`#1387`), `verify-ja.md` (`#1387`), `install-ja.md` (`#1380`), `upgrade-uninstall-ja.md` (`#1387`), `architecture-overview-ja.md` (`#1391`) |
| `drafts/website/examples-en.md` | `examples-ja.md` | `use-cases-en.md`, `recipes-en.md` | `docs-hub-en.md` (`#1374`), `download-en.md` (`#1387`), `verify-en.md` (`#1387`), `cli-quick-reference-en.md` (`#1389`), `quickstart-en.md` (`#1389`) |
| `drafts/website/examples-ja.md` | `examples-en.md` | `use-cases-ja.md`, `recipes-ja.md` | `docs-hub-ja.md` (`#1374`), `download-ja.md` (`#1387`), `verify-ja.md` (`#1387`), `cli-quick-reference-ja.md` (`#1389`), `quickstart-ja.md` (`#1389`) |
| `drafts/website/recipes-en.md` | `recipes-ja.md` | `use-cases-en.md`, `examples-en.md` | `docs-hub-en.md` (`#1374`), `download-en.md` (`#1387`), `verify-en.md` (`#1387`), `install-en.md` (`#1380`), `upgrade-uninstall-en.md` (`#1387`), `troubleshooting-en.md` (`#1380`) |
| `drafts/website/recipes-ja.md` | `recipes-en.md` | `use-cases-ja.md`, `examples-ja.md` | `docs-hub-ja.md` (`#1374`), `download-ja.md` (`#1387`), `verify-ja.md` (`#1387`), `install-ja.md` (`#1380`), `upgrade-uninstall-ja.md` (`#1387`), `troubleshooting-ja.md` (`#1380`) |
