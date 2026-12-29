# 正式収録16拡張 行レベルセキュリティ（RLS）確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-rls-policy-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2057`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator storing HLL sketches in rollup tables.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: ensuring HLL rollup tables enforce tenant/group RLS policies so non-privileged readers cannot union sketches belonging to other tenants; noting table owners/BYPASSRLS roles bypass RLS unless `FORCE ROW LEVEL SECURITY` is set.
  - Evaluation cost & leak prevention: keeping RLS policy predicates indexed and LEAKPROOF-aware so sketch aggregations never leak counts through error paths or timing side channels.
  - Misconfiguration detection: verifying both base tables and pre-aggregated HLL summary tables carry consistent RLS policies (no unguarded rollup bypass).
- **Verification**: Query HLL summary tables under a restricted role, table owner, and BYPASSRLS role in staging; confirm cross-tenant sketches remain isolated and policy predicates stay indexed.

### JA (`hll-ja`)
- **役割**: 集計表にHLLスケッチを保持する確率的カーディナリティ推定拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: 非特権読取で他テナントのスケッチを結合できないようHLL集計表にもRLSを適用し、所有者/BYPASSRLSの迂回（`FORCE ROW LEVEL SECURITY` 要否）を確認すること。
  - 評価コストと漏洩防止: ポリシー式を索引対応・LEAKPROOF意識で設計し、エラーや処理差経由の件数推測漏洩を防ぐこと。
  - 設定漏れ検出: 元テーブルと事前集計HLLサマリー表双方に一貫したRLSが設定され、サマリー経由の迂回がないこと。
- **検証項目**: 検証環境で制限ロール・所有者・BYPASSRLSロールからHLL集計表を照会し、テナント分離とポリシー式の索引利用を確認します。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: avoiding collation-ambiguous text comparisons in RLS policies (preferring canonical IDs) and verifying owner/BYPASSRLS behavior.
  - Evaluation cost & leak prevention: avoiding expensive ICU formatting inside row-by-row RLS predicates and ensuring custom helper functions cannot leak filtered rows.
  - Misconfiguration detection: auditing policies across localized views and tables to confirm consistent session collation assumptions.
- **Verification**: Test RLS-protected multilingual tables across restricted roles and multiple locales in staging; confirm zero unexpected row exposure or severe predicate overhead.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: RLSポリシーでは照合順序依存の文字列比較を避け（正規IDを優先）、所有者/BYPASSRLS迂回を確認すること。
  - 評価コストと漏洩防止: 行ごとのRLS述語で重いICU書式変換を避け、補助関数経由で非表示行が漏れないこと。
  - 設定漏れ検出: 多言語ビュー・テーブル間のポリシーを点検し、セッション照合順序前提のずれがないこと。
- **検証項目**: 検証環境で制限ロール×複数ロケールのRLS保護多言語表を照会し、意図しない行露出と負荷増大がないことを確認します。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: noting PostgreSQL does not support attaching RLS policies directly to foreign tables; wrap access in restricted local views/security boundaries and audit owner/BYPASSRLS access.
  - Evaluation cost & leak prevention: preventing unguarded user queries from bypassing local RLS filters by querying foreign tables directly.
  - Misconfiguration detection: revoking direct SELECT on ODBC foreign tables from untrusted roles and confirming remote credentials enforce least privilege.
- **Verification**: Verify restricted roles cannot read raw ODBC foreign tables directly in staging and confirm authorized paths return only scoped rows.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: PostgreSQLの外部テーブル自体には直接RLSを設定できないため、保護付きローカルビューや権限制御で囲み所有者/BYPASSRLS迂回を確認すること。
  - 評価コストと漏洩防止: 外部テーブル直接照会によるローカルRLS迂回を防ぎ、不要な外部データ転送を抑えること。
  - 設定漏れ検出: 非特権ロールからのODBC外部表直接SELECTを剥奪し、リモート資格情報の最小権限を確認すること。
- **検証項目**: 検証環境で制限ロールからODBC外部表を直接参照できないこと、正規経路ではスコープ内行のみ返ることを確認します。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: ensuring GraphQL API roles are non-owner and lack `BYPASSRLS` so every query/mutation executes strictly under table RLS policies.
  - Evaluation cost & leak prevention: verifying `WITH CHECK` policies block unauthorized mutations and preventing expensive RLS subqueries on high-fanout nested GraphQL selections.
  - Misconfiguration detection: checking every exposed table and view (`security_invoker` where appropriate) for missing RLS enablement.
