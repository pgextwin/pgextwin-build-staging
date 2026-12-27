# Fact Verification & Deduplication Matrix — Pre-Apply Batch 12 (Final: Docs Hub EN/JA, 66/68 → 68/68)

- **Batch**: 12 (Final required pre-apply batch; `theme_index` 34)
- **Source PR**: `#1374` (`rehearsal/clean-website-docs-hub-pack-v1`, HEAD `e2f1d7da22618a20b4da6650cb3e11647f25ea12`)
- **CLI Contract Authority**: `pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`
- **Previous Pre-Apply Batches Absorbed**: `#1375` (Batch 01), `#1378` (Batch 02), `#1380` (Batch 03), `#1382` (Batch 04), `#1385` (Batch 05), `#1386` (Batch 06), `#1387` (Batch 07), `#1389` (Batch 08), `#1391` (Batch 09), `#1392` (Batch 10), `#1393` (Batch 11)
- **Progress**: Required 68 documents `66/68 → 68/68` (`ready: 68`, `pending: 0`)

## 1. Fact Verification Table

| Doc ID | Claim / Item | Verification Evidence | Status | Resolution in Batch 12 |
| --- | --- | --- | --- | --- |
| `docs-hub-en` / `docs-hub-ja` | CLI 1.0 commands (`list`, `download`, `verify`, `--version`, `COMMAND --help`), feed format `pgextwin.catalog.feed/v1`, origins (`central`, `external`, `standalone`, `all`), categories (`extensions`, `spatial`, `tools`, `drivers`), PG majors `15`–`19`, arch `x64`/`x86` | Verified verbatim against `pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13` | Verified | Preserved verbatim; added explicit `--all` requirement (`--origin` + `--arch`) and cross-links to `cli-reference` and `cli-quick-reference` |
| `docs-hub-en` / `docs-hub-ja` | Non-invasive design (stages into brand-new `--output DIR` only; no PostgreSQL/service/Registry mutation; no external config files or custom `PGEXTWIN_*` env vars; no `install`/`upgrade`/`uninstall` subcommands) | Verified against CLI 1.0 contract and Batches 03, 07, 08, 09, 11 (`#1380`, `#1387`, `#1389`, `#1391`, `#1393`) | Verified | Kept explicit in Section 1; verified zero forbidden CLI tokens via unit test |
| `docs-hub-en` / `docs-hub-ja` | Complete 34-theme (68-document) inventory and draft PR numbers (`#1312`, `#1317`, `#1319`, `#1321`, `#1322`, `#1324`, `#1326`, `#1327`, `#1328`, `#1329`, `#1331`, `#1374`) | Cross-checked against `required-68-docs-apply-manifest-skeleton.json` v10 (`#1393`) and `#1374` | Verified | Added Pre-Apply PR column (`#1375`, `#1378`, `#1380`, `#1382`, `#1385`, `#1386`, `#1387`, `#1389`, `#1391`, `#1392`, `#1393`, `Batch 12`) to every row of all 34 themes |
| `docs-hub-en` / `docs-hub-ja` | UTF-8 encoding cleanliness | Checked `#1374` source files for U+FFFD (`\ufffd`) | Verified | Zero U+FFFD defects in source; enforced via automated UTF-8 unit test |
| `docs-hub-en` / `docs-hub-ja` | Publication URL (`{{SITE_BASE_URL}}`), CLI release tag (`{{CLI_RELEASE_TAG}}`), review date (`{{REVIEW_DATE}}`), target web slugs | Not finalized prior to Phase B publication | Undetermined (`null` / placeholder) | Kept as `{{UPPER_SNAKE_CASE}}` in Markdown and `null` in JSON; zero fabricated URLs, emails, tags, or dates |

## 2. Deduplication & Canonical Ownership Boundaries

| Overlapping Topic | Candidate / Companion Sources | Canonical Owner | Handling in Batch 12 |
| --- | --- | --- | --- |
| Project overview & repository entry | `README.md` / `README_ja.md` (`#1375`), `website-copy` (`#1378`) | Repository README for repo-level onboarding; Website Copy for marketing landing page; **Docs Hub** for 34-theme documentation navigation | Docs Hub keeps a 2-paragraph orientation and links out to `README.md` / `website-copy` without duplicating marketing copy or repo build instructions |
| CLI command synopsis & flags | `cli-quick-reference` (`#1389`), `cli-reference` (`#1393`), `getting-started` (`#1389`) | `cli-reference` (full syntax) & `cli-quick-reference` (cheat sheet) | Docs Hub retains only a 5-line orientation block and delegates full flags and options to `cli-reference` and `cli-quick-reference` |
| Extended operational guides (Parts 12–48) | Companion packs `#1332`–`#1373` | Separate extended operational companion packs (outside the 68-document required denominator) | Mentioned in a single scope-separated note in Section 6 so the 34-theme / 68-document required denominator stays strictly isolated |
| 68-document apply manifest | Skeletons v1–v10 (`#1378`–`#1393`) | `required-68-docs-apply-manifest-skeleton.json` **v11** (this pack) | Supersedes v10 (`#1393`), marks Batch 11 (`#1393`) completed and Batch 12 (`docs-hub`) ready, reaching `68/68` ready / `0` pending |
