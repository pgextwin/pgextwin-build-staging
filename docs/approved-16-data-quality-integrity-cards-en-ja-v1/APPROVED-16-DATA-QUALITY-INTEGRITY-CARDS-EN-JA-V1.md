# Approved 16 Extensions: Data Quality & Integrity Check Cards (EN/JA)

- **Overlap check**: Checked open draft PRs (`#1945`–`#2016`, 100 open PRs queried); 0 overlapping PRs cover post-install data quality & integrity checks (sole hit `#1976` is glossary/terminology consistency).
- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no fabricated versions, URLs, or contacts; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: After installing hll 2.21 (PG18), verify data quality and integrity by compare HyperLogLog cardinality estimates against exact counts on a representative sample subset. Watch for anomaly signs such as sudden unexplained jumps in estimated totals or failed union/merge aggregates. If an anomaly appears, triage by confirm sketch input deduplication rules, check precision settings, and verify installed hll version parity.
- **JA**: hll 2.21（対応: PG18）の導入後は、代表サンプルで HyperLogLog 推定値と厳密件数を突合することでデータ品質・整合性を確認してください。異常の兆候として、推定合計値の急変や union/merge 集計エラーに注意してください。異常を見つけた場合は、入力の重複排除条件・精度設定・導入済み hll 版の一致を順に確認する。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: After installing icu_ext 1.11.0 (PG18), verify data quality and integrity by spot-check sorting, case folding, and equality comparisons on known multilingual test strings. Watch for anomaly signs such as misordered text results, unexpected unique-constraint collisions, or broken locale lookups. If an anomaly appears, triage by compare database collation metadata, OS locale version, and recent index rebuild history.
- **JA**: icu_ext 1.11.0（対応: PG18）の導入後は、既知の多言語テスト文字列で並び替え・大小文字変換・一致比較を点検することでデータ品質・整合性を確認してください。異常の兆候として、文字列並び順の乱れ・想定外の一意制約衝突・ロケール検索異常に注意してください。異常を見つけた場合は、DB 照合順序・OS ロケール版・直近の索引再構築履歴を比較する。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: After installing odbc_fdw 0.5.2.3 (rev 2) (PG15–19), verify data quality and integrity by reconcile row counts, null handling, and sample column values between remote ODBC source and foreign table. Watch for anomaly signs such as truncated strings, type/timezone drift, or mismatched row counts across identical filters. If an anomaly appears, triage by verify column data-type mapping, Windows ODBC driver behavior, and remote-side filter pushdown.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の導入後は、外部 ODBC ソースと外部テーブル間で件数・NULL 扱い・サンプル列値を突合することでデータ品質・整合性を確認してください。異常の兆候として、文字列切り詰め・型／タイムゾーンずれ・同一条件での件数不一致に注意してください。異常を見つけた場合は、列型マッピング・Windows ODBC ドライバ挙動・リモート側フィルタ適用を確認する。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: After installing pg_graphql 1.6.3 (PG15–18), verify data quality and integrity by verify GraphQL query outputs match underlying SQL table values for key entity types and relations. Watch for anomaly signs such as missing fields, stale schema types, or inconsistent pagination totals. If an anomaly appears, triage by check exposed schema permissions, extension version, and recent DDL changes affecting introspection.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の導入後は、主要エンティティ・関連について GraphQL 応答と元 SQL 表の値を突合することでデータ品質・整合性を確認してください。異常の兆候として、フィールド欠落・古いスキーマ型・ページング件数の不一致に注意してください。異常を見つけた場合は、公開スキーマ権限・拡張版・直近 DDL 変更のスキーマ反映を確認する。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: After installing pg_hashids 1.2.1 (PG18), verify data quality and integrity by run round-trip encode-then-decode checks on fixed integer IDs and confirm uniqueness. Watch for anomaly signs such as decoded IDs failing to match source integers or unexpected output format changes. If an anomaly appears, triage by confirm encoding configuration consistency across database and application libraries without exposing raw salts.
- **JA**: pg_hashids 1.2.1（対応: PG18）の導入後は、固定整数 ID のエンコード→デコード往復確認と一意性チェックを行うことでデータ品質・整合性を確認してください。異常の兆候として、デコード結果の不一致や出力形式の変化に注意してください。異常を見つけた場合は、生ソルトを露出せずに DB 側・アプリ側ライブラリの設定一致を確認する。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: After installing pg_jieba 2.0.1 (PG15–19), verify data quality and integrity by validate tokenization outputs and full-text search recall on a fixed set of Chinese benchmark phrases. Watch for anomaly signs such as unexpected word splits, missing expected search hits, or divergent results across nodes. If an anomaly appears, triage by compare custom dictionary files, text-search configuration bindings, and tsvector index freshness.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の導入後は、固定の中国語ベンチマーク語句でトークン化結果と検索適合率を確認することでデータ品質・整合性を確認してください。異常の兆候として、想定外の単語分割・検索漏れ・ノード間での結果差異に注意してください。異常を見つけた場合は、カスタム辞書配置・全文検索設定・tsvector 索引更新状態を確認する。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: After installing pg_jsonschema 0.3.4 (PG15–18), verify data quality and integrity by test known valid and invalid JSON payloads to confirm constraints accept good data and reject bad data. Watch for anomaly signs such as malformed records passing validation or previously valid payloads suddenly rejected. If an anomaly appears, triage by diff active schema definitions, verify draft-version compatibility, and isolate the failing property path.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の導入後は、正常・異常の既知 JSON ペイロードで制約の受理／拒否動作を確認することでデータ品質・整合性を確認してください。異常の兆候として、不正データのすり抜けや既存正常データの突然の拒否に注意してください。異常を見つけた場合は、有効なスキーマ定義の差分・仕様版互換性・失敗プロパティ箇所を確認する。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: After installing pg_parquet 0.6.2 (PG18), verify data quality and integrity by reconcile row counts, column schemas, and checksums/spot values between PostgreSQL tables and Parquet files. Watch for anomaly signs such as missing partitions/files, numeric precision drift, or unreadable Parquet outputs in downstream tools. If an anomaly appears, triage by check schema/type conversion rules, storage write completion, and file-permission boundaries.
- **JA**: pg_parquet 0.6.2（対応: PG18）の導入後は、PostgreSQL 表と Parquet ファイル間で件数・列スキーマ・代表値を突合することでデータ品質・整合性を確認してください。異常の兆候として、ファイル欠損・数値精度ずれ・後続ツールでの読込失敗に注意してください。異常を見つけた場合は、型変換ルール・書込完了状態・保存先ファイル権限を確認する。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: After installing pg_similarity 1.0 (PG15–19), verify data quality and integrity by evaluate similarity functions against fixed reference string pairs to verify stable score ranges. Watch for anomaly signs such as unexpected score shifts, missed duplicate matches, or rising false-positive rates. If an anomaly appears, triage by confirm text normalization steps, selected similarity algorithm, and input encoding consistency.
- **JA**: pg_similarity 1.0（対応: PG15–19）の導入後は、固定参照文字列ペアで類似度関数を実行しスコア安定性を確認することでデータ品質・整合性を確認してください。異常の兆候として、スコア変動・重複検知漏れ・誤検知率の上昇に注意してください。異常を見つけた場合は、文字列正規化手順・選択アルゴリズム・文字コード整合性を確認する。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: After installing pg_stat_kcache 2.3.2 (PG15–19), verify data quality and integrity by confirm collected resource metrics appear continuously and align directionally with known workload bursts. Watch for anomaly signs such as flatlined zero values, missing intervals, or implausible resource spikes. If an anomaly appears, triage by check extension load status, stats reset events, and host-level sampling continuity.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の導入後は、資源統計が継続取得され、既知の負荷変動と整合する方向で推移するか確認することでデータ品質・整合性を確認してください。異常の兆候として、値の長期間ゼロ固定・欠測区間・不自然なスパイクに注意してください。異常を見つけた場合は、拡張ロード状態・統計リセット有無・ホスト側収集継続性を確認する。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: After installing pg_statsinfo 18.0 (PG18), verify data quality and integrity by verify snapshot timestamps, monitored-metric completeness, and report totals match live catalog views. Watch for anomaly signs such as skipped snapshots, blank metric columns, or inconsistent instance totals. If an anomaly appears, triage by inspect snapshot job status, repository free space, and recent service restart logs.
- **JA**: pg_statsinfo 18.0（対応: PG18）の導入後は、スナップショット時刻・指標欠損の有無・レポート値が現行ビューと整合するか確認することでデータ品質・整合性を確認してください。異常の兆候として、取得スキップ・指標列の空白・インスタンス合計値の不整合に注意してください。異常を見つけた場合は、取得ジョブ状態・格納先空き容量・直近サービス再起動ログを確認する。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: After installing pg_tokenizer 0.1.1 (PG15–18), verify data quality and integrity by inspect tokenized outputs on fixed sample documents and verify downstream index alignment. Watch for anomaly signs such as empty token arrays, unexpected character stripping, or index-to-source mismatch. If an anomaly appears, triage by review preprocessing rule changes, encoding handling, and pipeline rebuild order.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の導入後は、固定サンプル文書でトークン化結果と後続検索索引の整合を確認することでデータ品質・整合性を確認してください。異常の兆候として、空トークン配列・想定外の文字欠落・元文書と索引の不一致に注意してください。異常を見つけた場合は、前処理ルール変更・文字コード処理・パイプライン再構築順序を確認する。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: After installing pg_uuidv7 1.8.0 (PG15–19), verify data quality and integrity by verify generated UUIDv7 values parse validly, remain unique, and reflect expected time ordering. Watch for anomaly signs such as duplicate key errors, out-of-order timestamp prefixes, or malformed string representations. If an anomaly appears, triage by check host clock synchronization, insert-path defaults, and replica/staging version parity.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の導入後は、生成された UUIDv7 の形式妥当性・一意性・時刻順の並びを確認することでデータ品質・整合性を確認してください。異常の兆候として、キー重複エラー・時刻プレフィックス逆転・不正形式文字列に注意してください。異常を見つけた場合は、ホスト時刻同期・挿入時の既定式・検証／レプリカ版一致を確認する。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: After installing sqlite_fdw 2.5.0 (PG18), verify data quality and integrity by compare row counts, primary keys, and sample values between the SQLite source file and foreign table. Watch for anomaly signs such as stale reads, missing newly written rows, or data-type coercion anomalies. If an anomaly appears, triage by verify source-file lock/sync state, FDW option mapping, and OS read/write permissions.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の導入後は、SQLite 元ファイルと外部テーブル間で件数・主キー・代表値を突合することでデータ品質・整合性を確認してください。異常の兆候として、古い値の参照・新規行欠落・型変換異常に注意してください。異常を見つけた場合は、元ファイルのロック／同期状態・FDW オプション・OS 権限を確認する。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: After installing vectorscale 0.9.1 (PG15–18), verify data quality and integrity by run fixed benchmark queries to verify embedding dimensions, non-null integrity, and expected nearest-neighbor recall. Watch for anomaly signs such as degraded recall, missing rows after index build, or dimension-mismatch errors. If an anomaly appears, triage by validate source embedding pipeline output, index rebuild completion, and query-time parameter alignment.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の導入後は、固定ベンチマーク検索で次元数整合・NULL 異常有無・近傍検索精度を確認することでデータ品質・整合性を確認してください。異常の兆候として、検索精度低下・索引作成後の行欠落・次元不一致エラーに注意してください。異常を見つけた場合は、埋め込み生成元の出力・索引再構築完了・検索時パラメータを確認する。

## zhparser (`2.3` / `PG15–19`)

- **EN**: After installing zhparser 2.3 (PG15–19), verify data quality and integrity by check SCWS segmentation and full-text search results on a curated Chinese phrase suite. Watch for anomaly signs such as corrupted segmentation, missing known hits, or inconsistent search ranking after updates. If an anomaly appears, triage by verify SCWS dictionary integrity, parser configuration bindings, and reindex completion.
- **JA**: zhparser 2.3（対応: PG15–19）の導入後は、選定済み中国語フレーズ群で SCWS 分割と全文検索結果を確認することでデータ品質・整合性を確認してください。異常の兆候として、分割崩れ・既知ヒットの欠落・更新後の順位変動に注意してください。異常を見つけた場合は、SCWS 辞書整合性・パーサー設定紐付け・索引再作成完了を確認する。
