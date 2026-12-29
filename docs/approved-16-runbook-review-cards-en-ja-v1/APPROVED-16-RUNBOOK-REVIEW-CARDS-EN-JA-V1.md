# Approved 16 Extensions: Runbook & Operational Doc Review Cards (EN/JA)

Pivoted from overlapping capacity/sizing request (`#2018` `ed78463670c159aabde0efc1cd0d94e0649ff566`, `#2011` `32e07fcbcea80b1522ad57233386de0aa254e418`).
Covers periodic review items for keeping team runbooks and operational documentation accurate for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Authoring role**: Gemini App Task draft input.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, rename, visibility change, deletion, billing, new denominator, or new gate.

## hll (`2.21` / `PG18`)

- **EN**: During periodic runbook review for hll 2.21 (PG18), audit rollup schedules, precision-policy notes, and sketch retention steps. Action step: confirm recorded version matches pg_extension.extversion and remove obsolete query snippets. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: hll 2.21（対応: PG18）の運用手順書（Runbook）定期レビューでは、集計スケジュール・精度方針メモ・スケッチ保持手順 を点検してください。確認・更新手順: 台帳上の版数が pg_extension.extversion と一致することを確認し旧クエリ例を整理する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: During periodic runbook review for icu_ext 1.11.0 (PG18), audit collation baselines, OS locale upgrade notes, and sort-test expectations. Action step: verify documented locale rules still reflect active databases after OS patches. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: icu_ext 1.11.0（対応: PG18）の運用手順書（Runbook）定期レビューでは、照合順序基準・OS ロケール更新メモ・並び替え検証前提 を点検してください。確認・更新手順: OS 更新後も記録済みロケール規則が現行 DB 構成と一致するか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: During periodic runbook review for odbc_fdw 0.5.2.3 (rev 2) (PG15–19), audit driver inventory, sanitized DSN references, and remote-DB escalation contacts. Action step: ensure credential-rotation steps and driver-version notes remain current (no raw secrets). Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の運用手順書（Runbook）定期レビューでは、ドライバ一覧・マスク済み DSN 情報・外部 DB 側連絡経路 を点検してください。確認・更新手順: 生秘密情報を含めずに認証更新手順とドライバ版メモを最新化する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: During periodic runbook review for pg_graphql 1.6.3 (PG15–18), audit exposed schema list, client-compatibility notes, and API rollback steps. Action step: confirm schema contracts and query-depth guidance match live GraphQL usage. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の運用手順書（Runbook）定期レビューでは、公開スキーマ一覧・クライアント互換性メモ・API 切戻し手順 を点検してください。確認・更新手順: スキーマ契約・取得深さ指針が現行 GraphQL 利用実態と一致するか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: During periodic runbook review for pg_hashids 1.2.1 (PG18), audit non-secret encoding policy notes, app-library parity notes, and ID-lookup guidance. Action step: verify policy docs contain no raw salts and reflect active API identifier rules. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_hashids 1.2.1（対応: PG18）の運用手順書（Runbook）定期レビューでは、生ソルトを含まないエンコード方針・アプリ側整合メモ・ID 参照指針 を点検してください。確認・更新手順: 手順書に生ソルトが残っておらず現行 ID 規則を反映しているか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: During periodic runbook review for pg_jieba 2.0.1 (PG15–19), audit custom dictionary inventory, node-sync checklist, and reindex steps. Action step: confirm dictionary revision records and search-test phrases match production configs. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の運用手順書（Runbook）定期レビューでは、カスタム辞書一覧・ノード同期手順・索引再作成手順 を点検してください。確認・更新手順: 辞書改訂記録と検索確認語句が本番構成と一致するか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: During periodic runbook review for pg_jsonschema 0.3.4 (PG15–18), audit schema revision ledger, constraint rollout checklist, and rejection-handling notes. Action step: ensure active draft-version notes and error-triage ownership remain up to date. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の運用手順書（Runbook）定期レビューでは、スキーマ改訂台帳・制約適用手順・拒否データ対応メモ を点検してください。確認・更新手順: 使用スキーマ仕様版とエラー切り分け担当の記載を最新化する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: During periodic runbook review for pg_parquet 0.6.2 (PG18), audit storage path conventions, export/import schedules, and downstream consumer contacts. Action step: verify path ownership and archival lifecycle entries reflect current pipeline targets. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_parquet 0.6.2（対応: PG18）の運用手順書（Runbook）定期レビューでは、保存先パス規約・入出力スケジュール・後続利用先一覧 を点検してください。確認・更新手順: パス所有権・保管周期の記載が現行パイプライン先と一致するか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: During periodic runbook review for pg_similarity 1.0 (PG15–19), audit selected algorithm notes, normalization rules, and matching-job schedules. Action step: confirm threshold-review ownership and benchmark pairs remain valid for current data. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_similarity 1.0（対応: PG15–19）の運用手順書（Runbook）定期レビューでは、選択アルゴリズムメモ・文字列正規化規則・照合ジョブ予定 を点検してください。確認・更新手順: 閾値見直し担当と基準テストペアが現行データに適しているか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: During periodic runbook review for pg_stat_kcache 2.3.2 (PG15–19), audit sampling scope notes, dashboard links (internal), and reset-handling notes. Action step: ensure monitoring ownership and alert-routing notes match active SRE rotations. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の運用手順書（Runbook）定期レビューでは、収集対象範囲メモ・社内監視参照先・統計リセット対応メモ を点検してください。確認・更新手順: 監視担当とアラート通知先が現行運用体制と一致するか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: During periodic runbook review for pg_statsinfo 18.0 (PG18), audit snapshot interval settings, repository cleanup steps, and DBA reporting calendar. Action step: confirm retention policy notes and disk-headroom review steps are still accurate. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_statsinfo 18.0（対応: PG18）の運用手順書（Runbook）定期レビューでは、取得間隔設定・格納表整理手順・DBA レポート周期 を点検してください。確認・更新手順: 保持方針と空き容量確認手順の記載に陳腐化がないか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: During periodic runbook review for pg_tokenizer 0.1.1 (PG15–18), audit preprocessing rule records, batch schedule notes, and downstream index mappings. Action step: verify rule revision notes match active search pipelines and remove retired steps. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の運用手順書（Runbook）定期レビューでは、前処理ルール記録・バッチ予定メモ・後続索引対応表 を点検してください。確認・更新手順: ルール改訂メモが現行検索パイプラインと一致するか確認し旧手順を削除する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: During periodic runbook review for pg_uuidv7 1.8.0 (PG15–19), audit key-generation policy, partition lifecycle steps, and clock-sync verification notes. Action step: confirm replica parity notes and default-expression docs match live schema tables. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の運用手順書（Runbook）定期レビューでは、キー生成方針・パーティション運用手順・時刻同期確認メモ を点検してください。確認・更新手順: レプリカ整合メモと既定式記載が現行スキーマと一致するか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: During periodic runbook review for sqlite_fdw 2.5.0 (PG18), audit SQLite source-file locations, access-mode policy, and refresh/lock handling steps. Action step: verify OS permission notes and source-file owner records remain accurate. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の運用手順書（Runbook）定期レビューでは、SQLite 元ファイル配置先・アクセス方針・更新／ロック対応手順 を点検してください。確認・更新手順: OS 権限メモと元ファイル管理担当の記録が最新か確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: During periodic runbook review for vectorscale 0.9.1 (PG15–18), audit embedding dimension contracts, index rebuild windows, and recall-test procedures. Action step: confirm sizing notes and fallback-search instructions reflect current index scale. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の運用手順書（Runbook）定期レビューでは、埋め込み次元契約・索引再構築時間帯・精度検証手順 を点検してください。確認・更新手順: サイジングメモと代替検索手順が現行索引規模と合っているか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: During periodic runbook review for zhparser 2.3 (PG15–19), audit SCWS dictionary update steps, node-sync checks, and search-quality test phrases. Action step: verify dictionary ownership and parser config notes match active Chinese search services. Record review date, reviewer role, and any version/config drift in the team change log without storing secrets or unverified assumptions.
- **JA**: zhparser 2.3（対応: PG15–19）の運用手順書（Runbook）定期レビューでは、SCWS 辞書更新手順・ノード同期確認・検索品質確認語句 を点検してください。確認・更新手順: 辞書管理担当とパーサー設定メモが現行検索サービスと一致するか確認する。秘密情報や未検証の前提を含めず、レビュー日・確認担当ロール・版や設定の差異有無を変更記録として残してください。
