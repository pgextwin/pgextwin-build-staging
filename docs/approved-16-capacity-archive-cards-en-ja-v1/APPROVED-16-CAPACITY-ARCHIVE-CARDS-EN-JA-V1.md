# Approved 16 Extensions: Storage Growth Monitoring & Archive Decision Cards (EN/JA)

- **Overlap check**: Checked open draft PRs (`#1945`–`#2010`, 100 open PRs queried); 0 matches for storage/capacity/growth/archive/retention.
- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no unverified thresholds or fabricated commands; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: For hll 2.21 (PG18), observe storage growth in columns and tables storing HyperLogLog sketches. When reviewing growth trends, distinguish sketch count growth from sketch precision/parameter changes. Before deciding to archive or retain, confirm business retention requirements for historical aggregate rollups (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: hll 2.21（対応: PG18）の容量・成長監視では、HyperLogLog スケッチを保持するテーブル・列 を観測点とします。増え方を見るときは、スケッチ件数増加と精度・パラメータ設定変更を切り分けること。アーカイブ／保持を判断する前提として、過去集計ロールアップに対する業務上の保持要件 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: For icu_ext 1.11.0 (PG18), observe storage growth in indexes and tables using ICU-based collations or derived columns. When reviewing growth trends, compare index size relative to base table row growth. Before deciding to archive or retain, confirm locale/collation contract dependencies across queries and reports (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: icu_ext 1.11.0（対応: PG18）の容量・成長監視では、ICU 照合順序や派生列を利用するテーブル・索引 を観測点とします。増え方を見るときは、元テーブルの行数増加に対する索引サイズ比率を比較すること。アーカイブ／保持を判断する前提として、クエリ・レポートが依存するロケール／照合順序契約 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: For odbc_fdw 0.5.2.3 (rev 2) (PG15–19), observe storage growth in local staging/cache tables materialized from ODBC foreign tables. When reviewing growth trends, separate remote source growth from local copy or temp-work growth. Before deciding to archive or retain, confirm remote source retention and whether local snapshots remain auditable (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の容量・成長監視では、ODBC 外部テーブルから取り込んだローカル一時・キャッシュ表 を観測点とします。増え方を見るときは、外部ソース側の増加とローカル複製・作業領域増加を分離すること。アーカイブ／保持を判断する前提として、外部元データの保持期間とローカルスナップショットの監査要否 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: For pg_graphql 1.6.3 (PG15–18), observe storage growth in underlying schema tables, audit/event logs, and exposed relationship indexes. When reviewing growth trends, verify whether growth comes from core data or API-facing historical rows. Before deciding to archive or retain, confirm API consumer backward-compatibility and pagination history needs (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の容量・成長監視では、公開スキーマの元テーブル・監査ログ・関連索引 を観測点とします。増え方を見るときは、本体データ増か API 公開対象の履歴行増かを確認すること。アーカイブ／保持を判断する前提として、API 利用側の後方互換性と過去データ参照要件 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: For pg_hashids 1.2.1 (PG18), observe storage growth in tables storing encoded IDs alongside source numeric keys and lookup indexes. When reviewing growth trends, check duplicate-index or redundant stored-string overhead versus computed lookup. Before deciding to archive or retain, confirm external links or API contracts that still reference historical Hashids (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_hashids 1.2.1（対応: PG18）の容量・成長監視では、エンコード済みID・元数値キー・参照索引を保持する表 を観測点とします。増え方を見るときは、重複索引や文字列列の冗長保持によるオーバーヘッドを確認すること。アーカイブ／保持を判断する前提として、旧 Hashids を参照する外部リンク・API 契約の有無 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: For pg_jieba 2.0.1 (PG15–19), observe storage growth in tsvector columns, GIN/GiST search indexes, and custom dictionary files. When reviewing growth trends, compare index bloat and dictionary additions against document ingestion volume. Before deciding to archive or retain, confirm searchability SLA for older Chinese documents before archiving (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の容量・成長監視では、tsvector 列・全文検索索引（GIN/GiST）・カスタム辞書ファイル を観測点とします。増え方を見るときは、文書取り込み量と索引肥大化・辞書追加分を比較すること。アーカイブ／保持を判断する前提として、古い中国語文書に対する検索可能性要件 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: For pg_jsonschema 0.3.4 (PG15–18), observe storage growth in JSON/JSONB tables validated by schema constraints and rejected-payload logs. When reviewing growth trends, distinguish payload size growth from row-count growth or verbose error logging. Before deciding to archive or retain, confirm compliance or audit requirements for historical JSON payloads (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の容量・成長監視では、スキーマ検証付きの JSON/JSONB 表およびエラー記録表 を観測点とします。増え方を見るときは、データ件数増・ペイロード長増・エラーログ増を切り分けること。アーカイブ／保持を判断する前提として、過去 JSON ペイロードに対する監査・保存要件 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: For pg_parquet 0.6.2 (PG18), observe storage growth in external/local Parquet output directories and companion metadata tables. When reviewing growth trends, track file count growth, small-file accumulation, and table-vs-file duplication. Before deciding to archive or retain, confirm downstream analytics access patterns and cold-storage lifecycle policy (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_parquet 0.6.2（対応: PG18）の容量・成長監視では、Parquet 出力先ディレクトリと関連メタデータ表 を観測点とします。増え方を見るときは、ファイル数増加・小ファイル蓄積・DB表との二重保持を確認すること。アーカイブ／保持を判断する前提として、後続分析からの参照頻度とコールド保存方針 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: For pg_similarity 1.0 (PG15–19), observe storage growth in source text columns, auxiliary matching tables, and similarity result caches. When reviewing growth trends, check whether cached pairwise scores grow faster than source entity counts. Before deciding to archive or retain, confirm recomputability of similarity scores before pruning cached results (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_similarity 1.0（対応: PG15–19）の容量・成長監視では、元テキスト列・照合補助表・類似度結果キャッシュ表 を観測点とします。増え方を見るときは、キャッシュされた比較結果が元エンティティ以上に急増していないか確認すること。アーカイブ／保持を判断する前提として、キャッシュ削減前に再計算可能かどうか を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: For pg_stat_kcache 2.3.2 (PG15–19), observe storage growth in historical snapshots exported from stats views into monitoring tables. When reviewing growth trends, monitor retention interval growth relative to query diversity and sampling frequency. Before deciding to archive or retain, confirm performance-baseline window needed for seasonal or incident comparison (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の容量・成長監視では、統計ビューから監視表へ書き出した履歴スナップショット を観測点とします。増え方を見るときは、クエリ種別数・取得頻度に対する履歴保持量の増加を確認すること。アーカイブ／保持を判断する前提として、季節変動や障害比較に必要なベースライン保持期間 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: For pg_statsinfo 18.0 (PG18), observe storage growth in statsinfo snapshot repository tables and associated operational logs. When reviewing growth trends, track snapshot table growth against collection interval and monitored-instance activity. Before deciding to archive or retain, confirm capacity-planning and audit lookback window agreed with DBA teams (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_statsinfo 18.0（対応: PG18）の容量・成長監視では、statsinfo スナップショット格納表および関連運用ログ を観測点とします。増え方を見るときは、収集間隔・稼働負荷に対するスナップショット表の増加傾向を確認すること。アーカイブ／保持を判断する前提として、DBA チームと合意済みの容量計画・監査遡及期間 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: For pg_tokenizer 0.1.1 (PG15–18), observe storage growth in tokenized output columns, auxiliary token tables, and downstream search indexes. When reviewing growth trends, measure expansion ratio between raw text size and stored tokenized representations. Before deciding to archive or retain, confirm whether historical records still require re-tokenization or indexed search (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の容量・成長監視では、トークン化結果列・補助トークン表・後続検索索引 を観測点とします。増え方を見るときは、元テキスト容量に対するトークン化後データの膨張率を確認すること。アーカイブ／保持を判断する前提として、過去レコードの再トークン化・検索要件の有無 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: For pg_uuidv7 1.8.0 (PG15–19), observe storage growth in tables and B-tree indexes keyed by UUIDv7, plus historical partitions. When reviewing growth trends, observe steady time-ordered growth vs. uneven retention across active/archived partitions. Before deciding to archive or retain, confirm foreign-key references and legal/business retention policies for older rows (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の容量・成長監視では、UUIDv7 主キーを持つテーブル・B-tree 索引・過去パーティション を観測点とします。増え方を見るときは、時系列順の定常増加とアクティブ／過去パーティション間の偏りを確認すること。アーカイブ／保持を判断する前提として、外部キー参照関係および古い行の保持規定 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: For sqlite_fdw 2.5.0 (PG18), observe storage growth in referenced SQLite database files on disk and any local PostgreSQL mirror tables. When reviewing growth trends, distinguish growth inside the external SQLite file from local PostgreSQL storage. Before deciding to archive or retain, confirm file-backup consistency and read-only consumer expectations before archiving (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の容量・成長監視では、参照先 SQLite ファイル容量と PostgreSQL 側ミラー表 を観測点とします。増え方を見るときは、外部 SQLite ファイル増加と PostgreSQL 側容量増加を分離すること。アーカイブ／保持を判断する前提として、アーカイブ前のファイル整合性と参照側要件 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: For vectorscale 0.9.1 (PG15–18), observe storage growth in embedding columns, vector indexes, and any auxiliary quantization/metadata structures. When reviewing growth trends, compare vector index growth against embedding row count, dimension, and update churn. Before deciding to archive or retain, confirm recall/latency expectations and rebuild cost before archiving older embeddings (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の容量・成長監視では、埋め込みベクトル列・ベクトル索引・補助メタデータ構造 を観測点とします。増え方を見るときは、行数・次元数・更新頻度に対するベクトル索引容量の増加を確認すること。アーカイブ／保持を判断する前提として、古いベクトル退避前の検索精度・応答・再構築コスト を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: For zhparser 2.3 (PG15–19), observe storage growth in Chinese full-text tsvector columns, search indexes, and custom SCWS dictionaries. When reviewing growth trends, track index growth and dictionary revisions relative to active document volume. Before deciding to archive or retain, confirm historical Chinese-language search SLA prior to archiving or dropping older indexes (do not rely on unverified fixed thresholds). After taking an archive or retention action, verify that remaining active queries and catalog version records stay consistent, and note that extension-specific purge or compaction steps depend on your environment and backup posture.
- **JA**: zhparser 2.3（対応: PG15–19）の容量・成長監視では、中国語全文検索 tsvector 列・検索索引・SCWS カスタム辞書 を観測点とします。増え方を見るときは、稼働文書量に対する索引肥大化・辞書改訂分の増加を確認すること。アーカイブ／保持を判断する前提として、過去中国語データの検索要件・保持基準 を確認してください（未検証の固定閾値は断定しないこと）。判断後は、稼働中クエリとカタログ基準版記録の整合性が保たれていることを確認し、削除・圧縮手順の詳細は各環境とバックアップ方針に合わせて運用判断してください。
