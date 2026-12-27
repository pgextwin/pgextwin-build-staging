# 非収録 未表示21件 clean catalog 適用ドラフト束（`0/21 → 21/21`・実表示 `8/29` 維持）

**ステータス: 切替適用ドラフト束 `0/21 → 21/21`件完了（`pgextwin/pgextwin-build-staging` ドラフトPR）。実表示は Phase B 切替後のため `8/29`件維持。マージ・公開化・改名・削除・正式収録・署名・dispatch・上流送信・外部登録・私的マスタ転記は一切なし。**

## 1. `catalog-clean-candidate` 現行構造の実測結果と staging 配置理由

`pgextwin/catalog-clean-candidate`（private, `main` HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）を読み取り専用で実測した結果、以下の構造的理由により直接PRを無理に作らず、本 staging 適用ドラフト束（適用先パス一覧・preimage照合・機械検査付き）として整備しました：

- catalog-clean-candidate@0d3ccb8b currently has only a private-preview site skeleton (site/en/index.html and site/ja/index.html carry <meta name='robots' content='noindex'> and plain Markdown bullet previews, with no scripts/build_pages.py and no public HTML <table> renderer).
- catalog-clean-candidate:site/data/not-included.json (sha256 9e39d0033bba...) already holds the canonical 29-item seed; forcing #1412's HTML <tr> rows onto the current preview skeleton would create a structural mismatch.
- #1412 also records 5 pending owner-review wording items (e.g., plpgsql_sec JA wording) that should be confirmed before public page cutover.
- Therefore, per instructions, this bundle stages the verified apply-path list, live preimage hashes, 21-item EN/JA apply table, and mechanical verification tests on pgextwin-build-staging without mutating catalog-clean-candidate.

### 適用先パス一覧および live preimage 照合結果（`catalog-clean-candidate@0d3ccb8b`）

