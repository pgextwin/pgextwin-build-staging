# Approved 16 Multi-Tenant Isolation & Schema Design Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: Gemini App Task (`GeminiアプリTask担当`)
> Theme: Multi-Tenant Isolation & Schema Design Confirmation Cards / マルチテナント分離・スキーマ設計確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)

## Overlap Check & Theme Pivot

The requested theme ("Data retention & lifecycle inventory cards / データ保持・ライフサイクル棚卸し確認カード") overlapped with existing staging draft PRs:

- **#2011** (`32e07fcbcea80b1522ad57233386de0aa254e418`, `rehearsal/approved-16-capacity-archive-cards-en-ja-v1`)
- **#2016** (`36f0c6ee2ea3a12af530b72fba4528f098a7571e`, `rehearsal/approved-16-audit-log-evidence-cards-en-ja-v1`)
- **#2023** (`e30a31f556a1c77b2ca386d5956dcbe20691270f`, `rehearsal/approved-16-decommission-retirement-cards-en-ja-v1`)

Therefore, this draft pivots to an uncovered theme: **Multi-Tenant Isolation & Schema Design Confirmation Cards (EN/JA, 32 units)**.

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Isolation Model**: Shared database with tenant-scoped tables or schemas can safely share the hll extension installed in a controlled schema, keeping tenant HLL sketches separated by table/RLS or schema boundaries.
- **Schema & Role Checks**:
  - Keep the hll extension installed in a dedicated read-only extension schema rather than writable tenant schemas.
  - Include tenant identifiers in sketch keys or partition tables per tenant so unions never blend unrelated tenants.
  - Verify tenant roles cannot create or alter objects inside the extension schema.
- **Cross-Tenant Risks**: Accidental cross-tenant HLL union queries missing a tenant predicate, or search_path hijacking if tenant roles can create shadow functions in writable schemas.
- **Verification Steps**: Run union and cardinality queries across two synthetic staging tenants under distinct roles and confirm zero leakage or combined counts without explicit privileged aggregation.
- **Evidence to Record**: Chosen isolation pattern (RLS vs schema-per-tenant), extension schema permission summary, and synthetic two-tenant query test note.

#### JA
- **分離モデル**: hll 拡張機能は制御された専用スキーマに配置して共有し、テナントごとの HLL スケッチはテーブル＋RLS またはテナント別スキーマ境界で分離する。
- **スキーマ・ロール確認観点**:
  - 書き込み可能なテナントスキーマではなく、参照専用の拡張機能用スキーマに hll を配置する。
  - union 処理で別テナントが混ざらないよう、スケッチキーへのテナント識別子付与またはテーブル分割を行う。
  - テナントロールが拡張機能用スキーマ内にオブジェクトを作成・変更できないことを確認する。
- **クロス・テナントのリスク**: テナント条件欠落による誤ったクロス・テナント union 集計、または書き込み可能スキーマでの同名関数作成に伴う search_path ハイジャック。
- **検証手順**: 検証用の疑似2テナントを別ロールで作成し、明示的な特権集計なしでは他テナント件数が混入しないことを確認する。
- **記録すべき証跡**: 採用した分離方式（RLS／スキーマ分離）、拡張機能スキーマ権限サマリ、疑似2テナント検証メモ。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Isolation Model**: Stateless ICU collation and normalization functions can be shared safely across tenants on PG18 when locale selection is explicit per column or query.
- **Schema & Role Checks**:
  - Place icu_ext in a shared, non-writable extension schema accessible to tenant roles for execution only.
  - Avoid relying on mutable session-wide locale defaults when tenants require distinct languages or collations.
  - Confirm tenant-specific indexes explicitly specify the intended collation definition.
- **Cross-Tenant Risks**: Locale bleed between tenants sharing pooled connections if session locale settings are changed outside transactions, or inconsistent sorting across tenant views.
- **Verification Steps**: Execute sorting and normalization checks for two tenants with distinct locales on reused connections and confirm deterministic tenant-specific ordering.
- **Evidence to Record**: Per-tenant locale specification policy, schema-qualification check note, and two-tenant collation test output.

