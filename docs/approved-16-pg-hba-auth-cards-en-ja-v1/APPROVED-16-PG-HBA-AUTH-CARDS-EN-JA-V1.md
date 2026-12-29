# Approved 16 pg_hba.conf & Client Authentication Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 pg_hba.conf・接続認証確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-pg-hba-auth-cards-en-ja-v1`
- **Pivot Note**: Requested theme `REINDEX・インデックス保守確認カード` overlaps existing PRs `#2020` (`19bf67861b97f6ecb2382ce7418483fc00bd27d0`, `rehearsal/approved-16-perf-index-design-cards-en-ja-v1`) and `#2050` (`e88e04c461729d813adb13dc3e865e2f753a8d94`, `rehearsal/approved-16-vacuum-bloat-cards-en-ja-v1`), so this draft switches to the uncovered theme `pg_hba.conf・接続認証` (0 hits across `#1945`–`#2071`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **Auth scope**: No separate background listener; clients querying hll functions authenticate strictly through standard pg_hba.conf rules.
- **pg_hba.conf rules**: Use hostssl entries with scram-sha-256 (or cert) for analytics/rollup clients; disallow trust or broad unencrypted host entries.
- **Reload behavior**: Reloading pg_hba.conf affects new connections only; existing sessions reading/writing hll sketches stay connected until closed.
- **Audit & hygiene**: Verify pg_hba_file_rules reports zero syntax errors after edits and keep rule order explicit from narrowest to broadest.
- **Verification items**:
  - Confirm analytics roles match an explicit hostssl rule for hll access.
  - Verify non-TLS client attempts are rejected by pg_hba.conf.
  - Check pg_hba_file_rules shows no error entries after reload.

### JA
- **認証範囲**: 独自リスナーは持たず、hll関数を参照するクライアントは標準のpg_hba.confルールで認証されます。
- **pg_hba.confルール方針**: 分析／ロールアップ接続にはhostssl＋scram-sha-256（またはcert）を使用し、trustや広範囲な非暗号化hostエントリを避けます。
- **リロード挙動**: pg_hba.confのリロードは新規接続にのみ反映され、既存のhll参照・更新セッションは切断まで継続します。
- **点検・衛生管理**: 編集後にpg_hba_file_rulesで構文エラーがないことを確認し、狭いルールから広いルールの順序を明確にします。
- **検証項目**:
  - 分析ロールがhllアクセス用の明示的hostsslルールに一致することを確認する。
  - 非TLS接続がpg_hba.confで拒否されることを確認する。
  - リロード後のpg_hba_file_rulesにエラーがないことを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **Auth scope**: Executes inside standard PostgreSQL sessions; no extra authentication channel exists beyond pg_hba.conf.
- **pg_hba.conf rules**: Enforce hostssl and strong authentication methods (scram-sha-256 or cert) for all application and batch roles calling icu_ext.
- **Reload behavior**: Config reloads apply to subsequent logins without interrupting in-flight collation or string queries.
- **Audit & hygiene**: Review pg_hba.conf rule precedence so broad maintenance entries do not accidentally widen application access.
- **Verification items**:
  - Confirm application roles authenticate over hostssl with strong auth.
  - Verify pg_hba_file_rules is clean after configuration updates.
  - Test newly opened sessions after reload execute icu_ext queries normally.

### JA
- **認証範囲**: 標準PostgreSQLセッション内で動作し、pg_hba.conf以外の独自認証経路はありません。
- **pg_hba.confルール方針**: icu_extを利用する全アプリ・バッチロールにhostsslと強固な認証方式（scram-sha-256またはcert）を適用します。
- **リロード挙動**: 設定リロードは後続ログインから反映され、実行中の照合／文字列クエリは中断しません。
- **点検・衛生管理**: 広範囲な保守エントリがアプリ権限を意図せず拡張しないようpg_hba.confの評価順を点検します。
- **検証項目**:
  - アプリロールがhostssl＋強固認証で接続することを確認する。
  - 更新後のpg_hba_file_rulesに構文エラーがないことを確認する。
  - リロード後の新規セッションでicu_extクエリが正常動作することを確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **Auth scope**: Inbound clients use local pg_hba.conf; outbound ODBC connections authenticate separately against the remote database's own client-auth policy.
- **pg_hba.conf rules**: Restrict inbound integration roles to dedicated hostssl pg_hba.conf entries, and keep outbound DSN/user mapping credentials scoped to those roles.
- **Reload behavior**: Reloading local pg_hba.conf does not rotate or reload remote ODBC authentication policies; coordinate both sides during changes.
- **Audit & hygiene**: Verify remote server authentication rules disallow weak or plaintext auth fallback alongside local hostssl enforcement.
- **Verification items**:
  - Confirm inbound ETL roles match dedicated hostssl rules in pg_hba.conf.
  - Verify outbound ODBC auth rejects unencrypted connections where required.
  - Check pg_hba_file_rules after reload and test a fresh odbc_fdw query.

### JA
- **認証範囲**: 受信クライアントはローカルpg_hba.confで認証し、送信ODBC接続は接続先外部DB側の認証ポリシーで別途認証します。
- **pg_hba.confルール方針**: 受信側の連携ロールを専用hostsslルールへ限定し、送信側DSN／ユーザーマッピング認証情報も対象ロールのみに絞ります。
- **リロード挙動**: ローカルpg_hba.confリロードは外部ODBC認証方針へ影響しないため、変更時は双方を協調管理します。
- **点検・衛生管理**: ローカルhostssl徹底と併せて、外部DB側も弱い認証や非暗号化フォールバックを禁止しているか確認します。
- **検証項目**:
  - ETLロールがpg_hba.confの専用hostsslルールに一致することを確認する。
  - 必須要件下で送信ODBCが非暗号化接続を拒否することを確認する。
  - リロード後にpg_hba_file_rules確認と新規odbc_fdw疎通テストを行う。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **Auth scope**: API gateways/callers executing pg_graphql authenticate via pg_hba.conf before PostgreSQL applies role/session claims.
- **pg_hba.conf rules**: Allow API gateway source addresses only via narrow hostssl rules with scram-sha-256 or cert; never expose database ports broadly.
- **Reload behavior**: When tightening pg_hba.conf rules for gateway pools, reload and verify pooled reconnects authenticate cleanly.
- **Audit & hygiene**: Confirm gateway CIDR entries stay tight and match actual network topology; verify no stray trust entries remain.
- **Verification items**:
  - Verify GraphQL gateway connections match explicit hostssl rules.
  - Confirm unauthorized client IPs are rejected before reaching SQL execution.
  - Check pg_hba_file_rules reports zero errors after policy updates.

### JA
- **認証範囲**: pg_graphqlを呼び出すAPIゲートウェイは、ロール／セッションクレーム適用前にpg_hba.confで認証されます。
- **pg_hba.confルール方針**: APIゲートウェイ送信元のみ狭いhostssl＋scram-sha-256／certルールで許可し、DBポートを広範囲公開しないようにします。
- **リロード挙動**: ゲートウェイプール向けルールを厳格化した際は、リロード後に再接続認証が正常か確認します。
- **点検・衛生管理**: ゲートウェイCIDRが実ネットワーク構成と一致し、不要なtrustエントリが残っていないか確認します。
- **検証項目**:
  - GraphQLゲートウェイ接続が明示的hostsslルールに一致することを確認する。
  - 未認可IPがSQL実行前に拒否されることを確認する。
  - 更新後のpg_hba_file_rulesにエラーがないことを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **Auth scope**: No separate service endpoint; clients calling Hashids functions authenticate via standard pg_hba.conf.
- **pg_hba.conf rules**: Require hostssl and scram-sha-256/cert for application roles; avoid broad local or network trust lines.
- **Reload behavior**: pg_hba.conf reloads take effect on new connections without affecting existing sessions.
- **Audit & hygiene**: Keep rule comments clear so reviewers know which application pools map to each pg_hba.conf entry.
- **Verification items**:
  - Confirm application roles use hostssl rules in pg_hba.conf.
  - Verify pg_hba_file_rules reports no errors.
  - Test fresh connections after reload execute id_encode/id_decode cleanly.

### JA
- **認証範囲**: 独自エンドポイントは持たず、Hashids関数呼び出しは標準のpg_hba.confで認証されます。
- **pg_hba.confルール方針**: アプリロールにhostssl＋scram-sha-256／certを必須化し、広範囲なtrustルールを避けます。
- **リロード挙動**: pg_hba.confリロードは新規接続から反映され、既存セッションへ影響しません。
- **点検・衛生管理**: どのアプリプールが各ルールに対応するかレビューしやすいようコメントを整備します。
- **検証項目**:
  - アプリロールがhostsslルールを使用していることを確認する。
  - pg_hba_file_rulesにエラーがないことを確認する。
  - リロード後の新規接続でid_encode／id_decodeが動作することを確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **Auth scope**: Full-text search and tokenization run in standard PostgreSQL backends governed by pg_hba.conf.
- **pg_hba.conf rules**: Separate search API roles and batch indexing roles onto distinct narrow hostssl entries.
- **Reload behavior**: Reloading pg_hba.conf leaves ongoing batch tokenization sessions intact while applying updates to new logins.
- **Audit & hygiene**: Verify dictionary-maintenance admin sessions require strong authenticated channels rather than broad subnet rules.
- **Verification items**:
  - Confirm search and indexing roles match intended pg_hba.conf entries.
  - Verify unauthorized hosts cannot connect to search databases.
  - Check pg_hba_file_rules is clean after reload.

### JA
- **認証範囲**: 全文検索・形態素解析はpg_hba.confで制御される標準PostgreSQLバックエンド内で動作します。
- **pg_hba.confルール方針**: 検索APIロールと一括インデックス更新ロールを別々の狭いhostsslルールへ分離します。
- **リロード挙動**: pg_hba.confリロードは実行中のバッチセッションを維持しつつ、新規ログインへ変更を反映します。
- **点検・衛生管理**: 辞書保守用の管理セッションに広範囲サブネットではなく強固認証経路を要求しているか確認します。
- **検証項目**:
  - 検索・更新ロールが想定のpg_hba.confエントリに一致することを確認する。
  - 未認可ホストから検索DBへ接続できないことを確認する。
  - リロード後にpg_hba_file_rulesが正常であることを確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **Auth scope**: Schema validation runs inside caller database sessions; pg_hba.conf controls who may connect and submit writes.
- **pg_hba.conf rules**: Enforce hostssl + scram-sha-256/cert for ingestion services and migration admin accounts.
- **Reload behavior**: Reloading pg_hba.conf affects only subsequent logins without disrupting active validated inserts.
- **Audit & hygiene**: Confirm temporary migration/admin rules added for schema changes are removed promptly after maintenance.
- **Verification items**:
  - Verify ingestion services authenticate over hostssl.
  - Confirm temporary admin pg_hba.conf entries are cleaned up post-change.
  - Check pg_hba_file_rules reports zero errors.

### JA
- **認証範囲**: スキーマ検証は呼び出し元セッション内で実行され、接続・書込許可はpg_hba.confで制御します。
- **pg_hba.confルール方針**: 取込サービスおよび移行管理アカウントにhostssl＋scram-sha-256／certを強制します。
- **リロード挙動**: pg_hba.confリロードは実行中の検証付きINSERTを中断せず、後続ログインへ反映します。
- **点検・衛生管理**: スキーマ変更時に一時追加した管理ルールが保守後に速やかに削除されることを確認します。
- **検証項目**:
  - 取込サービスがhostsslで認証していることを確認する。
  - 一時管理エントリが保守後に削除されていることを確認する。
  - pg_hba_file_rulesにエラーがないことを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **Auth scope**: PostgreSQL sessions invoking Parquet import/export authenticate via pg_hba.conf; remote object-storage calls use separate storage credentials.
- **pg_hba.conf rules**: Restrict ETL roles that can execute bulk Parquet transfers to narrow hostssl entries from approved batch runner hosts.
- **Reload behavior**: Reloading pg_hba.conf does not alter object-storage credentials or existing transfer sessions.
- **Audit & hygiene**: Ensure batch runner host rules remain tight and verify failed auth attempts are logged.
- **Verification items**:
  - Confirm Parquet ETL roles connect only from approved runner hosts over hostssl.
  - Verify unapproved hosts are rejected by pg_hba.conf.
  - Check pg_hba_file_rules after edits and test a fresh transfer login.

### JA
- **認証範囲**: Parquet入出力を呼ぶPostgreSQLセッションはpg_hba.confで認証し、外部オブジェクトストレージ接続は別資格情報で認証します。
- **pg_hba.confルール方針**: 一括Parquet転送を実行するETLロールは、承認済みバッチ実行ホストからの狭いhostsslエントリに限定します。
- **リロード挙動**: pg_hba.confリロードは外部ストレージ資格情報や実行中転送セッションに影響しません。
- **点検・衛生管理**: バッチ実行ホストのルールが狭く保たれ、認証失敗がログ記録されることを確認します。
- **検証項目**:
  - Parquet ETLロールが承認ホストからのhostsslのみ許可されることを確認する。
  - 未承認ホストがpg_hba.confで拒否されることを確認する。
  - 編集後にpg_hba_file_rules確認と新規転送ログイン試験を行う。

## pg_similarity (`1.0`, PG15–19)

### EN
- **Auth scope**: Executes inside standard sessions; no auxiliary listener outside pg_hba.conf.
- **pg_hba.conf rules**: Require hostssl + strong auth for analytics and deduplication batch roles invoking pg_similarity.
- **Reload behavior**: Config reloads apply only to new connections; active batch matching jobs continue uninterrupted.
- **Audit & hygiene**: Verify ad-hoc read roles cannot bypass restricted network entries.
- **Verification items**:
  - Confirm analytics roles match explicit hostssl rules.
  - Verify pg_hba_file_rules shows no errors.
  - Test fresh connections after reload run similarity queries cleanly.

### JA
- **認証範囲**: 標準セッション内で動作し、pg_hba.conf以外の独自リスナーは持ちません。
- **pg_hba.confルール方針**: pg_similarityを利用する分析・重複検出バッチロールにhostssl＋強固認証を必須化します。
- **リロード挙動**: 設定リロードは新規接続にのみ反映され、実行中バッチ突合を止めません。
- **点検・衛生管理**: アドホック参照ロールが制限付きネットワークエントリを迂回できないことを確認します。
- **検証項目**:
  - 分析ロールが明示的hostsslルールに一致することを確認する。
  - pg_hba_file_rulesにエラーがないことを確認する。
  - リロード後の新規接続で類似検索が動作することを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **Auth scope**: Monitoring scrapers reading pg_stat_kcache views authenticate through pg_hba.conf.
- **pg_hba.conf rules**: Grant dedicated hostssl entries strictly for observability collector hosts and monitoring roles.
- **Reload behavior**: After reloading pg_hba.conf, confirm collector reconnects succeed so metrics remain continuous.
- **Audit & hygiene**: Avoid granting broad superuser or wide-CIDR rules solely for telemetry scraping.
- **Verification items**:
  - Confirm scraper hosts match narrow monitoring hostssl rules.
  - Verify collector reconnects cleanly after pg_hba.conf reload.
  - Check pg_hba_file_rules reports zero syntax errors.

### JA
- **認証範囲**: pg_stat_kcacheビューを取得する監視スクレイパーはpg_hba.conf経由で認証します。
- **pg_hba.confルール方針**: 観測コレクタホストと監視ロール向けに専用の狭いhostsslエントリを割り当てます。
- **リロード挙動**: pg_hba.confリロード後、コレクタ再接続が成功しメトリクス欠損がないことを確認します。
- **点検・衛生管理**: テレメトリ取得だけのために広範囲CIDRや特権ルールを作らないようにします。
- **検証項目**:
  - スクレイパーホストが狭い監視hostsslルールに一致することを確認する。
  - リロード後にコレクタが正常再接続することを確認する。
  - pg_hba_file_rulesに構文エラーがないことを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **Auth scope**: Both local/remote statsinfo agents connecting to monitored DBs and repository writers rely on pg_hba.conf rules.
- **pg_hba.conf rules**: Create explicit least-privilege hostssl (or tightly scoped local) rules for the statsinfo collector role on monitored and repository databases.
- **Reload behavior**: Reload both monitored and repository pg_hba.conf carefully and watch for snapshot collection gaps.
- **Audit & hygiene**: Confirm statsinfo agent rules match only the collector host/account and avoid broad subnet trust entries.
- **Verification items**:
  - Verify collector connections match dedicated pg_hba.conf entries on both DBs.
  - Confirm snapshot collection continues uninterrupted after reload.
  - Check pg_hba_file_rules reports zero errors.

### JA
- **認証範囲**: 監視対象DBへ接続するstatsinfoエージェントおよびリポジトリ書込接続の双方がpg_hba.confに依存します。
- **pg_hba.confルール方針**: 監視対象DBとリポジトリDB双方で、statsinfoコレクタロール向けの最小権限hostssl（または厳格local）ルールを作成します。
- **リロード挙動**: 双方のpg_hba.confリロード後はスナップショット欠損が出ないか確認します。
- **点検・衛生管理**: コレクタホスト／アカウントのみに限定され、広範囲trustエントリがないことを確認します。
- **検証項目**:
  - 双方DBでコレクタ接続が専用pg_hba.confエントリに一致することを確認する。
  - リロード後もスナップショット収集が継続することを確認する。
  - pg_hba_file_rulesにエラーがないことを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **Auth scope**: Tokenization executes inside standard sessions authenticated by pg_hba.conf.
- **pg_hba.conf rules**: Use narrow hostssl + strong auth entries for ETL/tokenization workers and search API roles.
- **Reload behavior**: Reloads take effect on new logins without interrupting in-flight tokenization batches.
- **Audit & hygiene**: Keep worker host rules documented and prune retired runner IP ranges promptly.
- **Verification items**:
  - Confirm tokenization workers match intended hostssl rules.
  - Verify retired hosts are removed from pg_hba.conf.
  - Check pg_hba_file_rules is clean after reload.

### JA
- **認証範囲**: トークン化はpg_hba.confで認証された標準セッション内で実行されます。
- **pg_hba.confルール方針**: ETL／トークン化ワーカーと検索APIロールに狭いhostssl＋強固認証ルールを適用します。
- **リロード挙動**: リロードは実行中バッチを止めず新規ログインから反映されます。
- **点検・衛生管理**: ワーカーホストのルールを文書化し、廃止された実行ホストIPを速やかに削除します。
- **検証項目**:
  - トークン化ワーカーが想定のhostsslルールに一致することを確認する。
  - 廃止ホストがpg_hba.confから削除されていることを確認する。
  - リロード後のpg_hba_file_rulesにエラーがないことを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **Auth scope**: Standard session-only execution; no authentication mechanism outside pg_hba.conf.
- **pg_hba.conf rules**: Enforce hostssl + scram-sha-256/cert across all application roles inserting UUIDv7-keyed rows.
- **Reload behavior**: pg_hba.conf reloads affect only new logins.
- **Audit & hygiene**: Follow standard cluster auth hygiene and review rule ordering periodically.
- **Verification items**:
  - Confirm app roles match hostssl rules in pg_hba.conf.
  - Verify pg_hba_file_rules shows zero errors.
  - Test fresh login INSERT with UUIDv7 default after reload.

### JA
- **認証範囲**: 標準セッション内でのみ動作し、pg_hba.conf以外の認証機構はありません。
- **pg_hba.confルール方針**: UUIDv7キー行を登録する全アプリロールにhostssl＋scram-sha-256／certを強制します。
- **リロード挙動**: pg_hba.confリロードは新規ログインにのみ反映されます。
- **点検・衛生管理**: クラスタ標準の認証衛生方針に従いルール順序を定期点検します。
- **検証項目**:
  - アプリロールがhostsslルールに一致することを確認する。
  - pg_hba_file_rulesにエラーがないことを確認する。
  - リロード後の新規ログインでUUIDv7既定INSERTが成功することを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **Auth scope**: Inbound PostgreSQL clients authenticate via pg_hba.conf; backing SQLite files have no network auth and rely entirely on OS filesystem ACLs.
- **pg_hba.conf rules**: Restrict PostgreSQL roles querying sqlite_fdw foreign tables to narrow hostssl entries so remote users cannot bypass OS protection.
- **Reload behavior**: Reloading pg_hba.conf does not modify OS ACLs on the SQLite file directory; audit both layers together.
- **Audit & hygiene**: Verify least-privilege rules in pg_hba.conf pair with strict service-account-only ACLs on SQLite files.
- **Verification items**:
  - Confirm roles accessing sqlite_fdw match narrow hostssl rules.
  - Verify OS ACLs restrict SQLite files to the PostgreSQL service account.
  - Check pg_hba_file_rules is clean after updates.

### JA
- **認証範囲**: 受信PostgreSQLクライアントはpg_hba.confで認証し、背後SQLiteファイルはネットワーク認証を持たずOSファイルシステムACLで保護されます。
- **pg_hba.confルール方針**: sqlite_fdw外部テーブルを参照するロールを狭いhostsslルールへ限定し、OS保護の迂回を防ぎます。
- **リロード挙動**: pg_hba.confリロードはSQLiteディレクトリのOS ACLを変更しないため、両層を併せて点検します。
- **点検・衛生管理**: 最小権限のpg_hba.confルールとサービスアカウント限定OS ACLの整合を確認します。
- **検証項目**:
  - sqlite_fdw参照ロールが狭いhostsslルールに一致することを確認する。
  - OS ACLがPostgreSQLサービスアカウントのみに限定されていることを確認する。
  - 更新後のpg_hba_file_rulesにエラーがないことを確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **Auth scope**: Vector API callers and embedding ingestion workers authenticate via standard pg_hba.conf.
- **pg_hba.conf rules**: Separate query API roles and bulk embedding ingestion roles onto distinct narrow hostssl entries with strong authentication.
- **Reload behavior**: Reloads affect new logins only; existing vector search pools reconnect cleanly when cycled.
- **Audit & hygiene**: Review source CIDRs for embedding pipelines and remove temporary notebook/debug client entries promptly.
- **Verification items**:
  - Confirm vector API and ingestion roles match dedicated hostssl rules.
  - Verify temporary dev/notebook entries are not left in production pg_hba.conf.
  - Check pg_hba_file_rules reports zero errors after reload.

### JA
- **認証範囲**: ベクトルAPI呼び出し元および埋め込み投入ワーカーは標準pg_hba.confで認証されます。
- **pg_hba.confルール方針**: 検索APIロールと一括埋め込み投入ロールを別々の狭いhostssl＋強固認証ルールへ分離します。
- **リロード挙動**: リロードは新規ログインのみ反映され、既存ベクトル検索プールは再接続時に適用されます。
- **点検・衛生管理**: 埋め込みパイプラインの送信元CIDRを点検し、一時的なデバッグ／検証ホスト許可を残さないようにします。
- **検証項目**:
  - ベクトルAPI／投入ロールが専用hostsslルールに一致することを確認する。
  - 一時検証ホストエントリが本番pg_hba.confに残っていないことを確認する。
  - リロード後にpg_hba_file_rulesにエラーがないことを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **Auth scope**: Chinese segmentation and full-text queries execute inside standard sessions governed by pg_hba.conf.
- **pg_hba.conf rules**: Use dedicated narrow hostssl entries for search API and dictionary-maintenance roles.
- **Reload behavior**: Reloading pg_hba.conf affects new connections without interrupting running search or re-tokenization batches.
- **Audit & hygiene**: Ensure dictionary admin access is restricted to strong authenticated hosts rather than broad ranges.
- **Verification items**:
  - Confirm search and indexing roles match intended pg_hba.conf entries.
  - Verify unauthorized hosts cannot open sessions to search databases.
  - Check pg_hba_file_rules reports zero errors after reload.

### JA
- **認証範囲**: 中国語分割および全文検索クエリはpg_hba.confで制御される標準セッション内で動作します。
- **pg_hba.confルール方針**: 検索APIロールと辞書保守ロールに専用の狭いhostsslエントリを適用します。
- **リロード挙動**: pg_hba.confリロードは実行中の検索や再トークン化を止めず、新規接続から反映されます。
- **点検・衛生管理**: 辞書管理アクセスが広範囲ではなく強固認証ホストに限定されているか確認します。
- **検証項目**:
  - 検索・更新ロールが想定のpg_hba.confエントリに一致することを確認する。
  - 未認可ホストから検索DBへ接続できないことを確認する。
  - リロード後にpg_hba_file_rulesにエラーがないことを確認する。
