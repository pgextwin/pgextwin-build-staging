# Approved 16 UAT & Acceptance Sign-Off Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: Gemini App Task (`GeminiアプリTask担当`)
> Theme: User Acceptance Testing (UAT) & Acceptance Sign-Off Confirmation Cards / 運用受け入れ試験（UAT）・検収サインオフ確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)

## Overlap Check & Theme Pivot

The requested theme ("User education & onboarding confirmation cards / 利用者教育・オンボーディング確認カード") overlapped with existing staging draft PRs:

- **#2009** (`53ad2ed5fd185eb52747b20e7037d06aa213b163`, `rehearsal/approved-16-team-onboarding-handoff-en-ja-v1`)
- **#1986** (`8199708c8a0911e6c90e0201736102131ba44b9d`, `rehearsal/quickstart-evaluation-card-41-en-ja-v1`)

Therefore, this draft pivots to an uncovered theme: **UAT & Acceptance Sign-Off Confirmation Cards (EN/JA, 32 units)**.

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Acceptance Scope**: Confirm HyperLogLog cardinality estimation behaves consistently on target PG18 workloads after installation and extension creation.
- **Test Scenarios**:
  - Execute representative insert, union, and cardinality queries on a staging copy of production-shaped keys.
  - Compare distinct-count estimates against exact counts on a bounded sample dataset to verify acceptable directional accuracy.
  - Confirm extension state persists across a planned PostgreSQL service restart.
- **Pass/Fail Criteria**: All HLL creation, aggregation, and union queries complete without errors, and business owners confirm estimation behavior suits their reporting use case.
- **Sign-Off Evidence**: Query execution transcript, comparison notes between exact and HLL cardinality on the sample, and business owner sign-off statement.
- **Blocking Conditions**: Unexpected serialization errors, crashes during union operations, or unacceptable discrepancy against the team's reporting expectations.

#### JA
- **UAT対象範囲・前提**: 導入および拡張機能作成後に、対象の PG18 ワークロード上で HyperLogLog によるカーディナリティ推定が一貫して動作することを確認する。
- **代表的な受け入れテストシナリオ**:
  - 本番相当のキー分布を持つ検証用データに対して、代表的な登録・和集合（union）・カーディナリティ取得クエリを実行する。
  - 範囲を限定したサンプルデータで厳密な DISTINCT 件数と推定値を比較し、用途に見合う精度傾向か確認する。
  - 計画的な PostgreSQL サービス再起動の前後で、拡張機能および格納データの状態が維持されることを確認する。
- **合否判定基準**: HLL の作成・集計・和集合クエリがすべてエラーなく完了し、業務担当者がレポート用途に対する推定挙動を受け入れられること。
- **検収サインオフ証跡**: クエリ実行ログ、サンプルでの厳密値と推定値の比較メモ、業務担当者の検収承認記録。
- **検収保留・差し戻し条件**: 予期しないシリアライズエラー、union 処理中の異常終了、または業務側の許容範囲を外れる推定乖離が確認された場合。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Acceptance Scope**: Verify ICU-based collation, normalization, and locale-aware string operations on PG18 using representative multilingual inputs.
- **Test Scenarios**:
  - Run sorting, case-folding, and normalization checks with the locales used by the application.
  - Validate index-backed text lookups on columns using the tested ICU collations.
  - Check behavior when inputs contain mixed scripts, punctuation, or non-ASCII characters.
- **Pass/Fail Criteria**: Locale-sensitive ordering and normalization outputs match application expectations with no collation mismatch warnings.
- **Sign-Off Evidence**: Locale test matrix output, sample sorted result comparison, and application owner acceptance note.
- **Blocking Conditions**: Inconsistent sort order, unexpected locale fallback, or collation version mismatch errors.

#### JA
- **UAT対象範囲・前提**: PG18 上で、代表的な多言語入力を用いた ICU ベースの照合順序・正規化・ロケール対応文字列処理が期待どおり動作することを検証する。
- **代表的な受け入れテストシナリオ**:
  - アプリケーションで利用するロケールを指定し、ソート・大小文字変換・正規化の動作確認を実行する。
  - 検証対象の ICU 照合順序を設定した列に対し、インデックスを利用した検索動作を確認する。
  - 複数文字体系・記号・非 ASCII 文字が混在する入力での挙動を確認する。