#### JA
- **分離モデル**: PG18 上のステートレスな ICU 照合・正規化関数は、列またはクエリごとにロケールを明示する前提でテナント間共有できる。
- **スキーマ・ロール確認観点**:
  - icu_ext はテナントロールが実行のみ可能な、書き込み不可の共有拡張機能スキーマに配置する。
  - テナントごとに言語・照合順序が異なる場合、可変のセッション既定ロケールへ依存しない設計とする。
  - テナント固有インデックスで意図する照合順序定義を明示指定しているか確認する。
- **クロス・テナントのリスク**: トランザクション外でのセッションロケール変更によるプール接続越しのロケール混入、またはテナントビュー間での並び順不整合。
- **検証手順**: 再利用接続上で異なるロケールを持つ疑似2テナントのソート・正規化を実行し、決定論的なテナント別順序を確認する。
- **記録すべき証跡**: テナント別ロケール指定方針、スキーマ修飾確認メモ、2テナント照合順序テスト結果。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Isolation Model**: External ODBC data sources require strict per-tenant isolation: assign dedicated foreign servers and user mappings per tenant role (or isolate tenants into separate databases).
- **Schema & Role Checks**:
  - Never share a privileged generic user mapping across multiple tenant roles.
  - Restrict CREATE SERVER and USAGE ON FOREIGN SERVER grants strictly to intended tenant roles.
  - Ensure foreign table schemas and names cannot expose another tenant's external tables.
- **Cross-Tenant Risks**: Cross-tenant data access through a shared foreign-server user mapping, or noisy-neighbor saturation when one tenant's slow ODBC query exhausts shared backends.
- **Verification Steps**: Attempt to query Tenant A's foreign table using Tenant B's staging role and confirm permission denial; verify isolated credentials on the target ODBC source.
- **Evidence to Record**: Redacted foreign-server/user-mapping isolation matrix, role denial verification note, and resource-isolation decision.

#### JA
- **分離モデル**: 外部 ODBC 接続先はテナントごとの厳格な分離が必要。テナントロール別に外部サーバーとユーザーマッピングを分ける（または DB 自体を分離する）。
- **スキーマ・ロール確認観点**:
  - 高権限の共通ユーザーマッピングを複数テナントロールで共有しない。
  - CREATE SERVER および USAGE ON FOREIGN SERVER 権限を該当テナントロールのみに限定する。
  - 外部テーブルのスキーマ・名称設計で他テナントの外部テーブルが参照可能にならないよう制御する。
- **クロス・テナントのリスク**: 共有ユーザーマッピング経由の他テナントデータ閲覧、または一部テナントの遅延 ODBC クエリによるバックエンド占有（ノイジーネイバー）。
- **検証手順**: テナント B の検証ロールからテナント A の外部テーブル参照を試みて拒否されることを確認し、接続先資格情報の分離を検証する。
- **記録すべき証跡**: マスク済み外部サーバー／ユーザーマッピング分離マトリクス、拒否確認ログ、リソース分離方針。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Isolation Model**: Multi-tenant GraphQL access depends on enforcing Row-Level Security (RLS) with transaction-local tenant claims or separating tenants into dedicated schemas exposed per role.
- **Schema & Role Checks**:
  - Enable and force RLS on every tenant-owned table exposed through GraphQL.
  - Bind GraphQL role switching and tenant context strictly with SET LOCAL inside each request transaction.
  - Restrict schema introspection visibility so tenants cannot enumerate schemas or columns belonging to others.
- **Cross-Tenant Risks**: Missing RLS policy allowing full-table GraphQL reads across tenants, or stale tenant claim values persisting across pooled connections.
- **Verification Steps**: Send staging GraphQL queries and mutations as Tenant A targeting Tenant B identifiers and confirm zero rows returned or denied access.
- **Evidence to Record**: RLS coverage checklist for exposed tables, redacted GraphQL cross-tenant denial transcript, and role/claim scoping summary.

