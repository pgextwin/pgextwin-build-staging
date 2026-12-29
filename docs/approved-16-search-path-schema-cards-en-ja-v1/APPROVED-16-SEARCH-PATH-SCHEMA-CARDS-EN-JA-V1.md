# Approved 16 search_path, Schema Placement & Object Qualification Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 search_path・スキーマ配置・オブジェクト修飾確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-search-path-schema-cards-en-ja-v1`
- **Pivot Note**: Requested theme `接続プール・セッション数・待機キュー確認カード` overlaps existing PR `#2029` (`c02c6bdee3ca0a249686458174c7e3add2058f17`, `rehearsal/approved-16-connection-pool-session-cards-en-ja-v1`), so this draft switches to the uncovered theme `search_path・スキーマ配置・オブジェクト修飾` (0 hits across `#1945`–`#2069`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **Schema placement**: Confirm whether hll is installed into a dedicated extensions schema or public according to cluster policy, and document the chosen schema.
- **Qualification impact**: Unqualified hll type names, functions, and union operators require the hll schema to appear in search_path; otherwise qualify objects explicitly.
- **Shadowing & security risk**: Restrict CREATE privileges on the schema holding hll so untrusted roles cannot shadow hll helper functions.
- **Operational guidance**: Set explicit search_path on SECURITY DEFINER functions that call hll routines, and keep schema placement identical across staging and production.
- **Verification items**:
  - Verify pg_extension confirms the expected schema for hll.
  - Test hll queries under a role with a minimal restricted search_path.
  - Confirm SECURITY DEFINER routines using hll pin a safe search_path.

### JA
- **スキーマ配置**: クラスタ方針に従いhllを専用extensionsスキーマまたはpublicのどちらへ配置するか確認し、文書化します。
- **オブジェクト修飾の影響**: 非修飾のhll型・関数・結合演算子を利用するにはsearch_pathに配置スキーマを含める必要があり、含めない場合は明示修飾します。
- **シャドーイング・セキュリティリスク**: 非信頼ロールがhll補助関数をシャドーイングできないよう、配置スキーマのCREATE権限を制限します。
- **運用指針**: hllを呼ぶSECURITY DEFINER関数には安全なsearch_pathを明示固定し、ステージングと本番で配置スキーマを統一します。
- **検証項目**:
  - pg_extensionでhllの配置スキーマが想定どおりか確認する。
  - 最小search_pathのロールでhllクエリが正常動作することを確認する。
  - hll利用のSECURITY DEFINER関数が安全なsearch_pathを固定していることを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **Schema placement**: Install icu_ext in a documented schema consistent with cluster extension conventions.
- **Qualification impact**: Collation and locale helper functions resolve through search_path; explicit schema qualification avoids ambiguity inside views and triggers.
- **Shadowing & security risk**: Prevent untrusted object creation inside the icu_ext schema to avoid hijacking collation or string transformation calls.
- **Operational guidance**: Pin search_path inside custom functions/triggers relying on icu_ext and verify identical schema names across replicas and restored environments.
- **Verification items**:
  - Verify pg_extension records the intended schema for icu_ext.
  - Confirm queries referencing icu_ext work with restricted search_path settings.
  - Check views and triggers qualify icu_ext helpers cleanly.

### JA
- **スキーマ配置**: クラスタの拡張配置規約に沿って、icu_extを文書化されたスキーマへ導入します。
- **オブジェクト修飾の影響**: 照合順序・ロケール補助関数はsearch_pathで解決されるため、ビューやトリガー内では明示修飾して曖昧さを避けます。
- **シャドーイング・セキュリティリスク**: 照合・文字列変換呼び出しの乗っ取りを防ぐため、icu_ext配置スキーマへの非信頼CREATE権限を排除します。
- **運用指針**: icu_extを利用する独自関数・トリガーでsearch_pathを固定し、レプリカや復元環境でもスキーマ名を一致させます。
- **検証項目**:
  - pg_extensionでicu_extの配置スキーマが想定どおりか確認する。
  - 制限付きsearch_pathでicu_ext参照クエリが動作することを確認する。
  - ビュー／トリガー内のicu_ext呼び出しが適切に修飾されていることを確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **Schema placement**: Keep the odbc_fdw extension in the approved extensions schema and place foreign tables in a dedicated integration schema separate from core app tables.
- **Qualification impact**: Separating foreign tables into their own schema clarifies naming and prevents accidental joins or search_path collisions with local tables.
- **Shadowing & security risk**: Restrict USAGE and CREATE on the foreign-table schema and integration views so unprivileged roles cannot redirect queries through spoofed objects.
- **Operational guidance**: Qualify foreign table references explicitly in ETL scripts and SQL views, and document search_path requirements for batch roles.
- **Verification items**:
  - Confirm foreign tables live in a dedicated schema distinct from core local tables.
  - Verify ETL scripts reference foreign tables with explicit schema names.
  - Check non-integration roles lack unintended USAGE on foreign schemas.

### JA
- **スキーマ配置**: odbc_fdw本体は承認済み拡張スキーマへ配置し、外部テーブルは業務本体表と分けた専用連携スキーマへ配置します。
- **オブジェクト修飾の影響**: 外部テーブルを専用スキーマへ分けることで命名が明確になり、search_pathによるローカル表との意図しない衝突を防げます。
- **シャドーイング・セキュリティリスク**: 外部テーブルスキーマおよび連携ビューのUSAGE／CREATE権限を絞り、偽装オブジェクト経由の誘導を防ぎます。
- **運用指針**: ETLスクリプトやSQLビューでは外部テーブルを明示修飾し、バッチロールのsearch_path要件を文書化します。
- **検証項目**:
  - 外部テーブルが業務ローカル表と分離された専用スキーマにあることを確認する。
  - ETLスクリプトが外部テーブルをスキーマ修飾で参照していることを確認する。
  - 非連携ロールに不要な外部スキーマUSAGEがないことを確認する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **Schema placement**: Verify the schema holding pg_graphql objects matches deployment standards and note which application schemas are exposed to GraphQL.
- **Qualification impact**: GraphQL schema exposure depends on schema visibility and grants; changing search_path alone does not replace explicit schema qualification or permission boundaries.
- **Shadowing & security risk**: Keep internal/admin schemas out of exposed GraphQL paths and lock down CREATE on schemas referenced by GraphQL resolvers.
- **Operational guidance**: Document exposed vs internal schemas explicitly and verify role search_path matches API gateway assumptions after migrations.
- **Verification items**:
  - Verify pg_graphql installs into the expected schema across environments.
  - Confirm API roles resolve only intended application schemas.
  - Check internal schemas are excluded from GraphQL exposure.

### JA
- **スキーマ配置**: pg_graphqlの配置スキーマが運用標準と一致しているか確認し、GraphQL公開対象とするアプリスキーマを明記します。
- **オブジェクト修飾の影響**: GraphQL公開範囲はスキーマ可視性と権限に依存し、search_path変更だけでは明示修飾や権限境界の代替になりません。
- **シャドーイング・セキュリティリスク**: 内部／管理スキーマを公開対象から外し、リゾルバが参照するスキーマのCREATE権限を厳格に制限します。
- **運用指針**: 公開／非公開スキーマを明示管理し、移行後にAPIロールのsearch_pathとゲートウェイ想定が一致するか確認します。
- **検証項目**:
  - 環境間でpg_graphqlの配置スキーマが一致していることを確認する。
  - APIロールが意図したアプリスキーマのみ解決することを確認する。
  - 内部スキーマがGraphQL公開対象に含まれていないことを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **Schema placement**: Place pg_hashids in the standard extensions schema according to cluster convention.
- **Qualification impact**: Applications calling id_encode/id_decode without qualification need that schema in search_path; otherwise call with explicit schema prefix.
- **Shadowing & security risk**: Restrict CREATE on the pg_hashids schema so no untrusted role can define conflicting id_encode/id_decode overloads.
- **Operational guidance**: Pin search_path in SQL functions/views that invoke Hashids routines and keep schema layout identical across environments.
- **Verification items**:
  - Verify pg_extension shows the expected schema for pg_hashids.
  - Test id_encode/id_decode under application roles with restricted search_path.
  - Confirm no duplicate or shadowing id_encode functions exist in public.

### JA
- **スキーマ配置**: クラスタ規約に従いpg_hashidsを標準の拡張スキーマへ配置します。
- **オブジェクト修飾の影響**: 非修飾でid_encode／id_decodeを呼ぶ場合はsearch_pathに配置スキーマを含め、含めない場合はスキーマ修飾で呼び出します。
- **シャドーイング・セキュリティリスク**: 非信頼ロールが競合するid_encode／id_decodeオーバーロードを作れないよう、配置スキーマのCREATE権限を制限します。
- **運用指針**: Hashidsを呼ぶSQL関数・ビューではsearch_pathを固定し、環境間でスキーマ配置を一致させます。
- **検証項目**:
  - pg_extensionでpg_hashidsの配置スキーマを確認する。
  - 制限付きsearch_pathのアプリロールで変換関数が動作することを確認する。
  - public等に同名シャドー関数が存在しないことを確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **Schema placement**: Install pg_jieba and its text-search configurations in a documented schema matching deployment policy.
- **Qualification impact**: Text-search configuration names passed to to_tsvector/to_tsquery resolve via search_path unless schema-qualified.
- **Shadowing & security risk**: Lock down CREATE on the schema hosting pg_jieba and its text-search configs so callers cannot silently redirect tokenization to untrusted configs.
- **Operational guidance**: Qualify text-search configuration names explicitly in triggers, generated columns, and application queries.
- **Verification items**:
  - Verify pg_extension confirms the expected schema for pg_jieba.
  - Confirm to_tsvector calls use schema-qualified text-search configs in DDL.
  - Test search queries under a role with a minimal search_path.

### JA
- **スキーマ配置**: pg_jiebaおよび全文検索設定を運用方針に沿った文書化済みスキーマへ配置します。
- **オブジェクト修飾の影響**: to_tsvector／to_tsqueryへ渡す全文検索設定名は、スキーマ修飾しない限りsearch_pathで解決されます。
- **シャドーイング・セキュリティリスク**: トークン化先を非信頼設定へ誘導されないよう、pg_jiebaと全文検索設定のあるスキーマのCREATE権限を制限します。
- **運用指針**: トリガー・生成列・アプリクエリでは全文検索設定名を明示的にスキーマ修飾します。
- **検証項目**:
  - pg_extensionでpg_jiebaの配置スキーマを確認する。
  - DDL内のto_tsvector呼び出しが設定名を明示修飾していることを確認する。
  - 最小search_pathのロールで検索クエリが動作することを確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **Schema placement**: Place pg_jsonschema in the approved extensions schema and avoid relying on ad-hoc per-developer schema locations.
- **Qualification impact**: CHECK constraints referencing json_matches_schema should be verified cleanly when schema-qualified; PostgreSQL stores resolved function OIDs, while DDL scripts need explicit paths or qualification.
- **Shadowing & security risk**: Prevent untrusted CREATE in the pg_jsonschema schema so validation helpers cannot be shadowed during DDL creation.
- **Operational guidance**: Qualify json_matches_schema explicitly in migration scripts so runs succeed regardless of caller search_path.
- **Verification items**:
  - Confirm pg_extension records the intended schema for pg_jsonschema.
  - Verify migration DDL scripts qualify json_matches_schema explicitly.
  - Test validated table inserts under restricted application role search_path.

### JA
- **スキーマ配置**: pg_jsonschemaは承認済み拡張スキーマへ配置し、担当者ごとのばらつきのある配置を避けます。
- **オブジェクト修飾の影響**: CHECK制約は解決済み関数OIDを保持しますが、移行DDLスクリプトではsearch_path依存を避けるため明示修飾します。
- **シャドーイング・セキュリティリスク**: DDL実行時の検証関数シャドーイングを防ぐため、配置スキーマのCREATE権限を制限します。
- **運用指針**: マイグレーションスクリプトでjson_matches_schemaを明示修飾し、実行者のsearch_pathに依存せず成功させます。
- **検証項目**:
  - pg_extensionでpg_jsonschemaの配置スキーマを確認する。
  - 移行DDLスクリプトがjson_matches_schemaを明示修飾していることを確認する。
  - 制限付きsearch_pathのアプリロールで制約付きINSERTが動作することを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **Schema placement**: Install pg_parquet in the standard extensions schema and keep staging/import tables in a dedicated schema.
- **Qualification impact**: Explicitly qualify both pg_parquet functions/copy options and target staging table names in automated pipelines.
- **Shadowing & security risk**: Restrict CREATE privileges on staging and extension schemas to prevent object shadowing during automated COPY/ETL jobs.
- **Operational guidance**: Set explicit search_path on ETL roles and verify schema layout matches between staging and production.
- **Verification items**:
  - Verify pg_extension confirms the expected schema for pg_parquet.
  - Confirm ETL jobs reference staging tables with explicit schema prefixes.
  - Check unauthorized roles lack CREATE privileges on staging/extension schemas.

### JA
- **スキーマ配置**: pg_parquetは標準の拡張スキーマへ配置し、ステージング／取込表は専用スキーマへ分離します。
- **オブジェクト修飾の影響**: 自動化パイプラインではpg_parquet呼び出しと取込先テーブル名の双方を明示的にスキーマ修飾します。
- **シャドーイング・セキュリティリスク**: 自動COPY／ETL中のオブジェクトシャドーイングを防ぐため、ステージングおよび拡張スキーマのCREATE権限を制限します。
- **運用指針**: ETLロールのsearch_pathを明示設定し、ステージングと本番でスキーマ構成を統一します。
- **検証項目**:
  - pg_extensionでpg_parquetの配置スキーマを確認する。
  - ETLジョブがステージング表をスキーマ修飾で参照していることを確認する。
  - 未認可ロールにCREATE権限がないことを確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **Schema placement**: Place pg_similarity in the designated extensions schema consistently across environments.
- **Qualification impact**: Unqualified similarity functions and custom operators depend on search_path; inside views or SQL functions, use explicit schema qualification or OPERATOR(schema.op).
- **Shadowing & security risk**: Restrict CREATE on the pg_similarity schema to prevent function/operator shadowing.
- **Operational guidance**: Document search_path expectations for analytics roles and prefer explicit function calls inside reusable SQL objects.
- **Verification items**:
  - Verify pg_extension confirms the intended schema for pg_similarity.
  - Test similarity queries under a restricted search_path role.
  - Check views and functions avoid fragile unqualified operator dependencies.

### JA
- **スキーマ配置**: 環境間で統一した指定拡張スキーマへpg_similarityを配置します。
- **オブジェクト修飾の影響**: 非修飾の類似度関数やカスタム演算子はsearch_path依存となるため、ビュー／関数内ではスキーマ修飾またはOPERATOR(schema.op)を使用します。
- **シャドーイング・セキュリティリスク**: 関数・演算子のシャドーイングを防ぐため、配置スキーマのCREATE権限を制限します。
- **運用指針**: 分析ロールのsearch_path要件を文書化し、再利用SQLオブジェクト内では明示修飾を優先します。
- **検証項目**:
  - pg_extensionでpg_similarityの配置スキーマを確認する。
  - 制限付きsearch_pathロールで類似度クエリが動作することを確認する。
  - ビュー／関数が曖昧な非修飾演算子に依存していないことを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **Schema placement**: Install pg_stat_kcache in the monitoring/extensions schema approved by cluster policy.
- **Qualification impact**: Monitoring scrapers querying pg_stat_kcache views should use explicit schema-qualified names rather than relying on default search_path.
- **Shadowing & security risk**: Restrict CREATE on the monitoring schema and limit view SELECT grants to dedicated observability roles.
- **Operational guidance**: Keep monitoring schema names identical across environments so collector SQL works unmodified.
- **Verification items**:
  - Verify pg_extension shows the expected schema for pg_stat_kcache.
  - Confirm scraper SQL qualifies pg_stat_kcache views explicitly.
  - Check non-monitoring roles lack unintended access to the monitoring schema.

### JA
- **スキーマ配置**: クラスタ方針で承認された監視／拡張スキーマへpg_stat_kcacheを配置します。
- **オブジェクト修飾の影響**: 監視スクレイパーがpg_stat_kcacheビューを参照する際は、既定search_pathへ依存せず明示的にスキーマ修飾します。
- **シャドーイング・セキュリティリスク**: 監視スキーマのCREATE権限を制限し、ビュー参照権限を専任の観測ロールのみに絞ります。
- **運用指針**: コレクタSQLをそのまま使えるよう、環境間で監視スキーマ名を統一します。
- **検証項目**:
  - pg_extensionでpg_stat_kcacheの配置スキーマを確認する。
  - スクレイパーSQLがビュー名を明示修飾していることを確認する。
  - 非監視ロールに不要な参照権限がないことを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **Schema placement**: Verify the dedicated schema used by pg_statsinfo objects and repository tables matches operational standards.
- **Qualification impact**: Reporting and alert queries should qualify statsinfo schema views explicitly to avoid search_path drift.
- **Shadowing & security risk**: Keep statsinfo schemas isolated from application roles and restrict CREATE privileges strictly.
- **Operational guidance**: Document schema ownership and ensure upgrade/migration scripts preserve statsinfo schema placement.
- **Verification items**:
  - Verify pg_statsinfo schema placement in pg_extension and catalog checks.
  - Confirm report queries qualify statsinfo views explicitly.
  - Check application roles lack access to statsinfo internal schemas.

### JA
- **スキーマ配置**: pg_statsinfoオブジェクトおよびリポジトリ表の専用スキーマが運用標準と一致しているか確認します。
- **オブジェクト修飾の影響**: search_pathのズレを避けるため、レポートやアラートクエリではstatsinfoビューを明示修飾します。
- **シャドーイング・セキュリティリスク**: statsinfoスキーマをアプリロールから分離し、CREATE権限を厳格に制限します。
- **運用指針**: スキーマ所有権を文書化し、更新／移行スクリプトが配置スキーマを維持することを確認します。
- **検証項目**:
  - pg_extension等でpg_statsinfoの配置スキーマを確認する。
  - レポートクエリがstatsinfoビューを明示修飾していることを確認する。
  - アプリロールからstatsinfo内部スキーマへアクセスできないことを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **Schema placement**: Install pg_tokenizer in the standard extensions schema consistent with cluster policy.
- **Qualification impact**: Qualify pg_tokenizer functions explicitly inside views, triggers, and ETL pipelines to prevent search_path surprises.
- **Shadowing & security risk**: Restrict CREATE privileges on the pg_tokenizer schema to prevent untrusted shadowing of tokenization helpers.
- **Operational guidance**: Pin search_path inside custom SQL helper functions calling pg_tokenizer and align schema names across environments.
- **Verification items**:
  - Verify pg_extension confirms the expected schema for pg_tokenizer.
  - Test tokenization calls under a restricted search_path role.
  - Confirm ETL SQL scripts qualify pg_tokenizer functions explicitly.

### JA
- **スキーマ配置**: クラスタ方針に沿った標準の拡張スキーマへpg_tokenizerを配置します。
- **オブジェクト修飾の影響**: search_path起因の意図しない挙動を防ぐため、ビュー・トリガー・ETL内ではpg_tokenizer関数を明示修飾します。
- **シャドーイング・セキュリティリスク**: トークン化補助関数のシャドーイングを防ぐため、配置スキーマのCREATE権限を制限します。
- **運用指針**: pg_tokenizerを呼ぶ独自SQL関数ではsearch_pathを固定し、環境間でスキーマ名を統一します。
- **検証項目**:
  - pg_extensionでpg_tokenizerの配置スキーマを確認する。
  - 制限付きsearch_pathロールでトークン化呼び出しが動作することを確認する。
  - ETL SQLがpg_tokenizer関数を明示修飾していることを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **Schema placement**: Place pg_uuidv7 in the approved extensions schema shared by DDL migrations and application roles.
- **Qualification impact**: Table DEFAULT expressions calling uuid_generate_v7() benefit from explicit schema qualification in migration scripts so DDL works regardless of caller search_path.
- **Shadowing & security risk**: Prevent untrusted CREATE in the pg_uuidv7 schema so default key generators cannot be shadowed.
- **Operational guidance**: Standardize the pg_uuidv7 schema name across dev/staging/prod and verify pg_dump/restore reproduces DEFAULT expressions cleanly.
- **Verification items**:
  - Verify pg_extension records the expected schema for pg_uuidv7.
  - Confirm migration DDL qualifies uuid_generate_v7() explicitly.
  - Test table inserts under roles with minimal search_path.

### JA
- **スキーマ配置**: DDL移行とアプリロールで共有される承認済み拡張スキーマへpg_uuidv7を配置します。
- **オブジェクト修飾の影響**: テーブルDEFAULT式でuuid_generate_v7()を使う場合、移行スクリプトで明示修飾すると実行者search_pathに依存しません。
- **シャドーイング・セキュリティリスク**: 既定キー生成関数のシャドーイングを防ぐため、配置スキーマのCREATE権限を制限します。
- **運用指針**: 開発／ステージング／本番でスキーマ名を統一し、pg_dump／復元でDEFAULT式が正しく再現されることを確認します。
- **検証項目**:
  - pg_extensionでpg_uuidv7の配置スキーマを確認する。
  - 移行DDLがuuid_generate_v7()を明示修飾していることを確認する。
  - 最小search_pathのロールでINSERTが正常動作することを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **Schema placement**: Keep sqlite_fdw in the approved extensions schema and place SQLite foreign tables in a dedicated integration schema.
- **Qualification impact**: Dedicated foreign schemas prevent accidental name clashes with local tables when search_path spans multiple schemas.
- **Shadowing & security risk**: Restrict USAGE and CREATE on the SQLite foreign schema to authorized roles only.
- **Operational guidance**: Qualify foreign table names explicitly in queries and ETL scripts, matching schema names across environments.
- **Verification items**:
  - Confirm SQLite foreign tables sit in a dedicated schema separate from core tables.
  - Verify queries referencing sqlite_fdw tables use explicit schema qualification.
  - Check unauthorized roles lack USAGE/CREATE on the foreign schema.

### JA
- **スキーマ配置**: sqlite_fdw本体は承認済み拡張スキーマへ、SQLite外部テーブルは専用の連携スキーマへ配置します。
- **オブジェクト修飾の影響**: 専用スキーマ分離により、複数スキーマにまたがるsearch_pathでもローカル表との名前衝突を防げます。
- **シャドーイング・セキュリティリスク**: SQLite外部スキーマのUSAGE／CREATE権限を認可ロールのみに制限します。
- **運用指針**: クエリやETLスクリプトで外部テーブル名を明示修飾し、環境間でスキーマ構成を揃えます。
- **検証項目**:
  - SQLite外部テーブルが業務表と別の専用スキーマにあることを確認する。
  - sqlite_fdw参照クエリが明示修飾を使っていることを確認する。
  - 未認可ロールに外部スキーマのUSAGE／CREATEがないことを確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **Schema placement**: Verify vectorscale and any required companion vector extension reside in the documented extensions schema.
- **Qualification impact**: Vector distance operators (for example in DiskANN queries) resolve via search_path unless written with OPERATOR(schema.op); keep search_path consistent across app pools.
- **Shadowing & security risk**: Restrict CREATE privileges on the vectorscale schema to prevent operator or helper function shadowing.
- **Operational guidance**: Document exact search_path requirements for vector API roles and ensure migrations qualify operator classes explicitly.
- **Verification items**:
  - Verify pg_extension confirms expected schemas for vectorscale and companion objects.
  - Test DiskANN queries under API roles with restricted search_path.
  - Confirm migration DDL qualifies vector operator classes explicitly.

### JA
- **スキーマ配置**: vectorscaleおよび必要な関連ベクトル拡張が文書化された拡張スキーマにあることを確認します。
- **オブジェクト修飾の影響**: DiskANN検索等の距離演算子はOPERATOR(schema.op)を使わない限りsearch_pathで解決されるため、アプリプール間で統一します。
- **シャドーイング・セキュリティリスク**: 演算子や補助関数のシャドーイングを防ぐため、vectorscaleスキーマのCREATE権限を制限します。
- **運用指針**: ベクトルAPIロールのsearch_path要件を文書化し、移行DDLで演算子クラスを明示修飾します。
- **検証項目**:
  - pg_extensionでvectorscale関連の配置スキーマを確認する。
  - 制限付きsearch_pathのAPIロールでDiskANN検索が動作することを確認する。
  - 移行DDLが演算子クラスを明示修飾していることを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **Schema placement**: Install zhparser and its text-search configurations in a documented schema consistent with cluster policy.
- **Qualification impact**: Text-search configuration names passed to to_tsvector/to_tsquery depend on search_path when unqualified; qualify them explicitly in DDL and queries.
- **Shadowing & security risk**: Restrict CREATE on the zhparser schema to prevent untrusted configs from shadowing Chinese segmentation.
- **Operational guidance**: Ensure generated columns, triggers, and application SQL pin explicit schema-qualified text-search configuration names.
- **Verification items**:
  - Verify pg_extension records the expected schema for zhparser.
  - Confirm DDL and triggers qualify zhparser text-search configs explicitly.
  - Test search queries under roles with a minimal search_path.

### JA
- **スキーマ配置**: クラスタ方針に沿ってzhparserおよび全文検索設定を文書化済みスキーマへ配置します。
- **オブジェクト修飾の影響**: to_tsvector／to_tsqueryの全文検索設定名は非修飾だとsearch_path依存になるため、DDL・クエリで明示修飾します。
- **シャドーイング・セキュリティリスク**: 中国語分割を非信頼設定でシャドーイングされないよう、zhparser配置スキーマのCREATE権限を制限します。
- **運用指針**: 生成列・トリガー・アプリSQLでスキーマ修飾済みの全文検索設定名を固定します。
- **検証項目**:
  - pg_extensionでzhparserの配置スキーマを確認する。
  - DDL・トリガーがzhparser設定名を明示修飾していることを確認する。
  - 最小search_pathのロールで検索クエリが動作することを確認する。
