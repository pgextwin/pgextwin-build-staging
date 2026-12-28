# Published Site & README Live Check — Fix Candidates (EN/JA)

- Checked at: `2026-12-28` (anonymous read-only HTTP verification)
- Scope verified: **49 pages** (3 GitHub Pages entry pages + 42 live `site/{en,ja}/docs/*.md` pages + 4 repository READMEs) and **101 unique OK links** (57 top-level/README links + 44 sibling doc links, all HTTP `200`)
- Stale wording check (`noindex`, `private preview`, `clean-candidate`, `pgextwin-build-staging`, `build-dev`, `catalog-dev`, `TBD`, `G-XXXXXXXX`, `mailto:`): **0 hits across all 49 pages**

## Verified Findings & Fix Candidates

1. **Broken relative links escaping GitHub Pages root (`../../../` → HTTP 404 / wrong root)** — **56 occurrences across 26 files** (`site/en/docs/*.md` 13 files, `site/ja/docs/*.md` 13 files)
   - Because GitHub Pages serves `site/` at `https://pgextwin.github.io/catalog/`, links such as `../../../CHANGELOG.md`, `../../../docs/VERSIONING.md`, `../../../docs/DEPRECATION.md`, `../../../CODE_OF_CONDUCT.md`, and `../../../README_ja.md` resolve to `https://pgextwin.github.io/...` (9 of 10 return HTTP `404`; `../../../README.md` resolves to `https://pgextwin.github.io/README.md` instead of `pgextwin/catalog`).
   - **Direct-apply input**: `site-docs-relative-link-replacements.json` (10 verified HTTP `200` `https://github.com/pgextwin/catalog/blob/main/...` target mappings across all 26 affected files).

2. **`pgextwin/catalog` `README.md` & `README_ja.md` structure and EN/JA symmetry**
   - `README.md`: `## Local checks` is currently an empty heading immediately above `## Non-included`, while its body (`Run python3 tools/registry-v1/test_contract.py ...`) appears orphaned after the included extension list.
   - `README_ja.md`: Missing overview intro, `CLI 仕様` (`tools/registry-v1/README.md`) link, `## ローカル確認`, and `## ライセンス` (`LICENSE` / `THIRD-PARTY-NOTICES.md`) sections; `[English](README.md)` is placed at the bottom instead of the top.
   - **Direct-apply input**: `catalog-readme-sections-en-ja.md` (header/footer blocks preserving the generated Non-included / Included lists unchanged).

3. **`pgextwin/build` `README.md` & `README_ja.md` clickable links**
   - `SECURITY.md`, `SUPPORT.md` (EN) and `SECURITY_ja.md`, `SUPPORT_ja.md` (JA) exist (all HTTP `200`) but are rendered in plain backticks instead of clickable Markdown links; Docs Hub, Quickstart, and CLI Reference URLs are also wrapped in backticks.
   - **Direct-apply input**: `build-readme-en.md` and `build-readme-ja.md`.

## Pending External Dependencies (No Fabrication)

- **`privacy.md` (12 occurrences across 8 files: `site/{en,ja}/docs/{index,troubleshooting,terms,accessibility}.md`)**: Currently HTTP `404` because Wave B (`privacy-en` / `privacy-ja`, draft PR `#1674`) awaits GA4 measurement ID issuance. Do not fabricate a GA4 ID; resolves automatically when Wave B is applied.
- **`{{CLI_SHA256}}` (2 occurrences: `site/{en,ja}/docs/install.md`)**: Intentional placeholder awaiting CLI 1.0 release artifact publication (aligned with draft PR `#1678`).