#### JA
- **分離モデル**: マルチテナント環境での GraphQL 公開は、トランザクションローカルなテナントクレームを用いた RLS 強制、またはロール別のスキーマ分離によって保護する。
- **スキーマ・ロール確認観点**:
  - GraphQL で公開する全テナント対象テーブルに RLS を有効化・強制適用する。
  - ロール切替とテナントコンテキスト設定をリクエストごとのトランザクション内（SET LOCAL）に限定する。
  - イントロスペクション経由で他テナントのスキーマや列構造が列挙されないよう権限を制御する。
- **クロス・テナントのリスク**: RLS ポリシー設定漏れによる全テナント横断読み取り、またはプール接続越しでの古いテナントクレーム残留。
- **検証手順**: テナント A の権限でテナント B の ID を指定した GraphQL 参照・更新を実行し、0件返却または拒否となることを確認する。
- **記録すべき証跡**: 公開テーブル別 RLS 適用チェックリスト、マスク済みクロス・テナント拒否ログ、ロール／クレーム設定方針。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Isolation Model**: The hashids extension itself can be shared safely in a read-only schema, while per-tenant salt policies determine whether encoded IDs are tenant-isolated or globally unique.
- **Schema & Role Checks**:
  - Install pg_hashids in a shared, non-writable schema and invoke functions with schema qualification.
  - Document whether salts are per-tenant (stored securely outside public tables) or application-wide.
  - Ensure hashid decoding alone never replaces explicit tenant authorization or RLS checks.
- **Cross-Tenant Risks**: Assuming obfuscated hashids act as tenant access control, or reusing another tenant's salt if stored in shared session GUCs.
- **Verification Steps**: Decode an encoded ID from Tenant A under Tenant B's authorization context and confirm database-level RLS/filters still deny access.
- **Evidence to Record**: Salt-scoping policy (global vs per-tenant), authorization independence confirmation note, and cross-tenant test summary.

#### JA
- **分離モデル**: pg_hashids 拡張機能自体は参照専用スキーマで共有できる。エンコード ID をテナント分離するか全体一意とするかは、ソルト管理方針で明確化する。
- **スキーマ・ロール確認観点**:
  - pg_hashids を書き込み不可の共有スキーマに配置し、スキーマ修飾付きで呼び出す。
  - ソルトをテナント別にするかアプリ共通にするかを文書化し、公開テーブル外で安全に管理する。
  - hashids の難読化だけでテナント認可・RLS チェックを代替しない設計を徹底する。
- **クロス・テナントのリスク**: 難読化 ID をアクセス制御の代替と誤認すること、または共有セッション GUC 経由で別テナントのソルトを参照してしまうこと。
- **検証手順**: テナント A 由来のエンコード ID をテナント B のコンテキストで指定し、DB 側の RLS・フィルタで確実に拒否されることを確認する。
- **記録すべき証跡**: ソルト適用範囲方針（全体共通／テナント別）、認可分離の確認メモ、クロス・テナント検証サマリ。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Isolation Model**: Full-text tokenization can share the base extension while isolating tenant documents via RLS or per-tenant schemas; custom dictionaries must be evaluated for whether tenant-specific terms can be shared.
- **Schema & Role Checks**:
  - Keep tenant documents and GIN/text-search indexes separated by tenant schema or protected with RLS.
  - Clarify whether custom dictionary entries are global or contain sensitive tenant-specific vocabulary.
  - Restrict dictionary-management permissions strictly to platform administrators.
- **Cross-Tenant Risks**: Leaking confidential business terms into a shared global custom dictionary, or missing tenant predicates in full-text ranking queries.
- **Verification Steps**: Search for a synthetic term present only in Tenant A's staging documents while authenticated as Tenant B and confirm zero matches.
- **Evidence to Record**: Dictionary-sharing decision (global vs restricted), RLS/schema isolation note, and two-tenant search test result.