- **合否判定基準**: ロケールに応じた並び順と正規化結果がアプリケーションの期待と一致し、照合順序不整合の警告が発生しないこと。
- **検収サインオフ証跡**: ロケール別テスト結果、ソート結果比較メモ、アプリケーション担当者の検収記録。
- **検収保留・差し戻し条件**: 並び順の不整合、意図しないロケールへのフォールバック、または照合順序バージョン不整合エラーが発生した場合。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Acceptance Scope**: Confirm foreign data wrapper connectivity, schema mapping, and read behavior against an approved non-production ODBC target across the selected PG major version.
- **Test Scenarios**:
  - Create a staging foreign server and user mapping using dedicated test credentials and execute representative SELECT queries.
  - Verify data type conversion, NULL handling, and date/numeric fidelity across mapped columns.
  - Test behavior when the remote ODBC endpoint is temporarily unreachable to confirm clean error handling.
- **Pass/Fail Criteria**: Authorized queries return expected values with accurate type conversion, and unreachable-source errors fail cleanly without hanging sessions.
- **Sign-Off Evidence**: Redacted foreign server configuration notes, column-mapping verification summary, error-handling test note, and integration owner approval.
- **Blocking Conditions**: Driver loading failures, silent data truncation or type corruption, or indefinite hangs on remote failure.

#### JA
- **UAT対象範囲・前提**: 選定した PG メジャーバージョンにおいて、承認済みの非本番 ODBC 接続先に対する外部データラッパー接続・スキーマ対応・参照動作を確認する。
- **代表的な受け入れテストシナリオ**:
  - 検証専用資格情報を用いて外部サーバーとユーザーマッピングを作成し、代表的な SELECT クエリを実行する。
  - マッピング対象列のデータ型変換・NULL の扱い・日付および数値の精度を検証する。
  - リモート ODBC エンドポイントを一時的に到達不能にした際のエラー処理が適切に完了するか確認する。
- **合否判定基準**: 認可されたクエリが正確な型変換で期待値を返し、接続先障害時にセッションがハングせず適切にエラー終了すること。
- **検収サインオフ証跡**: 機密情報をマスクした外部サーバー設定メモ、列マッピング確認サマリ、障害時挙動ログ、連携担当者の承認記録。
- **検収保留・差し戻し条件**: ドライバ読み込み失敗、データ切り詰め・型破損、またはリモート障害時の無期限ハングが発生した場合。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Acceptance Scope**: Validate GraphQL schema reflection and query/mutation execution against staging tables and intended database roles.
- **Test Scenarios**:
  - Execute representative read queries and authorized mutations through the GraphQL entry point on staging schemas.
  - Verify Row-Level Security and role privileges restrict unauthorized fields or rows as designed.
  - Confirm schema changes in staging tables reflect properly in subsequent GraphQL introspection.
- **Pass/Fail Criteria**: Expected GraphQL responses match underlying SQL results, and unauthorized operations are consistently denied under test roles.
- **Sign-Off Evidence**: Sample GraphQL request/response transcript (redacted), role-access test summary, and API owner sign-off.
- **Blocking Conditions**: Privilege bypass, stale schema reflection that blocks API usage, or unhandled errors on valid queries.

#### JA
- **UAT対象範囲・前提**: 検証用テーブルおよび想定データベースロールに対して、GraphQL スキーマ反映とクエリ・ミューテーション実行が期待どおり動作することを検証する。
- **代表的な受け入れテストシナリオ**:
  - 検証用スキーマに対し、GraphQL エントリポイント経由で代表的な参照クエリと認可済みミューテーションを実行する。
  - 行レベルセキュリティ（RLS）とロール権限により、非認可のフィールドや行が設計どおり制限されるか確認する。
  - 検証用テーブルのスキーマ変更が、後続の GraphQL イントロスペクションに正しく反映されるか確認する。
