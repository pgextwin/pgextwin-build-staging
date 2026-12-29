# Approved 16 Extensions: SLO & Alert Design Check Cards (EN/JA)

Pivoted from overlapping migration/compatibility request (`#1949` `fe669dd936787c9561c205c3395a75827124307`, `#2014` `fa23b2dea153230ce9c8acf021324ed3437d9171`, `#1988` `219cc63e8cb95ae5b382611094df83ec50eb9128`).
Covers workload-aligned SLO indicators, alert triggers, and noise-reduction guidance for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no fabricated numeric SLO targets or thresholds; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: When designing SLOs and alerts for hll 2.21 (PG18), measure aggregate rollup completion time and sketch-merge error rate. Trigger alerts on missed rollup deadlines or repeated union/merge query failures. Noise-reduction tip: keep rollup jobs idempotent and avoid paging on transient single-batch retries (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: hll 2.21（対応: PG18）の SLO・アラート設計では、集計ロールアップ完了時間とスケッチ結合エラー率 を主要指標としてください。通知トリガーの例: 集計期限超過や union/merge クエリの連続失敗。誤報抑制のポイント: 一時的な単発再試行で誤報通知せず、冪等な再実行を前提に設計する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: When designing SLOs and alerts for icu_ext 1.11.0 (PG18), measure locale-query latency and collation-related error count. Trigger alerts on unexpected sort/collation errors or sudden query-plan regressions after updates. Noise-reduction tip: pair latency alerts with database collation version tracking rather than raw CPU alone (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: icu_ext 1.11.0（対応: PG18）の SLO・アラート設計では、ロケール依存クエリの応答時間と照合順序エラー件数 を主要指標としてください。通知トリガーの例: 想定外の並び替え・照合順序エラーや更新後の実行計画劣化。誤報抑制のポイント: CPU だけでなく DB 照合順序版の変化と組み合わせて検知する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: When designing SLOs and alerts for odbc_fdw 0.5.2.3 (rev 2) (PG15–19), measure foreign-table query success rate and external-ODBC latency. Trigger alerts on sustained remote connection timeouts or authentication failures. Noise-reduction tip: separate upstream remote-DB outages from local PostgreSQL alerts to reduce noise (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の SLO・アラート設計では、外部テーブル参照成功率と外部 ODBC 接続応答時間 を主要指標としてください。通知トリガーの例: 外部接続タイムアウトの継続や認証失敗の発生。誤報抑制のポイント: 外部 DB 側障害とローカル PostgreSQL 障害を分けて通知設計する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: When designing SLOs and alerts for pg_graphql 1.6.3 (PG15–18), measure GraphQL endpoint availability, error rate, and p95 response latency. Trigger alerts on rising HTTP/API error ratios or sustained latency spikes on core operations. Noise-reduction tip: tag alerts by operation complexity so heavy unindexed queries surface early (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の SLO・アラート設計では、GraphQL エンドポイント可用性・エラー率・応答時間 を主要指標としてください。通知トリガーの例: API エラー率の上昇や主要クエリ応答の継続遅延。誤報抑制のポイント: クエリ種別ごとに計測し高負荷な未索引参照を早期特定する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: When designing SLOs and alerts for pg_hashids 1.2.1 (PG18), measure ID encode/decode error rate and lookup latency on hot paths. Trigger alerts on unexpected decoding failures or sudden format-mismatch spikes. Noise-reduction tip: focus alerts on decode error rates rather than benign low-volume traffic shifts (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_hashids 1.2.1（対応: PG18）の SLO・アラート設計では、ID エンコード／デコードエラー率と高頻度経路の応答時間 を主要指標としてください。通知トリガーの例: デコード失敗の増加や形式不一致の急増。誤報抑制のポイント: 正常な通信量変動ではなくデコードエラー率の変化を重視する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: When designing SLOs and alerts for pg_jieba 2.0.1 (PG15–19), measure Chinese full-text query latency and document-indexing throughput. Trigger alerts on slow indexing backlogs, dictionary load failures, or search timeout spikes. Noise-reduction tip: separate batch reindex duration alerts from online query latency SLOs (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の SLO・アラート設計では、中国語全文検索の応答時間と文書索引更新スループット を主要指標としてください。通知トリガーの例: 索引更新滞留・辞書読込失敗・検索タイムアウト増加。誤報抑制のポイント: 一括再索引の遅延アラートとオンライン検索応答 SLO を分離する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: When designing SLOs and alerts for pg_jsonschema 0.3.4 (PG15–18), measure JSON validation error ratio and validated-write latency. Trigger alerts on abrupt jumps in rejected writes signaling upstream payload drift or schema mismatch. Noise-reduction tip: distinguish expected client validation rejections from extension-level execution errors (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の SLO・アラート設計では、JSON 検証エラー比率と制約付き書込の応答時間 を主要指標としてください。通知トリガーの例: 書込拒否件数の急増（上流データ形式ずれやスキーマ不一致の兆候）。誤報抑制のポイント: 正当な入力検証拒否と拡張実行エラーを別指標で集計する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: When designing SLOs and alerts for pg_parquet 0.6.2 (PG18), measure Parquet export/import job completion rate and processing duration. Trigger alerts on missed pipeline windows, repeated I/O errors, or unreadable output files. Noise-reduction tip: alert on job freshness/completion rather than raw CPU spikes during planned exports (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_parquet 0.6.2（対応: PG18）の SLO・アラート設計では、Parquet 入出力ジョブの完了率と処理所要時間 を主要指標としてください。通知トリガーの例: バッチ期限超過・I/O エラー連続・出力ファイル読込失敗。誤報抑制のポイント: 計画的な出力時の CPU 瞬間値ではなくジョブ完了鮮度で検知する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: When designing SLOs and alerts for pg_similarity 1.0 (PG15–19), measure similarity-query latency and matching-batch completion time. Trigger alerts on runaway matching queries exceeding batch windows or repeated extension errors. Noise-reduction tip: exclude ad-hoc exploratory queries from paging SLOs where possible (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_similarity 1.0（対応: PG15–19）の SLO・アラート設計では、類似度クエリ応答時間と照合バッチ完了時間 を主要指標としてください。通知トリガーの例: 照合クエリの長時間化やバッチ時間超過・連続エラー。誤報抑制のポイント: 可能な限りアドホック検証クエリは定常アラート対象から分離する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: When designing SLOs and alerts for pg_stat_kcache 2.3.2 (PG15–19), measure stats-view freshness and collection continuity across intervals. Trigger alerts on missing collection intervals or prolonged flatlined metrics. Noise-reduction tip: use low-urgency warnings for monitoring gaps unless primary workload is affected (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の SLO・アラート設計では、統計ビューの更新鮮度と取得間隔の継続性 を主要指標としてください。通知トリガーの例: 統計取得の欠測区間や指標の長期間ゼロ固定。誤報抑制のポイント: 本体業務への影響がない限り欠測アラートは低緊急度で通知する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: When designing SLOs and alerts for pg_statsinfo 18.0 (PG18), measure snapshot job success rate and repository free-space headroom. Trigger alerts on consecutive missed snapshots or repository storage approaching team limits. Noise-reduction tip: align alert severity with agreed DBA reporting cycles and retention windows (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_statsinfo 18.0（対応: PG18）の SLO・アラート設計では、スナップショット取得成功率と格納表の空き容量余力 を主要指標としてください。通知トリガーの例: スナップショット連続失敗や格納先容量の上限接近。誤報抑制のポイント: 合意済み DBA レポート周期・保持期間に合わせて通知重要度を決める（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: When designing SLOs and alerts for pg_tokenizer 0.1.1 (PG15–18), measure tokenization pipeline throughput and failure rate per batch. Trigger alerts on growing ingestion lag or repeated tokenization runtime errors. Noise-reduction tip: track lag trend over short bursts to prevent alert fatigue during large backfills (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の SLO・アラート設計では、トークン化パイプラインの処理速度とバッチ失敗率 を主要指標としてください。通知トリガーの例: 取込遅延の蓄積やトークン化エラーの連続発生。誤報抑制のポイント: 大量再取込時の誤報を防ぐため瞬間値ではなく遅延傾向を監視する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: When designing SLOs and alerts for pg_uuidv7 1.8.0 (PG15–19), measure insert latency, key-generation errors, and host clock-sync health. Trigger alerts on duplicate-key spikes, generation errors, or notable clock drift on primary/standby. Noise-reduction tip: pair database alerts with OS time-sync monitoring to catch ordering risks early (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の SLO・アラート設計では、挿入応答時間・キー生成エラー・ホスト時刻同期状態 を主要指標としてください。通知トリガーの例: キー重複急増・生成エラー・プライマリ／スタンバイ時刻ズレ。誤報抑制のポイント: 順序異常の早期検知のため OS 時刻同期監視と併用する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: When designing SLOs and alerts for sqlite_fdw 2.5.0 (PG18), measure foreign-table query success rate and source-file lock-wait incidence. Trigger alerts on repeated lock timeouts or sudden file-access permission failures. Noise-reduction tip: treat planned external SQLite refreshes separately from unplanned access outages (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の SLO・アラート設計では、外部テーブル参照成功率と元ファイルロック待ち発生率 を主要指標としてください。通知トリガーの例: ロックタイムアウト連続やファイル権限エラーの突発発生。誤報抑制のポイント: 計画済みの元ファイル更新と突発的な疎通障害を区別して通知する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: When designing SLOs and alerts for vectorscale 0.9.1 (PG15–18), measure vector search p95 latency, error rate, and index-build completion. Trigger alerts on sustained latency regressions, OOM events, or failed index rebuilds. Noise-reduction tip: separate offline index-build alerts from online user-facing search SLOs (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: vectorscale 0.9.1（対応: PG15–18）の SLO・アラート設計では、ベクトル検索応答時間・エラー率・索引構築完了率 を主要指標としてください。通知トリガーの例: 応答遅延の継続悪化・メモリ不足・索引再構築失敗。誤報抑制のポイント: オフライン索引構築とオンライン検索応答の SLO を分離する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。

## zhparser (`2.3` / `PG15–19`)

- **EN**: When designing SLOs and alerts for zhparser 2.3 (PG15–19), measure Chinese search query latency, error rate, and indexing completion. Trigger alerts on parser/dictionary load failures or sustained search latency increases. Noise-reduction tip: validate dictionary updates in staging before tying search-quality drift to paging (set exact numeric targets per workload instead of assuming unverified defaults).
- **JA**: zhparser 2.3（対応: PG15–19）の SLO・アラート設計では、中国語全文検索の応答時間・エラー率・索引更新完了率 を主要指標としてください。通知トリガーの例: パーサー／辞書読込失敗や検索応答の継続悪化。誤報抑制のポイント: 辞書更新時は検証確認を経てから本番通知閾値を調整する（未検証の固定数値ではなく実負荷に合わせて閾値を合意すること）。