#### JA
- **分離モデル**: ベース拡張機能は共有しつつ、テナント文書は RLS またはスキーマ分離で保護する。カスタム辞書を利用する場合は、テナント固有語句を共有可能か事前に判定する。
- **スキーマ・ロール確認観点**:
  - テナント文書および全文検索インデックスをテナント別スキーマまたは RLS で保護する。
  - カスタム辞書の登録語句が全体共通か、秘匿性の高いテナント固有語句を含むかを明確にする。
  - 辞書管理権限をプラットフォーム管理者のみに限定する。
- **クロス・テナントのリスク**: 共有グローバル辞書への秘匿業務語句の混入、または全文検索クエリでのテナント条件欠落。
- **検証手順**: テナント A の検証文書にのみ存在する疑似語句をテナント B の権限で検索し、0件となることを確認する。
- **記録すべき証跡**: 辞書共有可否の判断記録、RLS／スキーマ分離メモ、2テナント検索テスト結果。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Isolation Model**: Stateless JSON Schema validation shares the extension cleanly in a non-writable schema while keeping tenant-specific schemas/constraints scoped to tenant tables.
- **Schema & Role Checks**:
  - Install pg_jsonschema in a dedicated extension schema inaccessible for DDL edits by tenant roles.
  - If schemas are stored in a lookup table, enforce tenant isolation/RLS so one tenant cannot overwrite another tenant's validation rules.
  - Verify constraint definitions apply identically across newly provisioned tenant schemas.
- **Cross-Tenant Risks**: Cross-tenant tampering with stored JSON Schema definitions causing valid writes to fail or invalid payloads to bypass checks.
- **Verification Steps**: Confirm Tenant B cannot alter or read Tenant A's private validation schemas and verify invalid-payload rejection remains intact for both.
- **Evidence to Record**: Schema-definition storage ownership note, tenant provisioning parity check, and denial test summary.

#### JA
- **分離モデル**: ステートレスな JSON Schema 検証は書き込み不可スキーマで安全に共有し、テナント固有のスキーマ定義・制約はテナントテーブル側で分離管理する。
- **スキーマ・ロール確認観点**:
  - テナントロールが DDL 変更できない専用拡張機能スキーマに pg_jsonschema を配置する。
  - 検証スキーマを管理テーブルに保持する場合は RLS 等で分離し、他テナントのルール上書きを防ぐ。
  - 新規作成されたテナントスキーマにも同等の制約定義が漏れなく適用されるか確認する。
- **クロス・テナントのリスク**: 保存済み JSON Schema 定義のクロス・テナント改ざんによる正常登録失敗または不正ペイロード通過。
- **検証手順**: テナント B がテナント A の非公開検証スキーマを参照・変更できないこと、および双方で不正ペイロードが拒否されることを確認する。
- **記録すべき証跡**: スキーマ定義の保管・所有権方針、新規テナント払い出し時の整合確認メモ、拒否テストサマリ。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Isolation Model**: File-based Parquet import/export poses high cross-tenant path risks; restrict extension execution to platform-controlled export jobs or strictly segregated tenant storage prefixes.
- **Schema & Role Checks**:
  - Do not grant arbitrary file-path Parquet read/write privileges directly to untrusted tenant database roles.
  - Enforce tenant-scoped storage prefixes and validate paths before executing export/import jobs.
  - Ensure export queries include mandatory tenant filtering or run under tenant-scoped RLS.
- **Cross-Tenant Risks**: Path traversal or misconfigured export paths letting one tenant read or overwrite another tenant's Parquet files.
- **Verification Steps**: Verify an export/import attempt targeting another tenant's staging prefix is blocked and confirm exported row counts match only the requesting tenant.
- **Evidence to Record**: Privilege-restriction policy (admin/job role vs tenant role), storage-prefix isolation design, and path-denial test note.

#### JA
- **分離モデル**: ファイルベースの Parquet 入出力はパス経由のクロス・テナントリスクが高いため、実行権限を基盤制御のジョブに限定するか、厳格に分離したテナント別保存先プレフィックスを強制する。
- **スキーマ・ロール確認観点**:
  - 任意のファイルパスを指定できる Parquet 読み書き権限を非信頼テナントロールへ直接付与しない。
  - 入出力ジョブ実行前にテナント別保存先プレフィックスとパス妥当性を検証する。
  - エクスポートクエリに必須のテナントフィルタを含めるか、テナント別 RLS 下で実行する。
