# 正式収録16拡張 COPY・一括入出力確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-copy-bulk-io-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2059`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator storing HLL sketches in columns.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: ensuring HLL sketch values use consistent hex/text or binary `COPY` formats across export/import so sketch bytes are never corrupted or truncated.
  - Encoding & delimiters: confirming CSV/TEXT escaping and NULL markers do not collide with serialized sketch strings or bucket-key columns.
  - Atomicity & bulk limits: loading into a staging table within explicit transactions so a single malformed sketch rolls back cleanly without partial HLL state.
- **Verification**: Round-trip `COPY TO` and `COPY FROM` on a sample HLL table in staging (text and binary formats), verifying exact sketch equality and `hll_cardinality` parity.

### JA (`hll-ja`)
- **役割**: 列にHLLスケッチを保持する確率的カーディナリティ推定拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 出力・取込間でHLLスケッチのtext/hexまたはbinary `COPY` 形式を統一し、バイト列の破損・切り詰めを防ぐこと。
  - エンコーディングと区切り文字: CSV/TEXTのエスケープやNULL記号がスケッチ文字列・バケットキー列と衝突しないこと。
  - 部分投入防止と大量制約: ステージング表へ単一トランザクションで投入し、1件の不正スケッチで全体が安全にロールバックされること。
- **検証項目**: 検証環境でサンプルHLL表をtext/binary双方で `COPY TO`/`COPY FROM` 往復確認し、スケッチ一致と `hll_cardinality` の一致を検証します。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: verifying explicit client/file encoding (e.g., UTF-8) during `COPY` so multibyte characters and combining marks round-trip intact.
  - Encoding & delimiters: guarding against BOM headers, embedded newlines, or locale-specific delimiters/quotes in CSV files.
  - Atomicity & bulk limits: staging bulk multilingual imports before promoting to indexed tables so encoding errors abort cleanly without partial loads.
- **Verification**: Round-trip multilingual fixtures with combining marks and punctuation through `COPY` in staging and verify exact string and sort-order parity.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 多バイト文字や結合文字を破損させないよう、`COPY` 時のファイル文字コード（UTF-8等）を明示統一すること。
  - エンコーディングと区切り文字: CSV先頭のBOM、セル内改行、ロケール固有の区切り/引用符に注意すること。
  - 部分投入防止と大量制約: 索引付き本番表の前にステージング表へ投入し、文字コードエラー時に部分投入を残さず中断すること。
- **検証項目**: 検証環境で結合文字・記号を含む多言語データを `COPY` 往復確認し、文字列と照合順の一致を検証します。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: exporting via `COPY (SELECT ... FROM foreign_table)` into staged local files rather than assuming direct bulk write parity across ODBC.
  - Encoding & delimiters: confirming character encoding and NULL/empty-string conventions match between the remote ODBC driver and local `COPY` options.
  - Atomicity & bulk limits: remembering remote ODBC errors mid-stream can abort long exports; validate exported row counts before replacing local snapshots.
- **Verification**: Run a staged `COPY` export from an ODBC foreign table and reload into a local staging table, checking row count, encoding, and NULL parity.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 外部表への直接一括書込を前提とせず、`COPY (SELECT ... FROM foreign_table)` 等でローカル中間ファイル経由にすること。
  - エンコーディングと区切り文字: ODBCドライバとローカル `COPY` オプション間で文字コードとNULL/空文字規約を揃えること。
  - 部分投入防止と大量制約: 出力途中のリモートエラーで中断し得るため、ローカル切替前に出力件数を必ず検証すること。
- **検証項目**: 検証環境でODBC外部表から `COPY` 出力しローカル中間表へ再取込して、件数・文字コード・NULL一致を確認します。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: keeping bulk `COPY` loads at the SQL/staging layer rather than issuing massive row-by-row GraphQL mutations.
  - Encoding & delimiters: confirming UTF-8 encoding and proper escaping of nested JSON strings inside CSV/TEXT `COPY` files consumed by GraphQL-exposed tables.
  - Atomicity & bulk limits: loading inside explicit transactions or staging swaps so GraphQL readers never observe partially loaded batches.
- **Verification**: Bulk-load a staged table via `COPY`, swap/publish cleanly, and confirm GraphQL read queries return complete, properly encoded records.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 大量投入は逐次GraphQLミューテーションではなくSQL/ステージング層の `COPY` で実施すること。
  - エンコーディングと区切り文字: GraphQL公開表へ投入するCSV/TEXT内のUTF-8・ネストJSON文字列エスケープを確認すること。
  - 部分投入防止と大量制約: 明示トランザクションまたはステージング切替を用い、GraphQL読取側に途中投入データを見せないこと。