- **Verification**: Run GraphQL reads and mutations as distinct tenant roles in staging, testing both allowed and disallowed rows and confirming `EXPLAIN` cost of RLS predicates.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: GraphQL実行ロールを非所有者かつ `BYPASSRLS` なしとし、全照会・更新がRLS配下で動くこと。
  - 評価コストと漏洩防止: `WITH CHECK` で不正更新を阻止し、多段ネストGraphQL選択時の高負荷RLSサブクエリを抑えること。
  - 設定漏れ検出: 公開される全テーブル・ビュー（必要に応じ `security_invoker`）でRLS有効化漏れがないこと。
- **検証項目**: 検証環境で別テナントロールとしてGraphQL読込/更新を実行し、許可/拒否動作とRLS述語の実行計画コストを確認します。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: remembering hashids are reversible obfuscation, not authorization — RLS policies must enforce row ownership on raw integer/tenant IDs independently.
  - Evaluation cost & leak prevention: evaluating RLS predicates on indexed raw keys rather than calling decode functions per row inside policies.
  - Misconfiguration detection: ensuring callers cannot enumerate decoded IDs across tenants if RLS is disabled or bypassed by owner/BYPASSRLS roles.
- **Verification**: Supply another tenant's valid hashid under a restricted role in staging and confirm RLS blocks access cleanly with indexed key filtering.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: hashidは可逆難読化であり認可ではないため、RLSは元整数/テナントID上で独立に強制すること。
  - 評価コストと漏洩防止: ポリシー内で毎行復号関数を呼ばず、索引付き元キーで評価すること。
  - 設定漏れ検出: RLS未設定や所有者/BYPASSRLS迂回時に他テナントIDの復号・列挙が可能にならないこと。
- **検証項目**: 検証環境で制限ロールから他テナントの有効hashidを指定し、RLSが索引付き条件で確実に拒否することを確認します。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: enforcing tenant/scope RLS policies on Chinese document tables so full-text searches never return matching rows outside caller scope.
  - Evaluation cost & leak prevention: combining indexed RLS predicates with GIN full-text scans cleanly and watching for leaky custom functions ordered ahead of RLS checks.
  - Misconfiguration detection: verifying any helper search views respect caller RLS context rather than executing as privileged owners.
- **Verification**: Run Chinese keyword searches across multi-tenant fixtures as restricted roles and confirm zero cross-tenant hits or severe policy overhead.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: 中国語文書表にテナント/スコープRLSを適用し、全文検索で権限外の行がヒットしないこと。
  - 評価コストと漏洩防止: 索引付きRLS述語とGIN全文走査を適切に併用し、非LEAKPROOFな独自関数がRLS前に露出しないこと。
  - 設定漏れ検出: 検索補助ビューが特権所有者権限でRLSを迂回しないこと。
- **検証項目**: 検証環境でマルチテナント中国語データを制限ロールで検索し、越境ヒットゼロと実行コスト妥当性を確認します。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: keeping RLS enforcement on typed top-level tenant/owner columns rather than complex unindexed JSON-schema checks inside policies.
  - Evaluation cost & leak prevention: avoiding calling full JSON Schema validation inside row-level USING predicates, and verifying `WITH CHECK` enforces tenant ownership on inserts/updates.
  - Misconfiguration detection: auditing owner/BYPASSRLS roles and ensuring malformed-JSON error messages do not leak existence of hidden rows.
- **Verification**: Test insert/update/select of JSON payloads under restricted roles in staging, checking both RLS isolation and schema validation performance.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: RLS条件は未索引のJSON Schema検証式ではなく型付きテナント/所有者列で強制すること。
  - 評価コストと漏洩防止: 行ごとのUSING述語で重いJSON Schema検証を呼ばず、`WITH CHECK` で挿入・更新の所有権を担保すること。
  - 設定漏れ検出: 所有者/BYPASSRLS迂回を点検し、不正JSONエラーから非表示行の存在が推測されないこと。
- **検証項目**: 検証環境で制限ロールによるJSON挿入/更新/参照を試し、RLS分離と検証コストを確認します。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: confirming Parquet export jobs running under owner/BYPASSRLS roles do not accidentally dump multi-tenant rows into shared unpartitioned files.
  - Evaluation cost & leak prevention: enforcing explicit tenant filters or restricted export roles so Parquet artifacts match authorized RLS scopes.
  - Misconfiguration detection: auditing scheduled export scripts and verifying imported staging tables receive RLS before user exposure.
- **Verification**: Test a staged Parquet export under both a scoped non-BYPASSRLS role and an admin role; confirm exported row sets match intended boundaries.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: 所有者/BYPASSRLS権限のParquet書出ジョブが複数テナント行を共有ファイルへ誤混入させないこと。
  - 評価コストと漏洩防止: 書出結果が認可RLSスコープと一致するよう、明示的フィルタまたは制限書出ロールを用いること。
  - 設定漏れ検出: 定期書出スクリプトを点検し、取込先ステージング表がユーザー公開前にRLS設定済みであること。