- **クロス・テナントのリスク**: パストラバーサルや出力先誤設定により、他テナントの Parquet ファイルを閲覧・上書きしてしまう事象。
- **検証手順**: 他テナントの検証プレフィックスを指定した入出力が拒否されること、および出力件数が要求テナント分のみであることを確認する。
- **記録すべき証跡**: 実行権限限定方針（管理／ジョブ／テナント）、保存先プレフィックス分離設計、パス拒否検証メモ。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Isolation Model**: Core similarity functions can share a read-only extension schema while tenant data comparisons remain strictly scoped by RLS or tenant-specific schemas.
- **Schema & Role Checks**:
  - Place pg_similarity in a non-writable shared schema and avoid creating tenant-writable shadow operators.
  - Scope similarity threshold GUC changes strictly with SET LOCAL inside tenant request transactions.
  - Verify matching queries always filter candidate rows to the requesting tenant before scoring.
- **Cross-Tenant Risks**: Leaking threshold overrides across tenants on pooled connections, or comparing against another tenant's records when predicates are omitted.
- **Verification Steps**: Run matching queries for two synthetic tenants with distinct thresholds and confirm zero cross-tenant candidate leakage.
- **Evidence to Record**: GUC scoping confirmation (SET LOCAL), candidate-filtering check note, and two-tenant matching verification summary.

#### JA
- **分離モデル**: 中核の類似度関数は参照専用の拡張機能スキーマで共有し、比較対象のテナントデータは RLS またはテナント別スキーマで厳格に分離する。
- **スキーマ・ロール確認観点**:
  - pg_similarity を書き込み不可の共有スキーマに配置し、テナント側での同名演算子作成を防ぐ。
  - 類似度しきい値 GUC の変更は、テナントリクエストのトランザクション内で SET LOCAL に限定する。
  - 照合クエリではスコア計算前に必ず要求テナントの対象行へ絞り込む。
- **クロス・テナントのリスク**: プール接続越しでのしきい値上書き漏れ、または条件漏れによる他テナントレコードとの比較混入。
- **検証手順**: 異なるしきい値を使う疑似2テナントで照合クエリを実行し、他テナント候補が一切混入しないことを確認する。
- **記録すべき証跡**: GUC スコープ確認（SET LOCAL）、候補絞り込み確認メモ、2テナント照合検証サマリ。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Isolation Model**: Instance-wide resource statistics expose cross-tenant query patterns and must be restricted strictly to platform/operations monitoring roles.
- **Schema & Role Checks**:
  - Revoke view access on kcache/statement statistics from all tenant application roles.
  - Confirm tenant-specific database accounts cannot inspect other tenants' SQL text or resource fingerprints.
  - Document how platform operators sanitize query metrics before sharing insights with individual tenants.
- **Cross-Tenant Risks**: Exposing another tenant's SQL structure, literals, or workload volume if monitoring views are readable by tenant roles.
- **Verification Steps**: Attempt to query kcache views using a staging tenant role and verify permission denial; confirm platform monitoring role retains expected visibility.
- **Evidence to Record**: Monitoring-role access matrix, tenant-role denial output, and metric-sharing sanitization guideline.

#### JA
- **分離モデル**: インスタンス全体のリソース統計は複数テナントのクエリ傾向を含むため、参照権限は基盤・運用監視ロールのみに厳格に限定する。
- **スキーマ・ロール確認観点**:
  - kcache／ステートメント統計ビューの参照権限を全テナント用アプリロールから剥奪する。
  - テナント固有 DB アカウントが他テナントの SQL 構造やリソース指標を参照できないことを確認する。
  - 個別テナントへ調査結果を共有する前のサニタイズ方針を明文化する。