- **検証項目**: 検証環境で `COPY` 大量投入・切替後にGraphQL参照を実行し、全件整合性と文字化けなしを確認します。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: importing raw integer IDs via `COPY` and encoding/validating hashid columns afterward so formatting differences do not break loads.
  - Encoding & delimiters: verifying hashid alphabets contain no characters colliding with chosen `COPY` delimiters or quoting characters.
  - Atomicity & bulk limits: using a single transaction/staging table so malformed IDs roll back cleanly instead of leaving partial encoded rows.
- **Verification**: Test `COPY` round-trip of integer + hashid columns in staging, confirming alphabet safety against delimiters and exact decode parity.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: `COPY` では元の整数IDを取り込み、必要に応じて後段でhashidを符号化・検証すること。
  - エンコーディングと区切り文字: hashidのalphabetに `COPY` の区切り文字や引用符と衝突する文字が含まれないこと。
  - 部分投入防止と大量制約: 単一トランザクション/ステージング表で投入し、不正ID時に部分投入を残さずロールバックすること。
- **検証項目**: 検証環境で整数列・hashid列を `COPY` 往復確認し、区切り衝突なしと復号一致を検証します。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: exporting/importing raw Chinese source text in UTF-8 via `COPY` and regenerating `tsvector`/GIN indexes cleanly (avoiding cross-dictionary binary mismatch).
  - Encoding & delimiters: guarding against BOMs, mixed line endings (CRLF/LF), and embedded commas/quotes in Chinese corpus CSV files.
  - Atomicity & bulk limits: disabling/deferring triggers or building GIN indexes after `COPY` completes in staging to keep large loads fast and atomic.
- **Verification**: Load a staged Chinese text CSV via `COPY`, rebuild `tsvector`/GIN indexes, and verify expected search hits and row counts.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 辞書差による不整合を避けるため、中国語原文をUTF-8の `COPY` で入出力し `tsvector`/GIN索引を再生成すること。
  - エンコーディングと区切り文字: 中国語コーパスCSVのBOM・改行コード混在（CRLF/LF）・本文中のカンマ/引用符に注意すること。
  - 部分投入防止と大量制約: ステージング表への `COPY` 完了後に索引構築/トリガ処理を行い、高速かつ原子的に投入すること。
- **検証項目**: 検証環境で中国語CSVを `COPY` 投入後に `tsvector`/GIN索引を構築し、件数と検索ヒット一致を確認します。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: paying special attention to CSV quote escaping for embedded JSON double quotes during `COPY` (or using binary/JSON-lines staging).
  - Encoding & delimiters: confirming UTF-8 encoding and explicit NULL distinction vs. JSON `null` literals during bulk `COPY`.
  - Atomicity & bulk limits: validating staged rows against JSON Schema before promoting so a single invalid JSON row does not leave partial production inserts.
- **Verification**: Round-trip valid and edge-case JSON payloads (quotes, newlines, `null` vs. SQL NULL) through `COPY` and confirm schema checks pass.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: CSV形式 `COPY` 時はJSON内ダブルクォートのエスケープ崩れに注意し、必要に応じてバイナリやstaging変換を活用すること。
  - エンコーディングと区切り文字: UTF-8指定と、SQL NULLとJSON `null` リテラルの区別を明確に保つこと。
  - 部分投入防止と大量制約: 本番投入前にステージング表でJSON Schema検証を通し、1件の不正行による部分投入を防ぐこと。
- **検証項目**: 検証環境で引用符・改行・`null`/NULL混在JSONを `COPY` 往復確認し、スキーマ検証通過を確認します。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: remembering `pg_parquet` uses `COPY ... WITH (FORMAT parquet)` semantics rather than CSV text delimiters, keeping column schemas typed.
  - Encoding & delimiters: verifying UTF-8 strings, timestamp zones, and NULL encoding match expectations between Parquet and PostgreSQL.
  - Atomicity & bulk limits: loading into a standalone staging table inside a transaction or swap workflow so failed Parquet reads do not leave partial data.
- **Verification**: Round-trip a sample typed table via `COPY` with Parquet format in staging, verifying row counts, types, and NULL parity.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: `pg_parquet` はCSV区切りではなく `FORMAT parquet` の型付き列スキーマで `COPY` 入出力する点を踏まえること。
  - エンコーディングと区切り文字: ParquetとPostgreSQL間でUTF-8文字列・タイムゾーン・NULL表現が一致していること。
  - 部分投入防止と大量制約: 読込失敗時の部分投入を防ぐため、独立ステージング表へ取り込んで検証後に切り替えること。