- **合否判定基準**: 期待する GraphQL 応答が下位 SQL の結果と一致し、検証ロール下で非認可操作が一貫して拒否されること。
- **検収サインオフ証跡**: 機密情報をマスクした GraphQL 入出力抜粋、ロール別アクセス確認サマリ、API 担当者の検収承認記録。
- **検収保留・差し戻し条件**: 権限回避の懸念、API 利用を妨げるスキーマ反映不全、または妥当なクエリに対する未処理エラーが確認された場合。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Acceptance Scope**: Confirm deterministic ID encoding and decoding on PG18 matches the application's configured salt and alphabet rules.
- **Test Scenarios**:
  - Encode and decode representative boundary integers (minimum, typical, and large IDs used by the app) to confirm round-trip fidelity.
  - Cross-check generated tokens against the application client library using the same non-production salt configuration.
  - Verify invalid token inputs produce controlled errors or expected fallback handling.
- **Pass/Fail Criteria**: Round-trip encoding/decoding is exact and matches application-side tokens for all agreed test vectors.
- **Sign-Off Evidence**: Anonymized test-vector comparison table, cross-library parity note, and application owner sign-off.
- **Blocking Conditions**: Mismatch between database and application tokens, decoding errors on valid IDs, or loss of precision.

#### JA
- **UAT対象範囲・前提**: PG18 上で、アプリケーション設定のソルトおよび文字集合ルールに一致した決定論的な ID エンコード・デコード動作を確認する。
- **代表的な受け入れテストシナリオ**:
  - アプリケーションで扱う境界値整数（最小値・代表値・大きい ID）を往復変換し、元値と完全に一致するか確認する。
  - 同一の非本番ソルト設定を用い、アプリケーション側クライアントライブラリとの生成トークン一致を確認する。
  - 不正なトークン文字列を入力した際に、制御されたエラーまたは想定された処理となるか確認する。
- **合否判定基準**: 合意済みの全テストベクターにおいて往復変換が完全一致し、アプリケーション側のトークンとも一致すること。
- **検収サインオフ証跡**: 匿名化したテストベクター比較表、ライブラリ間一致確認メモ、アプリケーション担当者の検収承認記録。
- **検収保留・差し戻し条件**: DB とアプリケーション間のトークン不一致、正当な ID でのデコード失敗、または精度欠損が発生した場合。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Acceptance Scope**: Verify Chinese full-text tokenization, dictionary configuration, and search ranking on staging documents for the target PG version.
- **Test Scenarios**:
  - Tokenize representative domain phrases and mixed Chinese/ASCII strings using the staging text search configuration.
  - Execute full-text search queries with and without custom dictionary entries (if used) and inspect returned matches.
  - Confirm index build and update operations succeed on a staging subset of documents.
- **Pass/Fail Criteria**: Segmentation and search results meet domain relevance expectations with no dictionary-loading errors.
- **Sign-Off Evidence**: Sample tokenization outputs, search-relevance review notes, and search/product owner sign-off.
- **Blocking Conditions**: Dictionary load failures, garbled UTF-8 tokens, or severe degradation in expected search recall.

#### JA
- **UAT対象範囲・前提**: 対象 PG バージョンにおいて、検証用文書を用いた中国語全文検索トークナイズ・辞書設定・検索結果を検証する。
- **代表的な受け入れテストシナリオ**:
  - 検証用のテキスト検索設定を使用し、代表的な業務フレーズおよび中国語・ASCII 混在文字列をトークナイズする。
  - カスタム辞書を使用する場合はその有無を含め、全文検索クエリのヒット結果を確認する。
  - 検証用文書サブセット上で、インデックス作成および更新処理が正常完了することを確認する。
- **合否判定基準**: 辞書読み込みエラーが発生せず、分かち書きと検索結果が業務上の適合性期待を満たすこと。
- **検収サインオフ証跡**: 代表的なトークナイズ出力、検索適合性レビュー記録、検索・プロダクト担当者の検収承認記録。
- **検収保留・差し戻し条件**: 辞書読み込み失敗、UTF-8 トークンの文字化け、または期待される検索再現率の著しい低下が確認された場合。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Acceptance Scope**: Confirm JSON Schema validation functions and table CHECK constraints accurately accept valid payloads and reject invalid payloads.
- **Test Scenarios**:
  - Submit known-valid JSON payloads against representative application schemas and confirm acceptance.
  - Submit malformed, missing-required-field, and wrong-type payloads and confirm deterministic rejection.
  - Verify constraint behavior during bulk staging inserts and updates.