- **クロス・テナントのリスク**: 監視ビューがテナントロールから参照可能になっている場合、他テナントの SQL 構造・負荷傾向が露出するリスク。
- **検証手順**: 検証用テナントロールから kcache ビュー参照を試みて拒否されること、および基盤監視ロールからは参照可能なことを確認する。
- **記録すべき証跡**: 監視ロール権限マトリクス、テナントロール拒否ログ、指標共有時のサニタイズ方針。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Isolation Model**: Centralized PG18 snapshots and diagnostic logs aggregate cluster-wide activity and belong strictly in an administrator-only operations boundary.
- **Schema & Role Checks**:
  - Isolate the pg_statsinfo repository schema from tenant roles with zero read/write grants.
  - Ensure alert/log extracts shared externally are filtered to exclude unrelated tenant names, queries, or identifiers.
  - Verify tenant roles cannot trigger snapshots or alter repository retention policies.
- **Cross-Tenant Risks**: Information disclosure of multi-tenant cluster activity through unrestricted repository access or unredacted diagnostic exports.
- **Verification Steps**: Confirm staging tenant roles are denied access to repository tables/views while authorized operations roles can inspect snapshots.
- **Evidence to Record**: Repository schema grant summary, tenant-role denial confirmation, and redacted external-reporting checklist.

#### JA
- **分離モデル**: PG18 上の集中スナップショットおよび診断ログはクラスタ全体の活動を集約するため、管理者専用の運用境界内に厳格に隔離する。
- **スキーマ・ロール確認観点**:
  - pg_statsinfo リポジトリスキーマに対してテナントロールの参照・更新権限を一切付与しない。
  - 外部へ共有するアラート・ログ抜粋から、無関係なテナント名・クエリ・識別子を除外する。
  - テナントロールからスナップショット起動や保持方針変更ができないことを確認する。
- **クロス・テナントのリスク**: リポジトリへの無制限アクセスや未マスク診断出力を通じた、他テナント活動情報の漏えい。
- **検証手順**: 検証用テナントロールでリポジトリテーブル・ビュー参照が拒否され、運用ロールからは確認できることを検証する。
- **記録すべき証跡**: リポジトリスキーマ権限サマリ、テナントロール拒否確認ログ、外部報告時マスク確認リスト。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Isolation Model**: Base tokenization functions can be shared safely in a read-only schema while tenant corpora, token tables, and any private model/dictionary configs are kept isolated.
- **Schema & Role Checks**:
  - Keep tenant documents and resulting token arrays protected via RLS or per-tenant schemas.
  - Ensure custom tokenizer configurations do not leak proprietary tenant vocabulary into shared global definitions.
  - Restrict tokenizer configuration DDL/admin operations to platform administrators.
- **Cross-Tenant Risks**: Cross-tenant exposure of proprietary terms through shared custom configs, or missing tenant predicates in downstream retrieval queries.
- **Verification Steps**: Verify Tenant B cannot read Tenant A's tokenized rows or private configuration metadata across distinct staging roles.
- **Evidence to Record**: Shared-vs-private tokenizer config decision, table isolation check note, and two-tenant access denial test.

#### JA
- **分離モデル**: ベースとなるトークナイズ関数は参照専用スキーマで共有し、テナント文書・トークンテーブル・非公開モデル／辞書設定は分離保護する。
- **スキーマ・ロール確認観点**:
  - テナント文書と生成トークン配列を RLS またはテナント別スキーマで保護する。
  - カスタムトークナイザ設定を通じてテナント固有の機密語彙が共有定義へ混入しないようにする。
  - トークナイザ設定の DDL・管理操作権限を基盤管理者のみに限定する。
- **クロス・テナントのリスク**: 共有カスタム設定経由の固有語彙露出、または後段検索クエリでのテナント条件欠落。
- **検証手順**: 別ロールの疑似2テナント検証で、テナント B がテナント A のトークン行や非公開設定を参照できないことを確認する。
- **記録すべき証跡**: トークナイザ設定の共有／個別分離方針、テーブル分離確認メモ、2テナント拒否検証記録。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Isolation Model**: Stateless UUIDv7 generation is safe to share globally across tenants; tenant isolation remains enforced by table design, RLS, and authorization logic.
- **Schema & Role Checks**:
  - Install pg_uuidv7 in a shared, non-writable extension schema accessible to tenant roles.
  - Remember UUIDv7 timestamps reveal approximate record creation time; assess whether that metadata is acceptable if IDs are externally visible.
  - Never treat UUIDv7 unpredictability as a substitute for explicit tenant RLS/ownership checks.