- **検証項目**: 検証環境で非BYPASSRLS制限ロールと管理ロールのParquet書出結果を比較し、境界一致を確認します。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: ensuring similarity searches execute under RLS so matching candidates never include records from unauthorized tenants.
  - Evaluation cost & leak prevention: preventing expensive similarity expressions from running on hidden rows before RLS filters narrow the set, and avoiding leaky score disclosure.
  - Misconfiguration detection: auditing views/functions wrapping similarity queries so they do not inadvertently bypass caller RLS.
- **Verification**: Run similarity queries as restricted tenant roles against multi-tenant fixtures in staging; confirm zero cross-tenant leakage and review `EXPLAIN` filter order.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: 類似度検索をRLS配下で実行し、権限外テナントの候補行が混入しないこと。
  - 評価コストと漏洩防止: 高負荷な類似度計算がRLS絞り込み前の非表示行へ走らないよう評価順を意識し、スコア経由の漏洩を防ぐこと。
  - 設定漏れ検出: 類似度検索を包むビュー/関数が呼出元のRLSを意図せず迂回しないこと。
- **検証項目**: 検証環境で制限テナントロールから類似度検索を実行し、越境漏洩ゼロと `EXPLAIN` フィルタ順を確認します。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: recognizing kcache tracks instance-wide OS/query stats rather than user table RLS rows, so access to kcache views should be limited to authorized operators.
  - Evaluation cost & leak prevention: using kcache CPU/I/O deltas to spot expensive RLS policy subqueries introduced on high-volume tables.
  - Misconfiguration detection: confirming non-privileged application roles cannot query kcache views to infer activity from other tenants.
- **Verification**: Verify restricted app roles cannot read kcache telemetry views in staging, and capture baseline OS cost before/after enabling RLS policies.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: kcacheはインスタンス全体のOS/クエリ統計を扱うため、参照権限を運用ロールへ限定すること。
  - 評価コストと漏洩防止: 高頻度テーブルへのRLSポリシー追加に伴う重いサブクエリ負荷をkcache差分で検知すること。
  - 設定漏れ検出: 非特権アプリロールからkcacheビューを参照し他テナント負荷を推測できないこと。
- **検証項目**: 検証環境で制限アプリロールのkcache参照不可を確認し、RLS適用前後のOS負荷ベースラインを比較します。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: restricting pg_statsinfo snapshot/repository tables to monitoring roles rather than exposing cross-tenant query metadata to app users.
  - Evaluation cost & leak prevention: tracking slow queries caused by poorly indexed RLS predicates inside operational snapshots.
  - Misconfiguration detection: auditing role grants (`BYPASSRLS` / superuser usage) on reporting views and verifying repository table access controls.
- **Verification**: Confirm restricted app roles lack access to pg_statsinfo tables in staging and verify slow RLS-policy queries appear in monitoring reports.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: pg_statsinfoのスナップショット/リポジトリ表は監視ロール限定とし、アプリ利用者へ越境メタデータを露出させないこと。
  - 評価コストと漏洩防止: 索引不足のRLS述語に起因するスロークエリを運用スナップショットで捕捉すること。
  - 設定漏れ検出: レポートビューのロール権限（`BYPASSRLS`/特権利用）とリポジトリ表アクセス制御を点検すること。
- **検証項目**: 検証環境で制限アプリロールからpg_statsinfo表へアクセス不可であること、遅いRLSクエリが監視に載ることを確認します。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: enforcing RLS on tokenized document tables and checking whether shared custom dictionary tables require separate read/write isolation.
  - Evaluation cost & leak prevention: keeping RLS predicates indexed on tenant/owner columns rather than running tokenization inside USING clauses.
  - Misconfiguration detection: verifying search pipelines execute as non-BYPASSRLS roles when serving tenant-scoped queries.
- **Verification**: Test tenant-scoped token queries under restricted roles in staging and verify shared dictionary tables cannot be modified by untrusted users.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: トークン化文書表へRLSを適用し、共有辞書表にも読み書き分離が必要か確認すること。
  - 評価コストと漏洩防止: USING句内でトークン化を実行せず、テナント/所有者列の索引付き条件で評価すること。
  - 設定漏れ検出: テナント向け検索パイプラインが非BYPASSRLSロールで実行されていること。
