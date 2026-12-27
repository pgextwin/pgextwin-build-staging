# Fact-Verification Table, Duplicate Absorption Map & Cross-Link Matrix (Batch 04: Code of Conduct / Issue Templates / Pull Request Template)

## 1. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Field Checked | Source Evidence | Verification Status | Pre-Apply Action Taken |
| --- | --- | --- | --- | --- |
| `code-of-conduct-en`, `code-of-conduct-ja` | Repository scope (`pgextwin/build-clean-candidate` & `pgextwin/catalog-clean-candidate`), expected/unacceptable behavior, security disclosure prohibition | PR `#1321` (`46dcba6561066d221f3047c923b445aad23b63b6`) | **Verified** | Preserved core conduct rules; kept `{{CONDUCT_CONTACT_EMAIL}}` strictly undetermined (`null` in apply index). |
| `issue-templates-en`, `issue-templates-ja` | CLI 1.0 commands (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`), `pgextwin.catalog.feed/v1`, PG majors `15`–`19`, origins (`central`/`external`/`standalone`), 29 Non-included items pre-check | `tools/registry-v1/README.md` (`74edabec2c13`), PR `#1321`, Batch 02 `#1378` (`website-copy-en/ja.md`) | **Verified** | Consolidated Bug Report & Feature/Extension Request templates per language; added `pgextwin --version` and `pgextwin verify DIR --json` diagnostic prompts. |
| `pr-template-en`, `pr-template-ja` | 2-repo scope (`build` / `catalog`), PostgreSQL License + upstream notice verification, PG `15`–`19` smoke tests, CLI `list`/`download`/`verify` tests, zero fabricated URLs/hashes/credentials | PR `#1321` & Batch 01 `#1375` (`CONTRIBUTING`) | **Verified** | Aligned checklist items with Batch 01 `CONTRIBUTING.md` (`#1375`) and `pgextwin.catalog.feed/v1`. |
| All 6 docs | Conduct contact email, CLI release tag, public Website URL & web slugs | Phase B `0/2` (not yet published) | **Undetermined** | Kept strictly as `{{CONDUCT_CONTACT_EMAIL}}`, `{{CLI_RELEASE_TAG}}`, `{{SITE_BASE_URL}}` (`null` in apply index). |

## 2. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Duplicate / Secondary Side (重複側の扱い) | Resolution Applied in Batch 04 |
| --- | --- | --- | --- |
| Diagnostic fields for bug reports (Windows version, PG major/minor, `pgextwin --version`, `pgextwin verify DIR --json`) | `issue-templates-en/ja.md` (Bug Report template) & `SUPPORT.md` (`#1378`) | `troubleshooting-en/ja.md` (`#1380`) | Aligned Bug Report fields with `SUPPORT.md` (`#1378`) and linked to `troubleshooting-en/ja.md` (`#1380`) for self-service checks first. |
| Non-included 29-item pre-check | `website-copy-en/ja.md` (`#1378`) | `issue-templates-en/ja.md` (Feature Request template) | Feature Request keeps a 1-line pre-check checkbox pointing directly to `website-copy-en/ja.md` (`#1378`). |
| Full contribution rules, upstream pinning & license policy | `CONTRIBUTING.md` / `CONTRIBUTING_ja.md` (`#1375`) & `#1340` | `PULL_REQUEST_TEMPLATE_en/ja.md` (`#1321`) | PR Template stays a compact action checklist referencing `CONTRIBUTING.md` (`#1375`) instead of repeating full prose. |
| Security vulnerability disclosure | `SECURITY.md` / `SECURITY_ja.md` (`#1378`) | `CODE_OF_CONDUCT`, `issue-templates`, `PULL_REQUEST_TEMPLATE` | All 6 docs prohibit public vulnerability disclosure and link directly to `SECURITY.md` / `SECURITY_ja.md` (`#1378`). |
| Community governance overview | `#1338` (Roadmap / Governance / Community) | `CODE_OF_CONDUCT` (`#1321`) | Code of Conduct stays focused on participation rules and enforcement reporting. |

## 3. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Document | EN↔JA Bilingual Pair Link | Batch 04 Cross-Links | Batch 01–03 & Docs Hub Links (Verified Filenames) |
| --- | --- | --- | --- |
| `drafts/CODE_OF_CONDUCT.md` | `CODE_OF_CONDUCT_ja.md` | `issue-templates-en.md`, `PULL_REQUEST_TEMPLATE_en.md` | `docs-hub-en.md` (`#1374`), `CONTRIBUTING.md` (`#1375`), `SECURITY.md` (`#1378`), `SUPPORT.md` (`#1378`) |
| `drafts/CODE_OF_CONDUCT_ja.md` | `CODE_OF_CONDUCT.md` | `issue-templates-ja.md`, `PULL_REQUEST_TEMPLATE_ja.md` | `docs-hub-ja.md` (`#1374`), `CONTRIBUTING_ja.md` (`#1375`), `SECURITY_ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`) |
| `drafts/ISSUE_TEMPLATE/issue-templates-en.md` | `issue-templates-ja.md` | `CODE_OF_CONDUCT.md`, `PULL_REQUEST_TEMPLATE_en.md` | `docs-hub-en.md` (`#1374`), `CONTRIBUTING.md` (`#1375`), `website-copy-en.md` (`#1378`), `SECURITY.md` (`#1378`), `SUPPORT.md` (`#1378`), `troubleshooting-en.md` (`#1380`) |
| `drafts/ISSUE_TEMPLATE/issue-templates-ja.md` | `issue-templates-en.md` | `CODE_OF_CONDUCT_ja.md`, `PULL_REQUEST_TEMPLATE_ja.md` | `docs-hub-ja.md` (`#1374`), `CONTRIBUTING_ja.md` (`#1375`), `website-copy-ja.md` (`#1378`), `SECURITY_ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`), `troubleshooting-ja.md` (`#1380`) |
| `drafts/PULL_REQUEST_TEMPLATE_en.md` | `PULL_REQUEST_TEMPLATE_ja.md` | `CODE_OF_CONDUCT.md`, `issue-templates-en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `CONTRIBUTING.md` (`#1375`), `SECURITY.md` (`#1378`) |
| `drafts/PULL_REQUEST_TEMPLATE_ja.md` | `PULL_REQUEST_TEMPLATE_en.md` | `CODE_OF_CONDUCT_ja.md`, `issue-templates-ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `CONTRIBUTING_ja.md` (`#1375`), `SECURITY_ja.md` (`#1378`) |