- **Cross-Tenant Risks**: Minor timing metadata disclosure for externally exposed IDs, or unauthorized cross-tenant lookup if ownership checks are omitted.
- **Verification Steps**: Confirm Tenant B cannot read Tenant A's row even when supplied with Tenant A's exact UUIDv7 primary key.
- **Evidence to Record**: Timestamp-metadata exposure review note, RLS ownership verification summary, and cross-tenant lookup denial test.

#### JA
- **分離モデル**: ステートレスな UUIDv7 生成はテナント間で安全に共有できる。テナント分離はテーブル設計・RLS・認可ロジックで担保する。
- **スキーマ・ロール確認観点**:
  - テナントロールから参照可能な書き込み不可の共有スキーマに pg_uuidv7 を配置する。
  - UUIDv7 には生成時刻のおおよその情報が含まれるため、外部公開 ID として許容できるか評価する。
  - UUIDv7 の推測困難さをテナント RLS・所有権チェックの代替としない。
- **クロス・テナントのリスク**: 外部公開 ID における生成時刻メタデータの露出、または所有権チェック欠落による他テナント行の参照。
- **検証手順**: テナント A の正確な UUIDv7 主キーを指定しても、テナント B からは参照・更新が拒否されることを確認する。
- **記録すべき証跡**: 時刻メタデータ露出の評価メモ、RLS 所有権検証サマリ、クロス・テナント参照拒否テスト結果。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Isolation Model**: Each tenant requiring external SQLite data must have strictly segregated database files, dedicated foreign servers, and role-scoped user mappings (or isolated PostgreSQL databases).
- **Schema & Role Checks**:
  - Assign distinct OS file paths and foreign-server definitions per tenant; never mix tenants in a shared writable SQLite file without strong controls.
  - Restrict foreign-server USAGE and table SELECT/MODIFY grants strictly to the owning tenant role.
  - Validate OS-level file permissions so no untrusted process or path traversal targets another tenant's SQLite file.
- **Cross-Tenant Risks**: Cross-tenant reads/writes via shared foreign servers, or lock contention where one tenant's write blocks another tenant sharing the same file.
- **Verification Steps**: Attempt to query Tenant A's SQLite foreign table as Tenant B and verify denial; confirm separate underlying file paths.
- **Evidence to Record**: Per-tenant file-path & foreign-server mapping summary, permission-denial log, and lock-isolation confirmation.

#### JA
- **分離モデル**: 外部 SQLite データを利用するテナントごとに、対象ファイル・外部サーバー・ロール別ユーザーマッピングを厳格に分離する（または PostgreSQL DB 自体を分離する）。
- **スキーマ・ロール確認観点**:
  - テナントごとに OS ファイルパスと外部サーバー定義を分離し、厳格な制御なしに同一の更新可能 SQLite ファイルを共有しない。
  - 外部サーバーの USAGE およびテーブル権限を所有テナントロールのみに限定する。
  - OS 側のファイル権限を確認し、他テナントの SQLite ファイルへのアクセスやパス誤指定を防ぐ。
- **クロス・テナントのリスク**: 共有外部サーバー経由の他テナント参照・更新、または同一ファイル共有時のロック競合による別テナント処理の阻害。
- **検証手順**: テナント B の権限でテナント A の SQLite 外部テーブル参照を試みて拒否されること、および実体ファイルパスが別であることを確認する。
- **記録すべき証跡**: テナント別ファイルパス／外部サーバー対応サマリ、権限拒否ログ、ロック分離確認メモ。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Isolation Model**: Vector collections can isolate tenants via separate schemas/tables or shared tables with RLS and mandatory tenant filtering; consider noisy-neighbor effects on index builds and similarity scans.
- **Schema & Role Checks**:
  - Enforce RLS or dedicated tenant tables so top-k approximate nearest-neighbor queries never return another tenant's embeddings.
  - Verify filtered-search behavior so tenant predicates apply cleanly without dropping expected recall for smaller tenants.
  - Isolate large tenant index builds or bulk ingestion jobs from shared application pools.