- **Pass/Fail Criteria**: All valid test payloads pass and all invalid test payloads fail as specified by the schema contract.
- **Sign-Off Evidence**: Validation pass/fail matrix for sample payloads and schema/application owner sign-off.
- **Blocking Conditions**: False acceptance of invalid payloads, false rejection of valid payloads, or errors compiling agreed schemas.

#### JA
- **UAT対象範囲・前提**: JSON Schema 検証関数およびテーブルの CHECK 制約が、妥当なペイロードを受理し不正なペイロードを確実に拒否することを確認する。
- **代表的な受け入れテストシナリオ**:
  - 代表的なアプリケーションスキーマに対し、既知の正常 JSON ペイロードを投入して受理されることを確認する。
  - 構造不備・必須項目欠落・型不一致のペイロードを投入し、決定論的に拒否されることを確認する。
  - 検証環境での一括 INSERT・UPDATE 時の制約動作を確認する。
- **合否判定基準**: スキーマ契約どおりに全正常ペイロードが通過し、全不正ペイロードが拒否されること。
- **検収サインオフ証跡**: サンプルペイロードの検証合否マトリクス、スキーマ・アプリケーション担当者の検収承認記録。
- **検収保留・差し戻し条件**: 不正ペイロードの誤受理、正常ペイロードの誤拒否、または合意済みスキーマのコンパイルエラーが発生した場合。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Acceptance Scope**: Validate Parquet export and import workflows on PG18 against representative staging table types and approved storage locations.
- **Test Scenarios**:
  - Export a staging dataset to Parquet and re-import it into a clean verification table, comparing row counts and column values.
  - Inspect type fidelity for nullable, timestamp, numeric, and text columns across the round-trip.
  - Verify error handling when targeting an invalid path or insufficient file permission.
- **Pass/Fail Criteria**: Round-trip row counts and key column values match accurately, and invalid-path operations fail cleanly.
- **Sign-Off Evidence**: Round-trip comparison summary, sample schema fidelity notes, and data-engineering owner approval.
- **Blocking Conditions**: Missing rows, silent type conversion corruption, or crashes during export/import.

#### JA
- **UAT対象範囲・前提**: PG18 上で、代表的な検証用テーブル型と承認済み保存先を用いた Parquet のエクスポート・インポート手順を検証する。
- **代表的な受け入れテストシナリオ**:
  - 検証用データセットを Parquet へ出力し、空の確認用テーブルへ再取り込みして行数と列値を比較する。
  - NULL 許容列・タイムスタンプ・数値・文字列列の型精度が往復で維持されるか確認する。
  - 不正なパスや権限不足の保存先を指定した際に、適切にエラー終了するか確認する。
- **合否判定基準**: 往復後の行数と主要列値が正確に一致し、不正パス指定時の操作が安全にエラー終了すること。
- **検収サインオフ証跡**: 往復比較サマリ、スキーマ精度確認メモ、データ基盤担当者の検収承認記録。
- **検収保留・差し戻し条件**: 行欠落、意図しない型変換・破損、または入出力処理中の異常終了が発生した場合。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Acceptance Scope**: Confirm selected string similarity metrics produce consistent, repeatable scores on staging comparison pairs for the target PG version.
- **Test Scenarios**:
  - Run the team's chosen similarity functions on exact matches, near matches, and unrelated strings.
  - Confirm score ordering aligns with application matching logic on a curated test dataset.
  - Check behavior on empty strings, NULL values, and long inputs.
- **Pass/Fail Criteria**: Returned similarity scores and rankings satisfy the application's matching logic without runtime errors.
- **Sign-Off Evidence**: Curated comparison-pair output table and application owner acceptance note.
- **Blocking Conditions**: Inconsistent score ordering, unexpected errors on NULL/empty inputs, or incompatible behavior with matching queries.

#### JA
- **UAT対象範囲・前提**: 対象 PG バージョンにおいて、選定した文字列類似度関数が検証用比較ペアに対して一貫かつ再現性のあるスコアを返すことを確認する。
- **代表的な受け入れテストシナリオ**:
  - 完全一致・近似一致・無関係な文字列の組み合わせに対し、採用予定の類似度関数を実行する。
  - 整理済みテストデータセット上で、スコアの順位付けがアプリケーションの照合ロジックと整合することを確認する。
  - 空文字・NULL・長文入力に対する挙動を確認する。