- **検証項目**: 検証環境で制限ロールからテナント単位トークン照会を行い、非特権ユーザーが共有辞書を変更できないことを確認します。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: pairing UUIDv7 primary keys with explicit tenant/owner RLS policies (UUIDv7 uniqueness never replaces authorization).
  - Evaluation cost & leak prevention: ensuring RLS policies filter on indexed tenant columns, and noting UUIDv7 embeds creation timestamps that should not leak sensitive timing across tenants.
  - Misconfiguration detection: testing direct lookups by another tenant's UUIDv7 under a restricted role and auditing owner/BYPASSRLS roles.
- **Verification**: Attempt reading/updating another tenant's UUIDv7 row as a restricted role in staging; confirm RLS blocks access cleanly.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: UUIDv7の一意性は認可の代替にならないため、明示的なテナント/所有者RLSポリシーを併用すること。
  - 評価コストと漏洩防止: 索引付きテナント列で評価し、UUIDv7に埋め込まれた生成時刻が越境露出しないよう制御すること。
  - 設定漏れ検出: 制限ロールから他テナントUUIDv7の直接参照を試み、所有者/BYPASSRLS迂回を点検すること。
- **検証項目**: 検証環境で制限ロールから他テナントのUUIDv7行へ参照/更新を試み、RLSが確実に遮断することを確認します。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: noting foreign tables do not support native PostgreSQL RLS policies; expose access strictly through controlled views or scoped procedures.
  - Evaluation cost & leak prevention: revoking direct SELECT/INSERT on `sqlite_fdw` foreign tables from untrusted roles to prevent bypassing application scoping.
  - Misconfiguration detection: verifying OS file permissions on the backing SQLite file and auditing owner/BYPASSRLS roles.
- **Verification**: Confirm restricted roles cannot query the raw `sqlite_fdw` foreign table directly in staging and authorized queries return only scoped rows.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: 外部テーブルにはPostgreSQLネイティブRLSを直接設定できないため、制御付きビューや手順経由でのみ公開すること。
  - 評価コストと漏洩防止: 非特権ロールの `sqlite_fdw` 外部表直接アクセスを剥奪し、アプリ側スコープ迂回を防ぐこと。
  - 設定漏れ検出: SQLiteファイル本体のOS権限と所有者/BYPASSRLSロールの利用範囲を点検すること。
- **検証項目**: 検証環境で制限ロールから `sqlite_fdw` 外部表へ直接照会できないことと、正規経路の絞り込みを確認します。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: enforcing tenant/scope RLS policies on embedding tables so ANN searches never surface vectors belonging to unauthorized tenants.
  - Evaluation cost & leak prevention: verifying indexed RLS predicates interact cleanly with ANN scans (avoiding excessive post-filter leakage or empty top-K results).
  - Misconfiguration detection: auditing vector search helper functions and views so they run with caller permissions instead of bypassing RLS.
- **Verification**: Run ANN queries as distinct restricted tenant roles in staging; verify zero cross-tenant vectors returned and inspect query latency.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: 埋め込みテーブルへテナント/スコープRLSを適用し、ANN検索で権限外ベクトルが返らないこと。
  - 評価コストと漏洩防止: 索引付きRLS述語とANN走査の相互作用を確認し、事後フィルタによる空結果や過負荷を防ぐこと。
  - 設定漏れ検出: ベクトル検索補助関数・ビューが特権権限でRLSを迂回しないこと。
- **検証項目**: 検証環境で別テナント制限ロールからANN検索を実行し、越境ベクトルゼロと応答時間を確認します。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Row-level security (RLS) checks**:
  - RLS behavior & BYPASSRLS: applying tenant/scope RLS policies to Chinese full-text tables so SCWS keyword queries never leak unauthorized documents.
  - Evaluation cost & leak prevention: pairing indexed RLS predicates with GIN full-text scans and keeping non-LEAKPROOF helper functions behind policy boundaries.
  - Misconfiguration detection: auditing custom search views and confirming owner/BYPASSRLS roles are restricted to maintenance only.
- **Verification**: Execute Chinese full-text searches under restricted tenant roles in staging; confirm zero cross-tenant matches and acceptable query plans.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **行レベルセキュリティ（RLS）の確認観点**:
  - RLS挙動とBYPASSRLS: 中国語全文検索テーブルへテナント/スコープRLSを適用し、SCWS検索で権限外文書が漏れないこと。
  - 評価コストと漏洩防止: 索引付きRLS述語とGIN走査を併用し、非LEAKPROOFな補助関数をポリシー境界外へ出さないこと。
  - 設定漏れ検出: 検索ビューの権限と、所有者/BYPASSRLSロールの保守用途限定を点検すること。
- **検証項目**: 検証環境で制限テナントロールから中国語全文検索を実行し、越境一致ゼロと実行計画の妥当性を確認します。

