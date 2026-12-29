# Approved 16 Extensions: Replication & HA Failover Check Cards (EN/JA)

Pivoted from overlapping backup/restore request (`#1993` `93fc854b2713166e65bcb2e8d6233f23626c5fc6`).
Covers standby parity checks, post-promotion verification criteria, and common failover risks for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: Before any replication switchover or HA failover involving hll 2.21 (PG18), confirm matching hll binary and extension version on both primary and standby nodes. Pass criterion after promotion: verify that read-only rollup estimates on the promoted standby match pre-failover counts. Watch for failover risks such as version skew across replicas causing aggregate or load failures after switchover.
- **JA**: hll 2.21（対応: PG18）を含むレプリケーション切替・HA フェイルオーバー前は、プライマリ・スタンバイ両ノードでの hll バイナリ・拡張版の一致 を確認してください。昇格後の合格基準: 昇格後スタンバイで参照系集計値が切替前と一致すること。注意点（リスク）: レプリカ間の版ズレによる切替後の集計・読込エラー に備えて事前確認してください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: Before any replication switchover or HA failover involving icu_ext 1.11.0 (PG18), confirm identical ICU collation libraries and OS locale levels on primary and standby. Pass criterion after promotion: verify that sorted text queries and index lookups on the promoted node behave identically. Watch for failover risks such as collation mismatch causing silent sort drift or index corruption warnings.
- **JA**: icu_ext 1.11.0（対応: PG18）を含むレプリケーション切替・HA フェイルオーバー前は、プライマリ・スタンバイ間の ICU 照合ライブラリ・OS ロケール版の一致 を確認してください。昇格後の合格基準: 昇格ノードで並び替えクエリ・索引検索が切替前と同一に動作すること。注意点（リスク）: 照合順序不一致による並び順異常や索引不整合警告 に備えて事前確認してください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: Before any replication switchover or HA failover involving odbc_fdw 0.5.2.3 (rev 2) (PG15–19), confirm matching Windows ODBC drivers, DSN entries, and network reachability from every standby host. Pass criterion after promotion: verify that foreign-table read/write paths succeed cleanly after promoting the standby. Watch for failover risks such as missing DSN or firewall block on the standby host breaking external integrations after failover.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）を含むレプリケーション切替・HA フェイルオーバー前は、全スタンバイホスト上の Windows ODBC ドライバ・DSN・ネットワーク疎通の一致 を確認してください。昇格後の合格基準: 昇格後に外部テーブルの参照／更新経路が問題なく疎通すること。注意点（リスク）: スタンバイ側の DSN 欠落・通信遮断による切替後の外部連携停止 に備えて事前確認してください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: Before any replication switchover or HA failover involving pg_graphql 1.6.3 (PG15–18), confirm matching pg_graphql extension binaries and API-gateway routing targets across nodes. Pass criterion after promotion: verify that GraphQL introspection and core queries return consistent results on the promoted primary. Watch for failover risks such as stale client routing or version mismatch triggering missing-field API errors.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）を含むレプリケーション切替・HA フェイルオーバー前は、ノード間の pg_graphql 拡張一致と API ゲートウェイ切替先の整合 を確認してください。昇格後の合格基準: 昇格プライマリでスキーマ取得と主要 GraphQL クエリが正常応答すること。注意点（リスク）: 接続先切替漏れや版不一致による API フィールド欠落エラー に備えて事前確認してください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: Before any replication switchover or HA failover involving pg_hashids 1.2.1 (PG18), confirm identical pg_hashids extension versions and consistent encoding configuration on standbys. Pass criterion after promotion: verify that sample ID encode/decode calls produce identical outputs after promotion. Watch for failover risks such as divergent configuration across nodes causing mismatched external ID lookups.
- **JA**: pg_hashids 1.2.1（対応: PG18）を含むレプリケーション切替・HA フェイルオーバー前は、スタンバイ上の pg_hashids 拡張版およびエンコード設定方針の一致 を確認してください。昇格後の合格基準: 昇格後に代表 ID のエンコード／デコード結果が切替前と一致すること。注意点（リスク）: ノード間設定差による外部 ID 参照不一致 に備えて事前確認してください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: Before any replication switchover or HA failover involving pg_jieba 2.0.1 (PG15–19), confirm identical pg_jieba binaries and custom dictionary files synchronized across all standby hosts. Pass criterion after promotion: verify that Chinese full-text search queries return matching hits and rankings after failover. Watch for failover risks such as missing or older dictionaries on the standby yielding divergent search results.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）を含むレプリケーション切替・HA フェイルオーバー前は、全スタンバイホストでの pg_jieba バイナリ・カスタム辞書の同期一致 を確認してください。昇格後の合格基準: 切替後に中国語全文検索が切替前と同じヒット・順位を返すこと。注意点（リスク）: スタンバイ側の辞書欠落・版遅れによる検索結果の差異 に備えて事前確認してください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: Before any replication switchover or HA failover involving pg_jsonschema 0.3.4 (PG15–18), confirm matching pg_jsonschema binaries and replicated constraint definitions on every standby. Pass criterion after promotion: verify that valid JSON inserts succeed and invalid payloads are rejected consistently after promotion. Watch for failover risks such as extension version mismatch breaking write validation immediately upon failover.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）を含むレプリケーション切替・HA フェイルオーバー前は、全スタンバイ上の pg_jsonschema バイナリ・制約定義の一致 を確認してください。昇格後の合格基準: 昇格後に正常 JSON の受理と異常 JSON の拒否が一貫して機能すること。注意点（リスク）: 拡張版不一致による切替直後の書込検証エラー に備えて事前確認してください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: Before any replication switchover or HA failover involving pg_parquet 0.6.2 (PG18), confirm consistent pg_parquet availability and shared or replicated storage paths accessible from standbys. Pass criterion after promotion: verify that export/import jobs can read and write expected Parquet paths on the promoted node. Watch for failover risks such as local-only paths stranded on the old primary causing pipeline failures post-failover.
- **JA**: pg_parquet 0.6.2（対応: PG18）を含むレプリケーション切替・HA フェイルオーバー前は、pg_parquet の一致とスタンバイからの出力先ストレージ疎通 を確認してください。昇格後の合格基準: 昇格ノードで想定 Parquet パスへの入出力処理が正常動作すること。注意点（リスク）: 旧プライマリのローカルパス依存による切替後パイプライン失敗 に備えて事前確認してください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: Before any replication switchover or HA failover involving pg_similarity 1.0 (PG15–19), confirm identical pg_similarity versions installed on both primary and standby instances. Pass criterion after promotion: verify that reference similarity-score queries return stable values after promotion. Watch for failover risks such as library load failure on the standby halting matching or ranking queries.
- **JA**: pg_similarity 1.0（対応: PG15–19）を含むレプリケーション切替・HA フェイルオーバー前は、プライマリ・スタンバイ双方への同一 pg_similarity 版の導入 を確認してください。昇格後の合格基準: 昇格後に参照文字列ペアの類似度スコアが安定して返ること。注意点（リスク）: スタンバイ側ライブラリ読込失敗による照合・検索処理停止 に備えて事前確認してください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: Before any replication switchover or HA failover involving pg_stat_kcache 2.3.2 (PG15–19), confirm matching pg_stat_kcache installation and shared preload/monitoring settings on standbys. Pass criterion after promotion: verify that kernel resource stats views resume collecting cleanly on the newly promoted primary. Watch for failover risks such as monitoring dashboards going blank after failover due to missing extension setup on the standby.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）を含むレプリケーション切替・HA フェイルオーバー前は、スタンバイ側の pg_stat_kcache 導入および監視設定の一致 を確認してください。昇格後の合格基準: 新プライマリでカーネル資源統計ビューの収集が正常再開すること。注意点（リスク）: スタンバイ側設定漏れによる切替後の監視データ欠損 に備えて事前確認してください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: Before any replication switchover or HA failover involving pg_statsinfo 18.0 (PG18), confirm matching pg_statsinfo versions, snapshot schedules, and log-path readiness on standby nodes. Pass criterion after promotion: verify that periodic snapshot jobs start cleanly and record new primary metrics post-promotion. Watch for failover risks such as stale old-primary monitoring bindings leaving gaps in post-failover operational reports.
- **JA**: pg_statsinfo 18.0（対応: PG18）を含むレプリケーション切替・HA フェイルオーバー前は、スタンバイノードでの pg_statsinfo 版・収集計画・ログ経路の整備 を確認してください。昇格後の合格基準: 昇格後に定期スナップショット処理が新プライマリ指標を正常記録すること。注意点（リスク）: 旧プライマリ向け監視設定残存による切替後の運用レポート欠測 に備えて事前確認してください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: Before any replication switchover or HA failover involving pg_tokenizer 0.1.1 (PG15–18), confirm matching pg_tokenizer binaries and synchronized pipeline configuration across all standbys. Pass criterion after promotion: verify that tokenization functions produce consistent outputs on sample text after switchover. Watch for failover risks such as unreplicated rule or library differences causing index-build failures on the new primary.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）を含むレプリケーション切替・HA フェイルオーバー前は、全スタンバイ間での pg_tokenizer バイナリ・パイプライン設定の同期 を確認してください。昇格後の合格基準: 切替後にサンプル文書のトークン化結果が切替前と一致すること。注意点（リスク）: 未同期の規則・ライブラリ差による新プライマリでの索引構築失敗 に備えて事前確認してください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: Before any replication switchover or HA failover involving pg_uuidv7 1.8.0 (PG15–19), confirm identical pg_uuidv7 versions and synchronized system clocks across primary and standby hosts. Pass criterion after promotion: verify that UUIDv7 generation produces valid, unique, time-ordered keys after promotion. Watch for failover risks such as clock skew on the promoted host producing out-of-order UUIDv7 timestamp prefixes.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）を含むレプリケーション切替・HA フェイルオーバー前は、プライマリ・スタンバイ間の pg_uuidv7 版一致およびホスト時刻同期 を確認してください。昇格後の合格基準: 昇格後に妥当・一意・時刻順の UUIDv7 キーが生成されること。注意点（リスク）: 昇格ホストの時刻ズレによる UUIDv7 時刻プレフィックス逆転 に備えて事前確認してください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: Before any replication switchover or HA failover involving sqlite_fdw 2.5.0 (PG18), confirm matching sqlite_fdw binaries and accessible SQLite source-file copies or shared mounts on standbys. Pass criterion after promotion: verify that foreign-table reads succeed and file locks behave cleanly on the promoted node. Watch for failover risks such as inaccessible local SQLite file paths breaking queries right after failover.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）を含むレプリケーション切替・HA フェイルオーバー前は、スタンバイ上の sqlite_fdw 一致と SQLite 元ファイル／共有領域への疎通 を確認してください。昇格後の合格基準: 昇格ノードで外部テーブル参照が成功しファイルロック異常がないこと。注意点（リスク）: ローカル SQLite パス非共有による切替直後の参照エラー に備えて事前確認してください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: Before any replication switchover or HA failover involving vectorscale 0.9.1 (PG15–18), confirm matching vectorscale versions and comparable memory/CPU sizing on standby nodes. Pass criterion after promotion: verify that vector index queries hit expected latency and recall levels after promotion. Watch for failover risks such as under-sized standbys suffering severe latency spikes or OOM right after taking primary traffic.
- **JA**: vectorscale 0.9.1（対応: PG15–18）を含むレプリケーション切替・HA フェイルオーバー前は、スタンバイノードでの vectorscale 版一致とメモリ／CPU サイジング確保 を確認してください。昇格後の合格基準: 昇格後のベクトル検索が想定応答時間・精度水準を満たすこと。注意点（リスク）: スタンバイ容量不足による切替直後の応答悪化・メモリ不足 に備えて事前確認してください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: Before any replication switchover or HA failover involving zhparser 2.3 (PG15–19), confirm identical zhparser binaries and synchronized SCWS dictionary files on primary and standby hosts. Pass criterion after promotion: verify that Chinese full-text search queries return identical hits and rankings on the promoted primary. Watch for failover risks such as dictionary drift on the standby causing broken segmentation after switchover.
- **JA**: zhparser 2.3（対応: PG15–19）を含むレプリケーション切替・HA フェイルオーバー前は、プライマリ・スタンバイ間の zhparser バイナリおよび SCWS 辞書の同期 を確認してください。昇格後の合格基準: 昇格プライマリで中国語全文検索が切替前と同一の結果・順位を返すこと。注意点（リスク）: スタンバイ側の辞書差異による切替後の分割崩れ に備えて事前確認してください。