- **Cross-Tenant Risks**: Missing tenant filter returning another tenant's similar documents, or large-tenant embeddings dominating shared index recall/latency for smaller tenants.
- **Verification Steps**: Insert distinguishable synthetic embeddings for Tenant A and Tenant B, run top-k queries as Tenant B, and confirm zero Tenant A vectors appear.
- **Evidence to Record**: Isolation model (shared+RLS vs per-tenant table), filtered-recall check note, and two-tenant top-k isolation test output.

#### JA
- **分離モデル**: ベクトルデータ分離はスキーマ／テーブル分離または RLS＋必須テナントフィルタで実現する。インデックス構築・類似検索におけるノイジーネイバー影響も考慮する。
- **スキーマ・ロール確認観点**:
  - top-k 近似近傍検索で他テナントの埋め込みベクトルが返らないよう、RLS または専用テーブルを徹底する。
  - フィルタ付き検索において、データ量の少ないテナントの再現率が著しく落ちないか確認する。
  - 大規模テナントのインデックス構築や一括投入は共有アプリプールから分離する。
- **クロス・テナントのリスク**: テナント条件欠落による他テナント類似文書の返却、または大規模テナントによる共有インデックスの再現率・レイテンシ圧迫。
- **検証手順**: テナント A・B に識別可能な疑似埋め込みを投入し、テナント B 権限の top-k 検索結果に A のベクトルが含まれないことを確認する。
- **記録すべき証跡**: 分離方式（共有＋RLS／専用テーブル）、フィルタ付き再現率確認メモ、2テナント top-k 分離テスト結果。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Isolation Model**: Core Chinese parsing can share a read-only extension schema while tenant documents stay separated by RLS or schemas; review custom dictionary sharing carefully.
- **Schema & Role Checks**:
  - Isolate tenant text-search documents and indexes via RLS or per-tenant schemas.
  - Scope parser option GUC overrides strictly with SET LOCAL inside request transactions.
  - Restrict custom dictionary edits strictly to platform administrators and confirm no confidential tenant terms leak globally.
- **Cross-Tenant Risks**: GUC option bleed across tenants on pooled connections, proprietary terms exposed via shared custom dictionaries, or missing tenant filters in search queries.
- **Verification Steps**: Search for a synthetic keyword present only in Tenant A as Tenant B and verify zero results; test distinct parser GUC values under reused connections.
- **Evidence to Record**: Custom-dictionary governance policy, SET LOCAL verification note, and two-tenant search isolation summary.

#### JA
- **分離モデル**: 中国語全文解析のベース拡張機能は参照専用スキーマで共有し、テナント文書は RLS またはスキーマ分離で保護する。カスタム辞書の共有可否は個別に審査する。
- **スキーマ・ロール確認観点**:
  - テナントの全文検索文書およびインデックスを RLS またはテナント別スキーマで分離する。
  - パーサー設定 GUC の上書きはリクエストごとのトランザクション内（SET LOCAL）に限定する。
  - カスタム辞書編集権限を基盤管理者のみに限定し、テナント固有の秘匿語句を全体辞書へ混ぜない。
- **クロス・テナントのリスク**: プール接続越しでの GUC 設定漏れ、共有カスタム辞書経由の固有語句露出、または検索クエリのテナント条件欠落。
- **検証手順**: テナント A のみに含まれる疑似キーワードをテナント B で検索して 0 件となること、および再利用接続で GUC 設定が独立することを確認する。
- **記録すべき証跡**: カスタム辞書ガバナンス方針、SET LOCAL 確認メモ、2テナント検索分離サマリ。