| 適用先パス | 役割 | Git Blob SHA | SHA-256 | 行数 | 構造判定 |
|---|---|---|---|---:|---|
| `site/data/not-included.json` | `canonical_data_seed` | `a4d0cb83b164` | `9e39d0033bba` | 381 | Already contains all 29 items (8 displayed + 21 remaining); preimage SHA-256 verified identical to #1412 canonicalSeedSha256 |
| `site/en/index.html` | `en_public_page_target` | `0c74bbb33480` | `1b1f03e39356` | 108 | Currently private-preview skeleton (<meta name='robots' content='noindex'>, Markdown bullet preview without HTML <table> or build_pages.py); cannot receive #1412 HTML <tr> rows directly until public page renderer/template is applied |
| `site/ja/index.html` | `ja_public_page_target` | `f0cd3e6f4999` | `6a15ffa1a160` | 108 | Currently private-preview skeleton (<meta name='robots' content='noindex'>, Markdown bullet preview without HTML <table> or build_pages.py); cannot receive #1412 HTML <tr> rows directly until public page renderer/template is applied |
| `README.md` | `en_repo_readme_target` | `e27f05c2cefb` | `e3eaa8d8c340` | 121 | Currently private-preview README; 4-surface cutover parity (#1412) applies alongside Phase B public cutover |
| `README_ja.md` | `ja_repo_readme_target` | `c7254db50bec` | `0b8907feb761` | 109 | Currently private-preview Japanese README ('# pgextwin · 非公開プレビュー'); 4-surface cutover parity (#1412) applies alongside Phase B public cutover |

## 2. `pg_stat_kcache` および既存8件・Official Watch 5件との非重複

- **`pg_stat_kcache`**: 確定済み正本範囲に従い、非収録29件および本未表示21件には含めない（`includedInRemaining21: false`）。
- **既存表示8件（非重複）**: `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `pgagent`, `edb_language_pack`, `asp_bluefin`, `postgresql_minor_updates`, `edb_commercial_tools`
- **別枠 Official Watch 5件（非重複）**: `timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`

## 3. 未表示21件 × EN/JA 適用一覧（`#1412` 照合済み・公開可能項目のみ）

| # | ID | 表示名 (EN / JA) | 最終確認日 | 公式リンク | 適用面 |
|---:|---|---|---|---|---|
| 1 | `semver` | semver | `2026-12-21` | https://github.com/theory/pg-semver | EN/JA 4面 (`#1412`) |
| 2 | `pg_uuidv7` | pg_uuidv7 | `2026-12-21` | https://github.com/fboulnois/pg_uuidv7 | EN/JA 4面 (`#1412`) |
| 3 | `hll` | postgresql-hll | `2026-12-21` | https://github.com/citusdata/postgresql-hll | EN/JA 4面 (`#1412`) |
| 4 | `pg_jsonschema` | pg_jsonschema | `2026-12-21` | https://github.com/supabase/pg_jsonschema | EN/JA 4面 (`#1412`) |
| 5 | `periods` | periods | `2026-12-21` | https://github.com/xocolatl/periods | EN/JA 4面 (`#1412`) |
| 6 | `sqlite_fdw` | sqlite_fdw | `2026-12-21` | https://github.com/pgspider/sqlite_fdw | EN/JA 4面 (`#1412`) |
| 7 | `icu_ext` | icu_ext | `2026-12-21` | https://github.com/dverite/icu_ext | EN/JA 4面 (`#1412`) |
| 8 | `pg_hashids` | pg_hashids | `2026-12-21` | https://github.com/iCyberon/pg_hashids | EN/JA 4面 (`#1412`) |
| 9 | `sslutils` | sslutils | `2026-12-21` | https://github.com/EnterpriseDB/sslutils | EN/JA 4面 (`#1412`) |
| 10 | `file_textarray_fdw` | file_textarray_fdw | `2026-12-21` | https://github.com/adunstan/file_text_array_fdw | EN/JA 4面 (`#1412`) |
| 11 | `pldotnet` | PL/.NET | `2026-12-21` | https://github.com/Brick-Abode/pldotnet | EN/JA 4面 (`#1412`) |
| 12 | `timescaledb_toolkit` | TimescaleDB Toolkit | `2026-12-21` | https://github.com/timescale/timescaledb-toolkit | EN/JA 4面 (`#1412`) |
| 13 | `plpgsql_sec` | plpgsql_sec | `2026-12-21` | https://www.cybertec-postgresql.com/en/products/plpgsql_sec-encrypt-source-code/ | EN/JA 4面 (`#1412`) |
| 14 | `pg_statsinfo` | pg_statsinfo / pg_statsinfo（NTT） | `2026-12-21` | https://github.com/ossc-db/pg_statsinfo | EN/JA 4面 (`#1412`) |
| 15 | `documentdb` | DocumentDB | `2026-12-21` | https://github.com/documentdb/documentdb | EN/JA 4面 (`#1412`) |
| 16 | `citus` | Citus / Citus（Microsoft） | `2026-12-21` | https://github.com/citusdata/citus | EN/JA 4面 (`#1412`) |
| 17 | `pg_similarity` | pg_similarity | `2026-12-21` | https://github.com/eulerto/pg_similarity | EN/JA 4面 (`#1412`) |
| 18 | `pg_mooncake` | pg_mooncake | `2026-12-21` | https://github.com/Mooncake-Labs/pg_mooncake | EN/JA 4面 (`#1412`) |
| 19 | `pgsodium` | pgsodium | `2026-12-21` | https://github.com/michelp/pgsodium/blob/v3.1.11/LICENSE | EN/JA 4面 (`#1412`) |
| 20 | `vectors` | pgvecto.rs (vectors) / pgvecto.rs（vectors） | `2026-12-21` | https://github.com/tensorchord/pgvecto.rs | EN/JA 4面 (`#1412`) |
| 21 | `pg_net` | pg_net | `2026-12-21` | https://github.com/supabase/pg_net | EN/JA 4面 (`#1412`) |