- **検証項目**: 検証環境で型付きサンプル表をParquet形式 `COPY` で往復変換し、件数・型・NULL一致を確認します。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: exporting/importing normalized source strings via UTF-8 `COPY` and recomputing similarity pairs/scores afterward rather than transferring ephemeral scores.
  - Encoding & delimiters: protecting embedded quotes, tabs, and whitespace in candidate strings so similarity comparisons do not shift after `COPY`.
  - Atomicity & bulk limits: using staging tables within a transaction so malformed rows roll back cleanly before similarity indexing.
- **Verification**: Round-trip sample candidate strings via `COPY` in staging and confirm identical similarity scores before and after reload.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 一時的なスコアではなく正規化済み元文字列をUTF-8 `COPY` で入出力し、必要に応じ類似度を再計算すること。
  - エンコーディングと区切り文字: 候補文字列の引用符・タブ・前後空白が `COPY` 往復で変化しスコアがずれないよう保護すること。
  - 部分投入防止と大量制約: 類似度索引構築前にステージング表へトランザクション内で投入し、不正行時の部分投入を防ぐこと。
- **検証項目**: 検証環境で候補文字列を `COPY` 往復させ、再取込前後で類似度スコアが一致することを確認します。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: exporting kcache snapshots with `COPY (SELECT ...)` in explicit UTF-8 CSV/text format with header metadata when archiving telemetry.
  - Encoding & delimiters: ensuring query-text strings captured alongside kcache metrics are properly CSV-escaped (embedded newlines/quotes).
  - Atomicity & bulk limits: verifying `COPY` bulk loads' OS CPU/I/O cost via kcache deltas during staging rehearsals.
- **Verification**: Export sample kcache rows via `COPY` in staging and confirm query texts with newlines/quotes reload cleanly into an archive table.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 統計アーカイブ時は `COPY (SELECT ...)` でヘッダ付きUTF-8 CSV/text等の形式を明示すること。
  - エンコーディングと区切り文字: kcacheと併せて保存するクエリ文字列内の改行・引用符を適切にエスケープすること。
  - 部分投入防止と大量制約: 検証環境の大量 `COPY` 投入負荷をkcacheのCPU/I/O差分で確認しておくこと。
- **検証項目**: 検証環境でkcacheサンプル行を `COPY` 出力し、改行/引用符を含むクエリ文字列がアーカイブ表へ正確に再取込できることを確認します。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: archiving pg_statsinfo snapshot tables via explicit `COPY` formats with UTC timestamps and header documentation.
  - Encoding & delimiters: escaping SQL texts, log messages, and newlines inside exported snapshot CSV files.
  - Atomicity & bulk limits: monitoring disk I/O and temp space during large `COPY` jobs so bulk loads do not starve foreground traffic.
- **Verification**: Test exporting and re-importing a staged pg_statsinfo snapshot slice via `COPY`, confirming exact row counts and intact log text.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: スナップショット表のアーカイブはUTC時刻・ヘッダ定義を明示した `COPY` 形式で行うこと。
  - エンコーディングと区切り文字: 出力CSV内のSQL文字列・ログメッセージ・改行を適切にエスケープすること。
  - 部分投入防止と大量制約: 大規模 `COPY` 実行中のディスクI/O・一時領域を監視し、本番負荷圧迫を防ぐこと。
- **検証項目**: 検証環境でpg_statsinfoスナップショットの一部を `COPY` 出力・再取込し、件数一致とログ文字列保持を確認します。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: bulk-loading raw UTF-8 document text via `COPY` and running tokenization in controlled batches afterward (avoiding fragile serialized token-array imports).
  - Encoding & delimiters: guarding against BOMs, mixed line endings, and delimiter collisions in multi-language document CSVs.
  - Atomicity & bulk limits: staging `COPY` imports inside transactions so encoding errors roll back cleanly without half-tokenized corpora.
- **Verification**: Round-trip sample documents via `COPY` in staging and confirm identical tokenization output after reload.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 壊れやすいトークン配列直接取込を避け、UTF-8原文を `COPY` 投入後に分割処理すること。
  - エンコーディングと区切り文字: 多言語文書CSVのBOM・改行混在・区切り文字衝突に注意すること。
  - 部分投入防止と大量制約: トランザクション内のステージング表へ `COPY` 投入し、文字コードエラー時の途中投入を防ぐこと。
