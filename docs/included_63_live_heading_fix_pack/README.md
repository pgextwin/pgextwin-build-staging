# Published Catalog Site — Included 63 Extensions (EN/JA) Verification & Heading Fix Pack

- **Checked Date**: `2026-12-28` (JST)
- **Non-Duplication Scope**: Excludes defects already handled in `#1681`, `#1686`, and `#1688`.
- **Site Structure Confirmed**: `pgextwin/catalog` `site/` contains 52 files total and has no individual per-extension HTML pages; all **63 included central extensions (296 PostgreSQL 15–19 slots)** are published on `https://pgextwin.github.io/catalog/en/` and `https://pgextwin.github.io/catalog/ja/` (mirrored in `pgextwin/catalog` `README.md` / `README_ja.md`).
- **Live Verification Summary**:
  - **Included extensions verified**: **63/63**（**296/296** PG 15–19 スロット、EN/JA 完全一致 **63/63**、公開署名フィード `pgextwin.catalog.feed/v1` の central 63拡張・296枠と全件一致。表記差はサイト小文字SQL名 `hypopg`/`pgaudit`/`pgtap` とフィード表示名 `HypoPG`/`pgAudit`/`pgTAP` の大文字小文字のみ）
  - **Checked pages / data files**: **6**（`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`, `site/data/central-preview.json`, `site/data/official-watch.json` — すべて HTTP `200`）
  - **Links checked**: 公式配布物確認対象 5件（`timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`）の一意公式リンク **4/4件 HTTP `200`**（リンク切れ **0件**、EN/JA 5/5 一致）
  - **Defects found (direct-apply ready, non-conflicting with `#1686` / `#1688`)**: **4件**
    - `INC63-01` (`site/en/index.html`): `## Central candidates` → `## Central extensions`
    - `INC63-02` (`site/ja/index.html`): `## 中央ビルド候補` → `## 中央ビルド収録拡張`
    - `INC63-03` (`README.md`): `## Central candidates` → `## Central extensions`
    - `INC63-04` (`README_ja.md`): `## 中央ビルド候補` → `## 中央ビルド収録拡張`
  - **Metadata Note (non-copy, left for code-owner review)**: `site/data/central-preview.json` retains `"releaseEligible": false`; not modified in this copy pack to avoid breaking any catalog repository contract test.

## Files
- `included-63-stale-heading-4-hunks-direct-apply.json` — 4 exact 1-to-1 `(target_repo, file_path, before_string, after_string, evidence_url)` hunks.
- `test_included_63_live_heading_fix_pack.py` — Automated schema, count, and leak-prevention tests.
