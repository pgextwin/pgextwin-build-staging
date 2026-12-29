# Website Top & Catalog List Update — EN / JA Direct Input

> **[DRAFT — Pre-Publication Direct Input] Counts and publication links are placeholders until formal inclusion completes.**
> **【ドラフト — 公開前直接入力】件数および公開リンクは正式収録完了後に差し替えるプレースホルダです。**

## Draft Guard & Companion References

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Companion inputs (not duplicated here)**: `#1935` / `#1937` / `#1938` (detailed 16-extension intros, limitation notes, release notes), `#1939` (non-included 4-category page & in-progress 2-item copy), `#1925` (catalog/site copy check).

## Replaceable Placeholders

- `{{INCLUDED_COUNT}}`
- `{{NEWLY_INCLUDED_COUNT}}`
- `{{IN_PROGRESS_COUNT}}`
- `{{NOT_INCLUDED_COUNT}}`
- `{{LAST_UPDATED_DATE_UTC}}`
- `{{CATALOG_URL_EN}}` / `{{CATALOG_URL_JA}}`
- `{{IN_PROGRESS_URL_EN}}` / `{{IN_PROGRESS_URL_JA}}`
- `{{NOT_INCLUDED_URL_EN}}` / `{{NOT_INCLUDED_URL_JA}}`

## 1. Website Top Summary Counters (EN / JA)

- **EN**: Windows x64 PostgreSQL extensions catalog: {{INCLUDED_COUNT}} included, {{IN_PROGRESS_COUNT}} in progress, {{NOT_INCLUDED_COUNT}} non-included items reviewed (as of {{LAST_UPDATED_DATE_UTC}}).
  - Included extensions: {{INCLUDED_COUNT}} / In progress: {{IN_PROGRESS_COUNT}} / Non-included items: {{NOT_INCLUDED_COUNT}}
- **JA**: Windows x64 向け PostgreSQL 拡張機能カタログ: 収録済み {{INCLUDED_COUNT}}件・対応中 {{IN_PROGRESS_COUNT}}件・非収録項目 {{NOT_INCLUDED_COUNT}}件（{{LAST_UPDATED_DATE_UTC}} 時点）。
  - 収録済み拡張機能: {{INCLUDED_COUNT}}件 / 対応中: {{IN_PROGRESS_COUNT}}件 / 非収録項目: {{NOT_INCLUDED_COUNT}}件

## 2. Newly Included & Updated Extensions (16 Items — One-Line Catalog List Copy)

- **EN Heading**: Newly included & updated extensions ({{NEWLY_INCLUDED_COUNT}} items)
- **JA Heading**: 新しく収録・更新した拡張機能（{{NEWLY_INCLUDED_COUNT}}件）

1. **`pg_statsinfo`** (`new`)
   - EN: PostgreSQL monitoring and statistics-repository toolset for Windows x64 (PostgreSQL 18 single-slot lead).
   - JA: PostgreSQL の稼働統計・監視ツールセット（Windows x64・PostgreSQL 18 単枠先行）。
   - Constraint (EN): PG18 single-slot lead only (PG19 excluded); requires shared_preload_libraries = 'pg_statsinfo'.
   - Constraint (JA): PG18 単枠先行（PG19 対象外）。shared_preload_libraries = 'pg_statsinfo' が必須。
2. **`pg_jieba`** (`new`)
   - EN: Chinese full-text search segmentation extension powered by cppjieba.
   - JA: cppjieba ベースの中国語全文検索トークナイザ拡張機能。
3. **`pg_tokenizer`** (`new`)
   - EN: Configurable SQL text tokenization pipelines with external Lindera dictionary support (PostgreSQL 15–18).
   - JA: 外部 Lindera 辞書指定に対応した構成可能なテキストトークン化拡張機能（PostgreSQL 15–18）。
   - Constraint (EN): PostgreSQL 15–18 only (PG19 unsupported upstream); requires shared_preload_libraries = 'pg_tokenizer'.
   - Constraint (JA): PG15–18 限定（PG19 は上流非対応）。shared_preload_libraries = 'pg_tokenizer' が必須。
4. **`zhparser`** (`new`)
   - EN: Chinese full-text search parser extension based on SCWS.
   - JA: SCWS ベースの中国語全文検索パーサ拡張機能。
5. **`pg_graphql`** (`new`)
   - EN: In-database GraphQL schema reflection and query execution via SQL.
   - JA: PostgreSQL スキーマを GraphQL として公開・クエリ実行できる拡張機能。
   - Constraint (EN): Currently scoped to PostgreSQL 15–18 (PG19 pending confirmation).
   - Constraint (JA): 現時点の対象は PG15–18（PG19 は確定待ち）。
6. **`pg_jsonschema`** (`new`)
   - EN: SQL functions for validating json and jsonb documents against JSON Schema (PostgreSQL 15–18).
   - JA: json / jsonb データを JSON Schema で検証する SQL 関数拡張機能（PostgreSQL 15–18）。
   - Constraint (EN): PostgreSQL 15–18 only (PG19 unsupported upstream under pinned pgrx =0.16.1).
   - Constraint (JA): PG15–18 限定（上流 pgrx =0.16.1 固定のため PG19 非対応）。