- **合否判定基準**: 実行時エラーなく返却された類似度スコアと順位付けが、アプリケーションの照合ロジック要件を満たすこと。
- **検収サインオフ証跡**: 比較ペアの実行結果表、アプリケーション担当者の検収承認記録。
- **検収保留・差し戻し条件**: スコア順位の不整合、NULL・空文字入力時の予期しないエラー、または照合クエリとの非互換が確認された場合。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Acceptance Scope**: Verify OS-level query resource statistics are collected cleanly alongside statement tracking on the staging instance.
- **Test Scenarios**:
  - Execute representative read and write workloads and confirm kcache views populate expected metric columns.
  - Verify access restrictions ensure only authorized monitoring roles can read sensitive query statistics.
  - Check behavior after resetting statistics in staging to confirm clean re-accumulation.
- **Pass/Fail Criteria**: Metrics populate reliably without destabilizing workloads, and monitoring roles can read expected views under agreed permissions.
- **Sign-Off Evidence**: Sanitized view-column verification output, role-access check note, and operations owner approval.
- **Blocking Conditions**: Preload startup failures, missing/always-empty metric views, or unintended exposure to unprivileged roles.

#### JA
- **UAT対象範囲・前提**: 検証インスタンス上で、ステートメント追跡と併せて OS レベルのクエリリソース統計が正常に収集されることを確認する。
- **代表的な受け入れテストシナリオ**:
  - 代表的な参照・更新ワークロードを実行し、kcache ビューに期待するメトリクス列が記録されることを確認する。
  - 認可された監視ロールのみが統計情報を参照できるよう、アクセス制限が機能していることを確認する。
  - 検証環境での統計リセット後に、再度正常に集計が蓄積されることを確認する。
- **合否判定基準**: ワークロードを不安定化させずに統計が安定して取得でき、監視ロールが合意済み権限でビューを参照できること。
- **検収サインオフ証跡**: サニタイズ済みのビュー確認出力、ロール権限制御の確認メモ、運用担当者の検収承認記録。
- **検収保留・差し戻し条件**: 起動時プリロード失敗、ビュー欠落または常時空データ、あるいは非特権ロールへの意図しない露出が確認された場合。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Acceptance Scope**: Confirm PG18 statistics collection, snapshot creation, and repository retention behavior match operational monitoring expectations.
- **Test Scenarios**:
  - Trigger or wait for scheduled snapshots in staging and verify stored snapshot entries appear in the repository.
  - Confirm log/alert output and diagnostic summary views reflect staging test activity.
  - Verify retention cleanup behavior in a controlled staging run so repository growth remains bounded.
- **Pass/Fail Criteria**: Snapshots and diagnostic views populate consistently and authorized operators can review them without affecting core DB operations.
- **Sign-Off Evidence**: Snapshot listing summary, redacted sample report output, and operations owner sign-off.
- **Blocking Conditions**: Failed snapshot collection, repository schema errors, or runaway storage growth during staging observation.

#### JA
- **UAT対象範囲・前提**: PG18 上で、統計情報収集・スナップショット作成・リポジトリ保持挙動が運用監視の期待と一致することを確認する。
- **代表的な受け入れテストシナリオ**:
  - 検証環境でスナップショット取得を実行（または定期実行を待機）し、リポジトリにレコードが記録されることを確認する。
  - ログ・アラート出力および診断サマリビューに、検証時のテスト活動が反映されることを確認する。
  - リポジトリ肥大化を防ぐ保持・クリーンアップ動作を、管理下の検証環境で確認する。
- **合否判定基準**: スナップショットと診断ビューが一貫して更新され、中核 DB 運用に影響なく認可された運用者が参照できること。
- **検収サインオフ証跡**: スナップショット一覧サマリ、機密情報をマスクしたサンプル出力、運用担当者の検収承認記録。
- **検収保留・差し戻し条件**: スナップショット取得失敗、リポジトリスキーマエラー、または検証観測中の制御不能な容量増大が確認された場合。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Acceptance Scope**: Validate text tokenization pipelines and model/dictionary configuration on representative staging documents for the selected PG version.
- **Test Scenarios**:
  - Run tokenization against representative sample sentences covering punctuation, mixed scripts, and edge-case empty strings.
  - Confirm token IDs or segments remain stable across repeated runs using the same tokenizer configuration.
  - Verify downstream indexing or search queries consume tokenizer output cleanly.