- **検証項目**: 検証環境でサンプル文書を `COPY` 往復させ、再取込後のトークン化結果が一致することを確認します。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: verifying standard canonical UUID text (hyphenated) or binary `COPY` representations round-trip cleanly without regenerating new UUIDs.
  - Encoding & delimiters: confirming explicit column lists in `COPY` so imported rows retain original UUIDv7 values instead of triggering `DEFAULT` generation.
  - Atomicity & bulk limits: loading inside transactions so duplicate-key errors roll back cleanly without partial loads.
- **Verification**: Round-trip a sample UUIDv7 table via `COPY` (text and binary) in staging, confirming exact UUID identity preservation and zero duplicates.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 既存UUIDが再生成されないよう、標準ハイフン付きUUIDテキストまたはbinary `COPY` 形式で往復保持すること。
  - エンコーディングと区切り文字: `DEFAULT` 発火を防いで元UUIDv7値を保持するため、`COPY` で列リストを明示すること。
  - 部分投入防止と大量制約: トランザクション内で投入し、重複キーエラー時に部分投入を残さずロールバックすること。
- **検証項目**: 検証環境でサンプルUUIDv7表をtext/binary双方で `COPY` 往復させ、UUID同一性保持と重複ゼロを確認します。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: exporting from SQLite foreign tables via `COPY (SELECT ... FROM foreign_table)` to local staging files rather than assuming direct bulk write support.
  - Encoding & delimiters: confirming UTF-8 encoding and SQLite dynamic-type coercion (TEXT/REAL/NULL) do not corrupt `COPY` output.
  - Atomicity & bulk limits: validating exported row counts before swapping local snapshots in case SQLite locking interrupts the export.
- **Verification**: Export a sample `sqlite_fdw` foreign table via `COPY` and reload locally in staging, checking row counts, types, and NULL parity.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 直接一括書込を前提とせず、`COPY (SELECT ... FROM foreign_table)` でローカル中間ファイルへ出力すること。
  - エンコーディングと区切り文字: UTF-8指定とSQLite動的型付け（TEXT/REAL/NULL）の変換で出力が崩れないこと。
  - 部分投入防止と大量制約: SQLiteロック中断に備え、ローカル切替前に出力件数を検証すること。
- **検証項目**: 検証環境で `sqlite_fdw` 外部表を `COPY` 出力してローカルへ再取込し、件数・型・NULL一致を確認します。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: verifying embedding vector arrays use consistent text or binary `COPY` formats across export/import so float precision is not truncated.
  - Encoding & delimiters: guarding against CSV delimiter collisions with bracketed vector text representations (e.g., commas inside `[...]`).
  - Atomicity & bulk limits: bulk-loading embeddings into staging or before creating heavy ANN indexes, keeping loads transactional to avoid partial states.
- **Verification**: Round-trip sample vector embeddings via `COPY` (text and binary) in staging; confirm dimension count, float parity, and clean ANN index build.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: 浮動小数精度の切り詰めを防ぐため、埋め込み配列のtextまたはbinary `COPY` 形式を統一すること。
  - エンコーディングと区切り文字: `[...]` 内のカンマなど、ベクトル文字列表現とCSV区切り文字の衝突を防ぐこと。
  - 部分投入防止と大量制約: 重いANN索引構築前にステージング/トランザクション内で一括投入し、部分投入を防ぐこと。
- **検証項目**: 検証環境でサンプルベクトルをtext/binary双方で `COPY` 往復させ、次元数・浮動小数一致・ANN索引構築成功を確認します。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **COPY & bulk I/O checks**:
  - Text vs. binary format: transferring raw Chinese source text via UTF-8 `COPY` and rebuilding `tsvector`/GIN indexes afterward to avoid SCWS dictionary mismatch.
  - Encoding & delimiters: checking CSV files for BOM headers, CRLF/LF line-ending mixes, and embedded Chinese/ASCII punctuation.
  - Atomicity & bulk limits: loading into staging inside a transaction and deferring GIN index creation until `COPY` succeeds.
- **Verification**: Load a sample Chinese CSV via `COPY` in staging, build `tsvector`/GIN indexes, and verify row counts and search hits.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **COPY・一括入出力の確認観点**:
  - テキスト/バイナリ表現: SCWS辞書差のズレを避けるため、中国語原文をUTF-8 `COPY` で入出力し `tsvector`/GIN索引を再生成すること。
  - エンコーディングと区切り文字: CSVのBOM、CRLF/LF混在、全角/半角句読点や引用符に注意すること。
  - 部分投入防止と大量制約: トランザクション内のステージング表へ `COPY` 投入し、成功後にGIN索引を構築すること。
- **検証項目**: 検証環境で中国語CSVを `COPY` 投入後に `tsvector`/GIN索引を構築し、件数と検索ヒット一致を確認します。

