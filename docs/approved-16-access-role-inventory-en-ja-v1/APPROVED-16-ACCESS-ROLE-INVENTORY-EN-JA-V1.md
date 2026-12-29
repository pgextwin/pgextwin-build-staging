# Approved 16 Extensions: Access Privilege & Role Inventory Cards (EN/JA)

- **Overlap check**: Checked open draft PRs (`#1945`–`#2011`, 100 open PRs queried). `#1982` covers security/provenance verification (hashes/commits) and `#1964` covers mechanical registry/grant/feed input rows; 0 overlapping PRs cover PostgreSQL database role & privilege inventory cards.
- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no unverified GRANT syntax or role names asserted; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: During periodic role inventory for hll 2.21 (PG18), review roles calling HyperLogLog aggregation/merge functions or writing sketch tables. Check whether read-only reporting roles hold unnecessary write privileges on sketch tables. Before tightening or revoking any privilege, confirm active reporting queries and ETL jobs that populate sketch columns. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: hll 2.21（対応: PG18）の権限・ロール棚卸しでは、HyperLogLog 集計・結合関数を実行またはスケッチ表へ書き込むロール を確認観点とします。付与範囲の過大化として、参照専用レポートロールにスケッチ表の不要な更新権限が付いていないか を点検してください。不要権限を見直す前提として、スケッチ列を更新する ETL ジョブと参照クエリの一覧 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: During periodic role inventory for icu_ext 1.11.0 (PG18), review roles creating or altering objects with ICU-based collations or locale helpers. Check whether ordinary application roles hold schema-altering or extension-management rights. Before tightening or revoking any privilege, confirm deployment automation roles vs. runtime application roles. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: icu_ext 1.11.0（対応: PG18）の権限・ロール棚卸しでは、ICU 照合順序・ロケール補助機能を利用するオブジェクト作成／変更ロール を確認観点とします。付与範囲の過大化として、一般アプリロールにスキーマ変更や拡張管理の権限が過大付与されていないか を点検してください。不要権限を見直す前提として、デプロイ自動化ロールと実行時アプリロールの分離状況 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: During periodic role inventory for odbc_fdw 0.5.2.3 (rev 2) (PG15–19), review roles owning foreign servers, user mappings, and ODBC foreign tables. Check whether broad PUBLIC or app roles can query external credentials or foreign tables. Before tightening or revoking any privilege, confirm every active integration job and its external-database permission boundary. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の権限・ロール棚卸しでは、外部サーバ・ユーザーマッピング・ODBC 外部テーブルの所有／利用ロール を確認観点とします。付与範囲の過大化として、広範なアプリロールや既定ロールから外部テーブル・接続マッピングへ到達できないか を点検してください。不要権限を見直す前提として、稼働中の外部連携ジョブと接続先 DB の権限境界 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: During periodic role inventory for pg_graphql 1.6.3 (PG15–18), review roles executing GraphQL endpoints and owning exposed schemas/tables. Check whether API-facing roles expose administrative schemas or unintended write paths. Before tightening or revoking any privilege, confirm the approved GraphQL schema contract and row/table access policy. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の権限・ロール棚卸しでは、GraphQL 公開スキーマ／テーブルを所有または API 経由で参照・更新するロール を確認観点とします。付与範囲の過大化として、API 向けロールから管理スキーマや意図しない更新経路が見えていないか を点検してください。不要権限を見直す前提として、承認済み GraphQL スキーマ契約と表単位アクセス方針 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: During periodic role inventory for pg_hashids 1.2.1 (PG18), review roles calling ID encoding/decoding functions and reading lookup tables. Check whether read-only services hold write privileges on tables mapping external IDs. Before tightening or revoking any privilege, confirm all services encoding or resolving historical Hashids identifiers. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_hashids 1.2.1（対応: PG18）の権限・ロール棚卸しでは、ID エンコード／デコード関数や対応表を利用するロール を確認観点とします。付与範囲の過大化として、参照専用サービスが外部ID対応表への更新権限を持っていないか を点検してください。不要権限を見直す前提として、旧 Hashids 識別子を変換・参照する全サービス を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: During periodic role inventory for pg_jieba 2.0.1 (PG15–19), review roles managing Chinese text-search configurations and querying indexed tables. Check whether search-query roles also hold rights to modify search dictionaries or configs. Before tightening or revoking any privilege, confirm separation between search-config maintainers and query consumers. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の権限・ロール棚卸しでは、中国語全文検索設定を管理または索引付きテーブルを検索するロール を確認観点とします。付与範囲の過大化として、検索実行ロールが辞書・全文検索設定の変更権限まで持っていないか を点検してください。不要権限を見直す前提として、検索設定保守ロールと検索参照ロールの分離状態 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: During periodic role inventory for pg_jsonschema 0.3.4 (PG15–18), review roles inserting/updating validated JSON tables or altering schema constraints. Check whether runtime write roles can drop or alter validation constraints. Before tightening or revoking any privilege, confirm application write paths and DBA migration-role ownership. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の権限・ロール棚卸しでは、JSON 検証付きテーブルへの書込ロールおよび制約変更ロール を確認観点とします。付与範囲の過大化として、実行時の書込ロールが検証制約を変更・削除できる状態になっていないか を点検してください。不要権限を見直す前提として、アプリの書込経路と DBA 移行ロールの所有関係 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: During periodic role inventory for pg_parquet 0.6.2 (PG18), review roles invoking Parquet read/write workflows and host-storage access boundaries. Check whether non-data-engineering roles can access external files or staging directories. Before tightening or revoking any privilege, confirm scheduled export/import jobs and storage ownership rules. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_parquet 0.6.2（対応: PG18）の権限・ロール棚卸しでは、Parquet 入出力処理を呼び出すロールと保存先アクセス境界 を確認観点とします。付与範囲の過大化として、データ基盤以外のロールから外部ファイルや出力先へ到達できないか を点検してください。不要権限を見直す前提として、定期入出力ジョブとストレージ側の所有・権限ルール を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: During periodic role inventory for pg_similarity 1.0 (PG15–19), review roles executing similarity functions and writing auxiliary matching tables. Check whether analytical/read roles hold unneeded write rights on matching tables. Before tightening or revoking any privilege, confirm active deduplication or search-ranking jobs depending on the extension. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_similarity 1.0（対応: PG15–19）の権限・ロール棚卸しでは、類似度関数を実行または照合補助表を更新するロール を確認観点とします。付与範囲の過大化として、分析・参照ロールに照合補助表の不要な更新権限が付いていないか を点検してください。不要権限を見直す前提として、当該拡張に依存する名寄せ・検索順位付けジョブ を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: During periodic role inventory for pg_stat_kcache 2.3.2 (PG15–19), review monitoring/SRE roles reading kernel query-resource statistics views. Check whether general application roles can inspect cluster-wide query resource stats. Before tightening or revoking any privilege, confirm which monitoring accounts and dashboards depend on stats reads. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の権限・ロール棚卸しでは、カーネル資源統計ビューを参照する監視・SRE ロール を確認観点とします。付与範囲の過大化として、一般アプリロールからクラスタ全体のクエリ資源統計が閲覧できないか を点検してください。不要権限を見直す前提として、統計参照に依存する監視アカウント・ダッシュボード一覧 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: During periodic role inventory for pg_statsinfo 18.0 (PG18), review DBA/operations roles reading snapshot repositories and running collection tasks. Check whether non-operations roles hold write/truncate rights on repository tables. Before tightening or revoking any privilege, confirm scheduled snapshot jobs and agreed operational access tiers. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_statsinfo 18.0（対応: PG18）の権限・ロール棚卸しでは、スナップショット格納表の参照や収集タスク実行を行う DBA・運用ロール を確認観点とします。付与範囲の過大化として、運用外ロールに格納表の更新・削除権限が付いていないか を点検してください。不要権限を見直す前提として、定期スナップショット処理と合意済み運用アクセス区分 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: During periodic role inventory for pg_tokenizer 0.1.1 (PG15–18), review roles configuring tokenization pipelines and reading tokenized output tables. Check whether query-only roles can alter pipeline definitions or overwrite token tables. Before tightening or revoking any privilege, confirm pipeline maintainers vs. downstream search consumers. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の権限・ロール棚卸しでは、トークン化パイプライン設定ロールと結果表参照ロール を確認観点とします。付与範囲の過大化として、参照専用ロールがパイプライン定義変更や結果表上書きを行えないか を点検してください。不要権限を見直す前提として、パイプライン保守担当と後続検索利用者の境界 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: During periodic role inventory for pg_uuidv7 1.8.0 (PG15–19), review roles generating UUIDv7 keys and managing tables/partitions using them. Check whether routine app roles hold excessive DDL rights on partitioned key tables. Before tightening or revoking any privilege, confirm insert/migration workflows and primary-key default expressions. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の権限・ロール棚卸しでは、UUIDv7 キーを生成するロールおよび該当テーブル・パーティション管理ロール を確認観点とします。付与範囲の過大化として、通常アプリロールがパーティション表に対し過大な DDL 権限を持っていないか を点検してください。不要権限を見直す前提として、挿入・移行フローと主キー既定値式の利用状況 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: During periodic role inventory for sqlite_fdw 2.5.0 (PG18), review roles accessing SQLite foreign tables and their host file-path mappings. Check whether unintended roles can read or write referenced SQLite files via FDW. Before tightening or revoking any privilege, confirm data-sync owners and OS-level file permission alignment. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の権限・ロール棚卸しでは、SQLite 外部テーブルおよびホスト側ファイルパス定義へアクセスするロール を確認観点とします。付与範囲の過大化として、意図しないロールが FDW 経由で SQLite ファイルへ読み書きできないか を点検してください。不要権限を見直す前提として、データ連携担当と OS 側ファイル権限の整合状況 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: During periodic role inventory for vectorscale 0.9.1 (PG15–18), review ML/app roles writing embeddings, querying vector indexes, and running builds. Check whether query-serving roles also hold index-rebuild or table-drop privileges. Before tightening or revoking any privilege, confirm separation between batch embedding writers and online query readers. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の権限・ロール棚卸しでは、埋め込み書込・ベクトル検索・索引作成を行う ML／アプリロール を確認観点とします。付与範囲の過大化として、検索提供ロールが索引再作成や表削除の権限まで持っていないか を点検してください。不要権限を見直す前提として、バッチ書込ロールとオンライン検索ロールの分離状態 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: During periodic role inventory for zhparser 2.3 (PG15–19), review roles maintaining SCWS text-search settings and querying Chinese search tables. Check whether end-user/app query roles can modify SCWS dictionary or parser configs. Before tightening or revoking any privilege, confirm dictionary maintainers vs. runtime search service accounts. After adjusting grants, verify legitimate workflows continue cleanly and no unintended broad access remains. Caution: do not assume unverified default privilege specifications across environments.
- **JA**: zhparser 2.3（対応: PG15–19）の権限・ロール棚卸しでは、SCWS 全文検索設定を保守するロールおよび中国語検索表を参照するロール を確認観点とします。付与範囲の過大化として、エンドユーザー・アプリ参照ロールが SCWS 辞書・パーサー設定を変更できないか を点検してください。不要権限を見直す前提として、辞書保守ロールと実行時検索サービスアカウントの境界 を事前に確認してください。見直し後は、正規の処理が問題なく動作し意図しない広域アクセスが残っていないことを確認してください。注意点: 環境差のある既定権限仕様や未検証の手順を一律に断定しないでください。