- **Pass/Fail Criteria**: Tokenization output is deterministic, error-free, and compatible with downstream search or retrieval workflows.
- **Sign-Off Evidence**: Sample input/output transcript, determinism check note, and search/application owner approval.
- **Blocking Conditions**: Non-deterministic outputs under identical configuration, tokenizer load errors, or crashes on edge-case strings.

#### JA
- **UAT対象範囲・前提**: 選定した PG バージョンにおいて、代表的な検証用文書を用いたテキストトークナイズ処理と設定を検証する。
- **代表的な受け入れテストシナリオ**:
  - 記号・複数文字体系・空文字等のエッジケースを含む代表文に対し、トークナイズを実行する。
  - 同一設定での再実行時に、トークン ID や分割結果が安定・再現することを確認する。
  - 後段のインデックス作成や検索クエリが、トークナイズ出力を問題なく利用できることを確認する。
- **合否判定基準**: トークナイズ出力が決定論的かつエラーなく得られ、後段の検索・取得ワークフローと互換性があること。
- **検収サインオフ証跡**: 代表的な入出力ログ、再現性確認メモ、検索・アプリケーション担当者の検収承認記録。
- **検収保留・差し戻し条件**: 同一設定下での非決定的出力、トークナイザ読み込みエラー、またはエッジケース文字列での異常終了が確認された場合。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Acceptance Scope**: Confirm time-ordered UUIDv7 generation, format compliance, and primary-key usage behavior on the target PG version.
- **Test Scenarios**:
  - Generate batches of UUIDv7 values and verify version/variant markers and monotonic time ordering across sequential batches.
  - Validate DEFAULT column insertion and primary-key index uniqueness on a staging table.
  - Confirm interoperability with application parsers and API serialization layers.
- **Pass/Fail Criteria**: Generated values conform to UUIDv7 structure, maintain uniqueness, and serialize cleanly through application layers.
- **Sign-Off Evidence**: Batch generation verification summary, application parser check note, and backend owner sign-off.
- **Blocking Conditions**: Invalid UUID version bits, duplicate key generation, or parser incompatibility in consuming applications.

#### JA
- **UAT対象範囲・前提**: 対象 PG バージョンにおいて、時刻順 UUIDv7 生成・フォーマット準拠・主キー利用時の挙動を確認する。
- **代表的な受け入れテストシナリオ**:
  - 複数バッチで UUIDv7 を生成し、バージョン／バリアント識別ビットとバッチ間の時刻順序性を検証する。
  - 検証用テーブルで DEFAULT 列挿入および主キーインデックスの一意性を確認する。
  - アプリケーション側パーサーおよび API シリアライズ層との相互運用性を確認する。
- **合否判定基準**: 生成値が UUIDv7 構造に準拠して一意性を維持し、アプリケーション層で問題なくシリアライズできること。
- **検収サインオフ証跡**: バッチ生成確認サマリ、アプリケーションパーサー確認メモ、バックエンド担当者の検収承認記録。
- **検収保留・差し戻し条件**: 不正な UUID バージョンビット、キー重複発生、または利用側アプリケーションでのパース非互換が確認された場合。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Acceptance Scope**: Verify foreign-table access to an approved staging SQLite database file on PG18, including path permissions and type mapping.
- **Test Scenarios**:
  - Configure a staging foreign server referencing a test SQLite file and run representative read queries.
  - Check type conversion across integer, real, text, blob, and NULL columns.
  - Verify controlled failure behavior when the target SQLite file is missing or lacks read permissions.
- **Pass/Fail Criteria**: Foreign queries return accurate data matching the SQLite source, and missing-file or permission errors fail safely.
- **Sign-Off Evidence**: Redacted foreign server configuration notes, column-value comparison summary, and integration owner approval.
- **Blocking Conditions**: Unexpected crashes, silent data corruption on type mapping, or uncontrolled file-permission errors.

#### JA
- **UAT対象範囲・前提**: PG18 上で、承認済み検証用 SQLite ファイルに対する外部テーブル参照・パス権限・型マッピングを検証する。
- **代表的な受け入れテストシナリオ**:
  - 検証用 SQLite ファイルを参照する外部サーバーを設定し、代表的な参照クエリを実行する。
  - 整数・実数・テキスト・BLOB・NULL 列のデータ型変換結果を確認する。
  - 対象 SQLite ファイルの欠落または読み取り権限不足時に、安全にエラー終了するか確認する。
