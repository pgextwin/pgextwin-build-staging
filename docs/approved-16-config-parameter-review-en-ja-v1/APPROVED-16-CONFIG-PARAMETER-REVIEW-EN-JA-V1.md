# Approved 16 Extensions: Configuration & Parameter Review Cards (EN/JA)

- **Overlap check**: Checked open draft PRs (`#1945`–`#2012`, 100 open PRs queried); 0 matches for config/parameter/GUC/tuning review cards (`conf` hits were `#1954`/`#1955` "confirmed" packs only).
- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no unverified parameter names, default values, or numeric recommendations asserted; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: When reviewing configuration or parameters for hll 2.21 (PG18), focus on sketch precision, accuracy trade-offs, and aggregation settings. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on existing stored sketches and historical rollup comparability. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: hll 2.21（対応: PG18）の設定・パラメータ見直しでは、スケッチ精度・誤差と集計関連設定 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 既存スケッチデータおよび過去集計結果との比較整合性 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: When reviewing configuration or parameters for icu_ext 1.11.0 (PG18), focus on locale, collation, and case-conversion configuration choices. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on indexes, sort orders, and query filters depending on collation rules. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: icu_ext 1.11.0（対応: PG18）の設定・パラメータ見直しでは、ロケール・照合順序・大文字小文字変換の設定 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 照合規則に依存する索引・並び替え・検索条件 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: When reviewing configuration or parameters for odbc_fdw 0.5.2.3 (rev 2) (PG15–19), focus on foreign-server connection options, timeout behavior, and driver settings. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on all foreign tables and scheduled integration jobs using that server definition. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の設定・パラメータ見直しでは、外部サーバ接続オプション・タイムアウト・ドライバ設定 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 当該サーバ定義を参照する全外部テーブル・定期連携ジョブ への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: When reviewing configuration or parameters for pg_graphql 1.6.3 (PG15–18), focus on schema-exposure settings and API query-behavior options. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on external GraphQL clients relying on exposed types and pagination behavior. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の設定・パラメータ見直しでは、スキーマ公開設定と API クエリ動作オプション を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 公開型やページング仕様に依存する外部 GraphQL クライアント への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: When reviewing configuration or parameters for pg_hashids 1.2.1 (PG18), focus on encoding configuration choices such as alphabet/salt/length policies. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on backward compatibility of previously issued external IDs and links. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_hashids 1.2.1（対応: PG18）の設定・パラメータ見直しでは、アルファベット・ソルト・最小長などのエンコード設定方針 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 発行済み外部ID・リンクの後方互換性 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: When reviewing configuration or parameters for pg_jieba 2.0.1 (PG15–19), focus on text-search configuration options and custom dictionary selection. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on existing tsvector indexes and Chinese search ranking consistency. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の設定・パラメータ見直しでは、全文検索設定オプションおよびカスタム辞書の選択 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 既存 tsvector 索引と中国語検索ランキングの整合性 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: When reviewing configuration or parameters for pg_jsonschema 0.3.4 (PG15–18), focus on JSON validation rules and constraint enforcement posture. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on existing rows and application write paths that must satisfy updated rules. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の設定・パラメータ見直しでは、JSON 検証ルールおよび制約適用方針 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 既存行および更新後ルールを満たす必要があるアプリ書込経路 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: When reviewing configuration or parameters for pg_parquet 0.6.2 (PG18), focus on storage-location options, format settings, and export/import behavior. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on downstream analytics jobs reading newly written Parquet files. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_parquet 0.6.2（対応: PG18）の設定・パラメータ見直しでは、保存先オプション・フォーマット設定・入出力動作 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 新規出力された Parquet ファイルを読み込む後続分析ジョブ への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: When reviewing configuration or parameters for pg_similarity 1.0 (PG15–19), focus on similarity scoring thresholds and algorithm selection per workload. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on matching precision, false-positive rates, and ranking consumers. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_similarity 1.0（対応: PG15–19）の設定・パラメータ見直しでは、ワークロード別の類似度閾値およびアルゴリズム選択 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 一致精度・誤検知率およびランキング利用機能 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: When reviewing configuration or parameters for pg_stat_kcache 2.3.2 (PG15–19), focus on statistics-collection scope and sampling/retention settings. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on monitoring dashboards, alert baselines, and collection overhead. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の設定・パラメータ見直しでは、統計収集対象範囲およびサンプリング／保持設定 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 監視ダッシュボード・アラート基準値・収集負荷 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: When reviewing configuration or parameters for pg_statsinfo 18.0 (PG18), focus on snapshot interval, retention, and logging-integration parameters. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on repository storage growth and operational reporting continuity. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_statsinfo 18.0（対応: PG18）の設定・パラメータ見直しでは、スナップショット間隔・保持期間・ログ連携パラメータ を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 格納先容量の増減および運用レポートの継続性 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: When reviewing configuration or parameters for pg_tokenizer 0.1.1 (PG15–18), focus on tokenization pipeline definitions and preprocessing rules. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on stored token representations and downstream search indexes. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の設定・パラメータ見直しでは、トークン化パイプライン定義および前処理ルール を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 保存済みトークン表現および後続検索索引 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: When reviewing configuration or parameters for pg_uuidv7 1.8.0 (PG15–19), focus on default key-generation posture and column/index configuration choices. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on application insert paths, sort assumptions, and replica consistency. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の設定・パラメータ見直しでは、既定キー生成方針および列・索引構成の選択 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として アプリ挿入経路・順序前提・レプリカ整合性 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: When reviewing configuration or parameters for sqlite_fdw 2.5.0 (PG18), focus on foreign-server path options, read/write mode, and access controls. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on concurrent readers, source SQLite file locking, and sync jobs. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の設定・パラメータ見直しでは、外部サーバのパス指定・参照／更新モード・アクセス設定 を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 同時参照・SQLite ファイルロック・同期ジョブ への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: When reviewing configuration or parameters for vectorscale 0.9.1 (PG15–18), focus on vector index build parameters and query-time search options. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on index rebuild time, memory/disk footprint, and recall vs. latency balance. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の設定・パラメータ見直しでは、ベクトル索引構築パラメータおよび検索時オプション を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 索引再構築時間・メモリ／ディスク消費・精度と応答の均衡 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: When reviewing configuration or parameters for zhparser 2.3 (PG15–19), focus on SCWS parser configuration options and custom dictionary bindings. Before making any change, record current active settings and confirm whether a session-level, database-level, or restart-required scope applies. Assess blast radius on existing Chinese full-text indexes and search-result consistency. After applying the change, verify expected behavior against a baseline check. Rollback precondition: keep the exact prior setting values recorded so you can restore them cleanly if needed. Caution: do not assume unverified parameter names, defaults, or recommended numeric values.
- **JA**: zhparser 2.3（対応: PG15–19）の設定・パラメータ見直しでは、SCWS パーサー設定オプションおよびカスタム辞書紐付け を観点とします。変更前に現在の有効設定値を記録し、セッション単位・DB単位・再起動要否のいずれの適用範囲かを確認してください。影響範囲として 既存中国語全文検索索引と検索結果の整合性 への波及を見極めてください。変更後はベースライン確認に対して想定通りの挙動になっているかを検証してください。戻し方の前提: 必要に応じて元へ戻せるよう、変更前の設定値を正確に記録しておいてください。注意点: 未検証のパラメータ名・既定値・推奨数値を断定しないでください。