7. **`vectorscale`** (`new`)
   - EN: DiskANN-based high-performance vector indexing extension complementing pgvector.
   - JA: pgvector を補完する DiskANN ベースの高速ベクトル検索インデックス拡張機能。
   - Constraint (EN): Pre-publication condition: permanent aggregate NOTICE (THIRD_PARTY_NOTICES.txt) must be completed before public release.
   - Constraint (JA): 公開前条件: 恒久集約 NOTICE（THIRD_PARTY_NOTICES.txt）の完成が公開前に必須。
8. **`icu_ext`** (`new`)
   - EN: Additional ICU Unicode normalization, transliteration, and collation SQL functions.
   - JA: Unicode 正規化・音訳・照合順序確認などの ICU 機能を追加する拡張機能。
9. **`hll`** (`new`)
   - EN: HyperLogLog probabilistic data type for compact approximate distinct counts.
   - JA: 省メモリで高速に近似ユニーク件数を推定する HyperLogLog 拡張機能。
10. **`pg_hashids`** (`new`)
    - EN: Short, URL-friendly Hashids encoding and decoding functions for integer IDs.
    - JA: 整数 ID を短縮・URL 向け Hashids 文字列へ変換する SQL 関数拡張機能。
11. **`sqlite_fdw`** (`new`)
    - EN: Foreign Data Wrapper for querying external SQLite databases with statically linked SQLite.
    - JA: SQLite を静的リンクし外部 SQLite DB を SQL 参照・操作できる FDW 拡張機能。
12. **`pg_parquet`** (`new`)
    - EN: Direct Apache Parquet file reading and writing from PostgreSQL SQL queries.
    - JA: PostgreSQL の SQL から Apache Parquet ファイルを直接読み書きできる拡張機能。
    - Constraint (EN): Pre-publication condition: redistribution NOTICE closure (THIRD-PARTY-NOTICES.md) must be completed before public release.
    - Constraint (JA): 公開前条件: 再配布 NOTICE（THIRD-PARTY-NOTICES.md）の完成が公開前に必須。
13. **`pg_stat_kcache`** (`new`)
    - EN: OS-level CPU and I/O transfer-byte metrics extending pg_stat_statements.
    - JA: pg_stat_statements へ OS レベルの CPU・I/O 統計を補完する監視拡張機能。
    - Constraint (EN): Requires shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'.
    - Constraint (JA): shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache' が必須。
14. **`pg_uuidv7`** (`new`)
    - EN: Time-ordered UUIDv7 generation functions under MPL-2.0.
    - JA: 時系列順の UUIDv7 生成関数を提供する MPL-2.0 拡張機能。
    - Constraint (EN): Mandatory MPL-2.0 condition: corresponding source ZIP (SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip) must be distributed with the package.
    - Constraint (JA): MPL-2.0 必須条件: 対応ソース ZIP（SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip）の配置・同梱が必須。
15. **`pg_similarity`** (`new`)
    - EN: Text similarity metrics and fuzzy-matching operators for PostgreSQL.
    - JA: 文字列類似度関数およびあいまい検索演算子を提供する拡張機能。
16. **`odbc_fdw`** (`updated`)
    - EN: ODBC Foreign Data Wrapper updated to maintained fork ShutenOishi/odbc_fdw (v0.5.2.3-windows.2).
    - JA: 保守フォーク ShutenOishi/odbc_fdw へ取得元を切り替えた ODBC FDW 更新版（v0.5.2.3-windows.2）。
    - Constraint (EN): Existing catalog extension source-switch update (replaces CartoDB/odbc_fdw).
    - Constraint (JA): 既存収録拡張の自前フォーク切替更新（CartoDB/odbc_fdw から移行）。

## 3. Navigation Calls to Action — In-Progress (2) & Non-Included Pages (EN / JA)

### EN
- **In-progress link**: View extensions in progress ({{IN_PROGRESS_COUNT}} items: wrappers, pgsodium) (`{{IN_PROGRESS_URL_EN}}`)
  - Track extensions currently undergoing Windows x64 build and packaging verification (`wrappers` and `pgsodium`).
- **Non-included link**: View non-included items ({{NOT_INCLUDED_COUNT}} items) (`{{NOT_INCLUDED_URL_EN}}`)
  - See why reviewed extensions and tools are currently in progress, planned, ineligible under current terms, or out of scope.

### JA
- **対応中一覧への導線**: 対応中の拡張機能一覧を見る（{{IN_PROGRESS_COUNT}}件: wrappers・pgsodium）（`{{IN_PROGRESS_URL_JA}}`）
  - 現在 Windows x64 向けのビルド検証やパッケージ化を進めている拡張機能（`wrappers`・`pgsodium`）を確認できます。
- **非収録項目一覧への導線**: 非収録項目一覧を見る（{{NOT_INCLUDED_COUNT}}件）（`{{NOT_INCLUDED_URL_JA}}`）
  - 対応中・対応予定・条件により収録不可・対象外の4分類で、審査済み非収録項目の理由を確認できます。