- **合否判定基準**: 外部クエリが SQLite 元データと一致する正確な値を返し、ファイル欠落や権限エラー時に安全に終了すること。
- **検収サインオフ証跡**: 機密情報をマスクした外部サーバー設定メモ、列値比較サマリ、連携担当者の検収承認記録。
- **検収保留・差し戻し条件**: 予期しない異常終了、型マッピング時のデータ破損、または制御不能なファイル権限エラーが発生した場合。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Acceptance Scope**: Validate vector indexing, approximate nearest-neighbor query behavior, and recall acceptability on staging embeddings for the target PG version.
- **Test Scenarios**:
  - Build a representative vector index on staging embeddings and run top-k similarity queries.
  - Compare approximate nearest-neighbor results against exact distance search on a bounded sample to confirm acceptable recall.
  - Verify incremental inserts and filtered queries execute cleanly after index creation.
- **Pass/Fail Criteria**: Index builds and queries complete reliably, and business/ML owners approve observed recall against exact search on the sample.
- **Sign-Off Evidence**: Sample recall comparison summary, query execution notes, and ML/product owner sign-off.
- **Blocking Conditions**: Index build crashes, missing expected neighbors causing unacceptable recall, or errors on filtered vector queries.

#### JA
- **UAT対象範囲・前提**: 対象 PG バージョンにおいて、検証用埋め込みベクトルに対するインデックス構築・近似近傍検索・再現率の妥当性を検証する。
- **代表的な受け入れテストシナリオ**:
  - 検証用埋め込みデータに代表的なベクトルインデックスを構築し、top-k 類似検索を実行する。
  - 範囲を限定したサンプルで厳密距離検索と近似近傍検索を比較し、業務上許容できる再現率か確認する。
  - インデックス作成後の追加登録（INSERT）およびフィルタ付き検索が正常完了するか確認する。
- **合否判定基準**: インデックス構築と検索が安定して完了し、サンプルでの再現率が ML／プロダクト担当者の合意基準を満たすこと。
- **検収サインオフ証跡**: サンプル再現率比較サマリ、クエリ実行メモ、ML・プロダクト担当者の検収承認記録。
- **検収保留・差し戻し条件**: インデックス構築時の異常終了、許容できない再現率低下、またはフィルタ付きベクトル検索のエラーが発生した場合。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Acceptance Scope**: Confirm Chinese full-text parsing, custom dictionary behavior (if enabled), and search-query correctness on staging documents for the target PG version.
- **Test Scenarios**:
  - Run text-search parsing checks on representative Chinese phrases and mixed-language documents.
  - Verify full-text index creation and query matching against expected domain keywords.
  - Confirm custom dictionary updates (if used) take effect cleanly without corrupting parsing output.
- **Pass/Fail Criteria**: Parsing and search results align with domain expectations without encoding or dictionary errors.
- **Sign-Off Evidence**: Sample parsed tokens, keyword-search verification summary, and search/product owner approval.
- **Blocking Conditions**: Encoding corruption, dictionary load errors, or search queries failing to match agreed domain terms.

#### JA
- **UAT対象範囲・前提**: 対象 PG バージョンにおいて、検証用文書に対する中国語全文解析・カスタム辞書動作（利用時）・検索クエリの妥当性を確認する。
- **代表的な受け入れテストシナリオ**:
  - 代表的な中国語フレーズおよび多言語混在文書に対して全文検索パースを実行する。
  - 全文検索インデックス作成と、想定する業務キーワードでの検索一致結果を確認する。
  - カスタム辞書を利用する場合、辞書更新後に解析出力を損なうことなく反映されるか確認する。
- **合否判定基準**: 文字コードや辞書のエラーが発生せず、解析結果と検索結果が業務上の期待と一致すること。
- **検収サインオフ証跡**: 代表的な解析トークン例、キーワード検索確認サマリ、検索・プロダクト担当者の検収承認記録。
- **検収保留・差し戻し条件**: 文字コード破損、辞書読み込みエラー、または合意済みの業務語句が検索にヒットしない事象が確認された場合。

