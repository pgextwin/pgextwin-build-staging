# Approved 16 Schema Evolution & Zero-Downtime DDL Change Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: Gemini App Task (`GeminiアプリTask担当`)
> Theme: Schema Evolution & Zero-Downtime DDL Change Confirmation Cards / スキーマ進化・無停止DDL変更確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)

## Overlap Check & Theme Pivot

The requested theme ("Disaster recovery drill & game-day planning cards / 障害復旧訓練・ゲームデイ計画確認カード") overlapped with existing staging draft PRs:

- **#2021** (`1c235adc5144342dccf94950c36e5ab095f5093c`, `rehearsal/approved-16-ha-replication-failover-cards-en-ja-v1`)
- **#1993** (`93fc854b2713166e65bcb2e8d6233f23626c5fc6`, `rehearsal/backup-restore-data-safety-41-en-ja-v1`)
- **#1981** (`9fdd3cf5fb48485e67c8f679797ac3f8814f330f`, `rehearsal/uninstall-rollback-guide-41-en-ja-v1`)

Therefore, this draft pivots to an uncovered theme: **Schema Evolution & Zero-Downtime DDL Change Confirmation Cards (EN/JA, 32 units)**.

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **DDL Change Pattern**: Use expand-and-contract when altering tables containing hll columns: add new sketch columns or versioned tables alongside existing ones before backfilling and switching readers.
- **Lock & Safety Checks**:
  - Avoid destructive ALTER TABLE rewrites on large sketch tables during active ingestion.
  - Verify backfilled HLL sketches keep identical parameter expectations before retiring old columns.
  - Confirm views or aggregation jobs referencing HLL columns remain valid during transition.
- **Transition & Rollback**: Dual-write or backfill into the new HLL column/table while keeping the old structure intact; roll back by switching application reads back to the previous column before contract cleanup.
- **Post-Change Verification**: Verify union and cardinality queries across both old and newly backfilled structures agree on representative staging data before dropping legacy objects.

#### JA
- **DDL変更パターン**: hll 列を含むテーブルを変更する際は expand-and-contract 方式を採用し、既存列を維持したまま新スケッチ列や新世代テーブルを追加して段階的に移行する。
- **ロック・安全性確認観点**:
  - 取り込み稼働中に大規模スケッチテーブルを書き換える破壊的な ALTER TABLE を避ける。
  - 旧列を廃止する前に、バックフィルした HLL スケッチのパラメータ前提が一致することを確認する。
  - 移行期間中も HLL 列を参照するビューや集計ジョブが有効であることを確認する。
- **移行・切り戻し方針**: 旧構造を残したまま新列・新テーブルへ二重書き込みまたはバックフィルを行い、問題時は最終クリーンアップ前であればアプリ参照先を旧列へ戻して切り戻す。
- **変更後検証**: 旧オブジェクト削除前に、代表的な検証データで新旧構造の union・カーディナリティ結果が整合することを確認する。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **DDL Change Pattern**: When introducing or changing ICU collations on PG18 text columns, create a side-by-side column or replacement index rather than mutating collation definitions in place.
- **Lock & Safety Checks**:
  - Confirm whether changing a column collation forces a table rewrite or invalidates dependent indexes and constraints.
  - Keep existing indexes active until the replacement ICU-collated index is verified.
  - Check views and unique constraints for subtle equality/ordering shifts under the new collation.
- **Transition & Rollback**: Build the new collation index concurrently where supported, validate application ordering behavior, and retain the prior index until rollback risk subsides.
- **Post-Change Verification**: Compare sorting, uniqueness, and lookup plans on representative multilingual inputs before removing legacy indexes or columns.

#### JA
- **DDL変更パターン**: PG18 の文字列列で ICU 照合順序を導入・変更する際は、その場での定義書き換えを避け、並列列または置換インデックスを作成して切り替える。
- **ロック・安全性確認観点**:
  - 列の照合順序変更がテーブル書き換えや依存インデックス・制約の無効化を伴わないか確認する。
  - 置換用の ICU 照合順序インデックスが検証完了するまで既存インデックスを維持する。
  - 新しい照合順序によってビューや一意制約の同値・順序判定に変化が出ないか確認する。
- **移行・切り戻し方針**: 可能な場合は新照合順序インデックスを並列構築し、アプリの並び順を確認した上で切り戻し期間中は旧インデックスを保持する。
- **変更後検証**: 旧インデックスや旧列を削除する前に、多言語サンプル入力でソート・一意性・検索実行計画を比較確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **DDL Change Pattern**: Treat remote ODBC schema updates as versioned foreign-table contracts: define new foreign tables or views for modified remote schemas before cutting over queries.
- **Lock & Safety Checks**:
  - Coordinate column renames, type changes, or removals with the external ODBC data-source owner beforehand.
  - Verify NULL handling and date/numeric mapping on the new foreign table before replacing the old definition.
  - Confirm dependent local views or reporting jobs do not break when legacy foreign columns change.
- **Transition & Rollback**: Keep the previous foreign-table definition (or compatibility view) active during cutover so application queries can revert cleanly if remote mappings fail.
- **Post-Change Verification**: Run read queries across mapped columns against the staging ODBC target and verify clean type conversion before retiring legacy foreign tables.

#### JA
- **DDL変更パターン**: リモート ODBC 側のスキーマ変更は外部テーブル契約の世代管理として扱い、変更後の構造に対して新しい外部テーブルまたはビューを先行作成して切り替える。
- **ロック・安全性確認観点**:
  - 列名変更・型変更・削除については事前に外部 ODBC データソース管理者と調整する。
  - 旧定義を置き換える前に、新外部テーブルで NULL の扱いや日付・数値マッピングを検証する。
  - 依存するローカルビューやレポートジョブが列変更で破損しないことを確認する。
- **移行・切り戻し方針**: 切替期間中は旧外部テーブル定義（または互換ビュー）を残し、リモートマッピング不整合時にクエリ参照先を即座に戻せる状態を保つ。
- **変更後検証**: 検証用 ODBC 接続先に対してマッピング列を参照し、型変換の正当性を確認してから旧外部テーブルを廃止する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **DDL Change Pattern**: Apply additive schema changes first (new nullable columns, new fields, backward-compatible views) so GraphQL clients continue functioning while rolling out updated queries.
- **Lock & Safety Checks**:
  - Verify every newly added table or column inherits intended Row-Level Security (RLS) and role grants immediately.
  - Avoid removing or renaming exposed columns before active GraphQL clients stop requesting them.
  - Check GraphQL introspection output reflects intended schema additions without exposing internal helper columns.
- **Transition & Rollback**: Release additive DB DDL before deploying updated GraphQL clients, and defer destructive column drops until old client versions are retired.
- **Post-Change Verification**: Execute both legacy and updated GraphQL queries against staging to confirm backward compatibility and intact RLS enforcement.

#### JA
- **DDL変更パターン**: まずは追加型のスキーマ変更（NULL 許容列・新フィールド・互換ビューの追加）を先行させ、GraphQL クライアントの稼働を止めずに段階移行する。
- **ロック・安全性確認観点**:
  - 新規追加したテーブルや列に、想定の RLS ポリシーおよびロール権限が漏れなく適用されるか確認する。
  - 稼働中の GraphQL クライアントが参照を止める前に、公開列の削除・リネームを行わない。
  - イントロスペクション結果に意図した追加が反映され、内部補助列が意図せず露出しないか確認する。
- **移行・切り戻し方針**: 更新版 GraphQL クライアントの配布前に追加 DDL を反映し、破壊的な列削除は旧クライアント退役後まで延期する。
- **変更後検証**: 検証環境で旧・新双方の GraphQL クエリを実行し、後方互換性と RLS 強制が維持されていることを確認する。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **DDL Change Pattern**: When changing ID encoding rules, salts, or adding hashid-backed lookup columns on PG18, keep the previous mapping active in parallel during client transition.
- **Lock & Safety Checks**:
  - Ensure new generated or stored hashid columns do not lock large tables via heavy default-value rewrites.
  - Confirm unique constraints/indexes for new encoded columns are validated without breaking existing inserts.
  - Coordinate salt or minimum-length changes with application client libraries before retiring old tokens.
- **Transition & Rollback**: Populate new encoded columns in batches and support both old and new external identifiers temporarily; roll back by routing lookups to the legacy identifier column.
- **Post-Change Verification**: Verify round-trip encoding/decoding parity with the application layer for sampled IDs before removing deprecated identifier fields.

#### JA
- **DDL変更パターン**: PG18 上で ID エンコード規則・ソルトの変更や hashid 検索列の追加を行う際は、クライアント移行期間中に旧マッピングを並列維持する。
- **ロック・安全性確認観点**:
  - 新しい生成／保存 hashid 列の追加で、大規模テーブルの重い書き換えロックが発生しないか確認する。
  - 新規エンコード列の一意制約・インデックス検証が既存登録を阻害しないか確認する。
  - ソルトや最小長ルールを変更する場合、旧形式の廃止前にアプリ側クライアントライブラリと整合を取る。
- **移行・切り戻し方針**: 新エンコード列はバッチで段階反映し、一時的に新旧双方の識別子を許容して問題時は旧識別子列へ切り戻す。
- **変更後検証**: 廃止予定の識別子フィールドを削除する前に、サンプル ID でアプリ層との往復変換一致を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **DDL Change Pattern**: When evolving Chinese full-text search configurations, dictionaries, or indexed columns, build a new tsvector column or parallel GIN index before swapping search queries.
- **Lock & Safety Checks**:
  - Avoid locking hot write tables during full-text index rebuilds; prefer non-blocking index build patterns where supported.
  - Test updated dictionary configurations against staging sample documents before reindexing production-shaped tables.
  - Confirm existing search queries continue returning results while the replacement index populates.
- **Transition & Rollback**: Keep the previous text-search configuration and index intact until the new index passes relevance checks; roll back by reverting query configuration references.
- **Post-Change Verification**: Compare representative Chinese keyword searches between old and new search indexes before dropping the legacy index or column.

#### JA
- **DDL変更パターン**: 中国語全文検索の構成・辞書・インデックス対象列を変更する際は、検索クエリ切替前に新しい tsvector 列または並列 GIN インデックスを構築する。
- **ロック・安全性確認観点**:
  - 更新の多いテーブルを全文検索インデックス再構築で長時間ロックしないよう、可能な限り非ブロッキング手順を選ぶ。
  - 本番相当テーブルへの再インデックス前に、検証用文書で更新後の辞書構成を確認する。
  - 置換インデックスの構築中も既存検索クエリが継続稼働することを確認する。
- **移行・切り戻し方針**: 新インデックスが適合性確認を通過するまで旧構成と旧インデックスを保持し、問題時はクエリの参照構成を旧側へ戻す。
- **変更後検証**: 旧インデックスや旧列の削除前に、代表的な中国語キーワード検索で新旧結果を比較確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **DDL Change Pattern**: Roll out stricter JSON Schema CHECK constraints in stages: add the constraint as NOT VALID first, inspect/remediate existing rows, then validate once compliant.
- **Lock & Safety Checks**:
  - Verify newly added schema constraints match the payload format currently emitted by all active writers.
  - Avoid immediate full-table validation locks on large JSON tables during peak write traffic.
  - Confirm schema evolution remains backward-compatible for queued or replayed JSON payloads.
- **Transition & Rollback**: Use NOT VALID followed by VALIDATE CONSTRAINT so existing rows do not block deployment; roll back by dropping the new constraint or restoring the prior schema version.
- **Post-Change Verification**: Test known-valid and known-invalid JSON payloads against the validated constraint before deprecating old application-side checks.

#### JA
- **DDL変更パターン**: より厳格な JSON Schema CHECK 制約を導入する際は段階適用とし、まず NOT VALID で制約追加した上で既存行を確認・是正し、その後に VALIDATE する。
- **ロック・安全性確認観点**:
  - 新規追加するスキーマ制約が、稼働中の全書き込み元が送出するペイロード形式と一致するか確認する。
  - 書き込みピーク時間帯に大規模 JSON テーブルへの即時全行検証ロックを避ける。
  - キュー滞留データや再送ペイロードに対しても後方互換が保たれるか確認する。
- **移行・切り戻し方針**: NOT VALID → VALIDATE CONSTRAINT の順で適用し、問題時は新制約の削除または前バージョンのスキーマ定義復元で切り戻す。
- **変更後検証**: アプリ側の旧チェックを廃止する前に、正常・異常サンプル JSON の双方で検証済み制約の挙動を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **DDL Change Pattern**: Version Parquet export/import table schemas explicitly when adding, renaming, or retyping columns on PG18 so downstream file consumers are not broken.
- **Lock & Safety Checks**:
  - Coordinate column additions, removals, or type changes with downstream Parquet readers before altering source tables.
  - Avoid renaming columns directly inside active scheduled export pipelines without dual-output transition.
  - Verify nullable and timestamp mappings remain compatible across existing archived Parquet files.
- **Transition & Rollback**: Keep a compatibility view or versioned export path during schema transitions so downstream jobs can revert to the prior format if parsing fails.
- **Post-Change Verification**: Run a staging export/re-import round-trip with both legacy and updated schema definitions before retiring older export views.

#### JA
- **DDL変更パターン**: PG18 上で列の追加・名称変更・型変更を行う際は、下流ファイル利用者を壊さないよう Parquet 入出力テーブルスキーマを明示的に世代管理する。
- **ロック・安全性確認観点**:
  - 元テーブル変更前に、下流の Parquet 読み取り側と列追加・削除・型変更を事前調整する。
  - 稼働中の定期エクスポートパイプライン上で、二重出力期間なしに直接列リネームしない。
  - 既存のアーカイブ済み Parquet ファイルとの間で NULL・タイムスタンプ型互換性を確認する。
- **移行・切り戻し方針**: 移行期間中は互換ビューまたは世代別出力パスを維持し、下流ジョブでパース失敗が起きた際に旧形式へ戻せるようにする。
- **変更後検証**: 旧エクスポートビュー廃止前に、新旧双方のスキーマ定義で検証環境の往復入出力を確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **DDL Change Pattern**: When modifying similarity-indexed text columns, expressions, or switching similarity functions, deploy parallel columns/indexes and update matching queries once verified.
- **Lock & Safety Checks**:
  - Confirm changes to indexed expressions do not drop or break existing lookup indexes before replacements exist.
  - Keep runtime similarity threshold settings backward-compatible during query transitions.
  - Verify dependent views or stored queries referencing similarity functions remain valid.
- **Transition & Rollback**: Maintain legacy columns/indexes alongside the new expression index until matching quality is confirmed; roll back by switching queries to the previous expression.
- **Post-Change Verification**: Run curated comparison pairs against both old and new matching definitions in staging before retiring obsolete objects.

#### JA
- **DDL変更パターン**: 類似度インデックス対象のテキスト列・式を変更したり類似度関数を切り替えたりする際は、並列列／インデックスを構築・検証してから照合クエリを切り替える。
- **ロック・安全性確認観点**:
  - 代替インデックスができる前に、既存検索インデックスを落とす式変更を行わない。
  - クエリ移行期間中は実行時の類似度しきい値設定の後方互換を維持する。
  - 類似度関数を参照するビューや保存済みクエリが破損しないことを確認する。
- **移行・切り戻し方針**: 照合品質が確認できるまで旧列・旧インデックスを併用維持し、問題時はクエリの式参照を旧側へ戻す。
- **変更後検証**: 不要オブジェクト削除前に、検証環境の比較ペアで新旧の照合定義結果を比較確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **DDL Change Pattern**: DDL changes typically touch monitoring wrapper views or role grants rather than application tables; apply additive monitoring views before retiring legacy reporting queries.
- **Lock & Safety Checks**:
  - Avoid altering or dropping monitoring views while automated dashboards or alert rules still query them.
  - Verify role grants on updated wrapper views preserve strict least-privilege access.
  - Confirm DDL migrations themselves do not leave unexpected heavy query-stats churn in staging.
- **Transition & Rollback**: Deploy versioned reporting views alongside existing ones and switch dashboards gradually; roll back by pointing dashboards back to the previous view.
- **Post-Change Verification**: Verify monitoring roles can query the updated views cleanly while unauthorized roles remain denied.

#### JA
- **DDL変更パターン**: DDL 変更は主にアプリテーブルではなく監視ラッパービューやロール権限を対象とするため、旧レポートクエリ廃止前に追加型ビューを先行配置する。
- **ロック・安全性確認観点**:
  - 自動ダッシュボードやアラートルールが参照中の監視ビューを直接変更・削除しない。
  - 更新後ラッパービューのロール権限が最小権限原則を維持しているか確認する。
  - DDL 移行作業自体が統計情報へ意図しない大量ノイズを残さないか検証環境で確認する。
- **移行・切り戻し方針**: 既存ビューと並列に新世代レポートビューを展開してダッシュボードを段階切替し、問題時は旧ビュー参照へ戻す。
- **変更後検証**: 監視ロールから新ビューが正常に参照でき、非認可ロールからは拒否されることを確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **DDL Change Pattern**: Keep custom reporting views and retention jobs layered outside core pg_statsinfo repository tables; evolve custom summary schemas additively on PG18.
- **Lock & Safety Checks**:
  - Do not run ad-hoc destructive DDL directly against pg_statsinfo-managed repository tables.
  - Ensure snapshot collection schedules are paused or coordinated if altering downstream reporting tables.
  - Confirm role restrictions on repository and summary views stay intact after changes.
- **Transition & Rollback**: Stage new custom summary tables or views alongside legacy ones and retain rollback access to prior views until snapshot cycles complete cleanly.
- **Post-Change Verification**: Confirm scheduled staging snapshots populate expected diagnostics and updated reporting views read cleanly without errors.

#### JA
- **DDL変更パターン**: PG18 上では pg_statsinfo 管理下のリポジトリテーブルを直接触らず、カスタムレポートビューや保持ジョブを上位層として追加型で進化させる。
- **ロック・安全性確認観点**:
  - pg_statsinfo 管理テーブルに対してアドホックな破壊的 DDL を実行しない。
  - 下流レポートテーブルを変更する場合はスナップショット収集スケジュールと事前に調整する。
  - 変更後もリポジトリおよびサマリビューのロール制限が維持されることを確認する。
- **移行・切り戻し方針**: 新カスタムサマリテーブル／ビューを旧側と並列配置し、スナップショット周期が正常完了するまで旧ビューへ戻せる状態を保つ。
- **変更後検証**: 検証環境の定期スナップショットが正常記録され、更新後レポートビューがエラーなく参照できることを確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **DDL Change Pattern**: When changing tokenizer configuration or output column schemas, add a new token column or versioned table and backfill asynchronously before switching retrieval queries.
- **Lock & Safety Checks**:
  - Avoid overwriting existing tokenized columns in place if rollback to prior tokenization output may be needed.
  - Confirm downstream indexes/queries accept the new column structure before retiring the old one.
  - Verify batch backfill does not impose excessive locks on active document writes.
- **Transition & Rollback**: Keep legacy token columns readable throughout cutover; roll back immediately by switching query reads to the prior column if retrieval quality regresses.
- **Post-Change Verification**: Compare sample retrieval outputs between old and newly backfilled token columns before dropping legacy columns.

#### JA
- **DDL変更パターン**: トークナイザ設定や出力列スキーマを変更する際は、新トークン列または新世代テーブルを追加して非同期バックフィルを行い、完了後に検索クエリを切り替える。
- **ロック・安全性確認観点**:
  - 旧トークナイズ出力への切り戻しが必要になる可能性に備え、既存トークン列の直接上書きを避ける。
  - 旧列廃止前に、後段インデックス・クエリが新列構造に対応しているか確認する。
  - バックフィル処理が稼働中の文書書き込みに対して過度なロックをかけないか確認する。
- **移行・切り戻し方針**: 切替期間中は旧トークン列を参照可能に保ち、検索品質低下時はクエリ参照先を旧列へ即座に戻す。
- **変更後検証**: 旧列削除前に、サンプル検索で旧トークン列とバックフィル済み新列の結果を比較確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **DDL Change Pattern**: When migrating an existing table's primary key or identifier column to UUIDv7, use expand-and-contract by adding a nullable UUIDv7 column, backfilling, indexing, and then promoting it.
- **Lock & Safety Checks**:
  - Do not run an in-place ALTER COLUMN TYPE on large production primary-key tables during active traffic.
  - Verify foreign-key references and application parsers handle the new UUIDv7 column before cutting over.
  - Build unique indexes carefully to minimize blocking on concurrent writes.
- **Transition & Rollback**: Dual-populate the old ID and new UUIDv7 column during rollout so application code can fall back to the legacy key before contract cleanup.
- **Post-Change Verification**: Check uniqueness, time ordering, and foreign-key integrity across staging tables before dropping legacy identifier columns.

#### JA
- **DDL変更パターン**: 既存テーブルの主キーや識別子列を UUIDv7 へ移行する際は expand-and-contract を用い、NULL 許容の UUIDv7 列追加→バックフィル→インデックス作成→昇格の順で進める。
- **ロック・安全性確認観点**:
  - 稼働トラフィック中の大規模主キーテーブルに対して、その場での ALTER COLUMN TYPE を実行しない。
  - 切替前に外部キー参照およびアプリ側パーサーが新 UUIDv7 列を扱えることを確認する。
  - 同時書き込みのブロッキングを抑えるよう、一意インデックスの構築手順を慎重に選ぶ。
- **移行・切り戻し方針**: 移行期間中は旧 ID と新 UUIDv7 列を二重投入し、最終クリーンアップ前は旧キーへ戻せる状態を維持する。
- **変更後検証**: 旧識別子列の削除前に、検証テーブルで一意性・時刻順序性・外部キー整合性を確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **DDL Change Pattern**: Treat external SQLite schema revisions on PG18 as versioned foreign tables: add a new foreign table mapping the updated SQLite file/schema before retiring the prior mapping.
- **Lock & Safety Checks**:
  - Coordinate external SQLite file schema edits before modifying foreign-table definitions.
  - Verify integer, real, text, blob, and NULL column compatibility on the updated foreign table.
  - Avoid replacing an actively queried SQLite file in place while pooled sessions may hold handles.
- **Transition & Rollback**: Point updated queries at the new foreign table while preserving the old table/file mapping for rapid rollback if type mapping or queries fail.
- **Post-Change Verification**: Run read checks on representative staging queries and confirm expected values before removing deprecated foreign-table definitions.

#### JA
- **DDL変更パターン**: PG18 上の外部 SQLite スキーマ変更は世代別外部テーブルとして扱い、旧マッピングを廃止する前に更新後 SQLite ファイル／スキーマ対応の新外部テーブルを追加する。
- **ロック・安全性確認観点**:
  - 外部テーブル定義を変更する前に、外部 SQLite ファイル側のスキーマ変更と事前調整する。
  - 更新後外部テーブルで整数・実数・テキスト・BLOB・NULL 列の型互換性を検証する。
  - プール接続がハンドルを保持している可能性がある間は、参照中 SQLite ファイルの直接差し替えを避ける。
- **移行・切り戻し方針**: 更新後クエリを新外部テーブルへ向ける一方で旧定義／旧ファイルを残し、型マッピング不整合時に迅速に戻せるようにする。
- **変更後検証**: 旧外部テーブル定義の削除前に、代表的な検証クエリで期待値と一致することを確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **DDL Change Pattern**: When changing embedding dimensions, models, or vector index definitions, add a new vector column (or table) with its own index and migrate queries after asynchronous backfill.
- **Lock & Safety Checks**:
  - Never alter embedding column dimensions in place on live tables.
  - Isolate heavy vector index creation from interactive OLTP pools and confirm sufficient storage headroom beforehand.
  - Verify filtered queries and metadata columns remain aligned with the new embedding column.
- **Transition & Rollback**: Keep the previous vector column and index online until recall checks pass on the new column; roll back by switching retrieval queries to the old column.
- **Post-Change Verification**: Compare top-k recall and query stability on a staging sample between old and new embedding columns before retiring legacy vectors.

#### JA
- **DDL変更パターン**: 埋め込み次元数・モデル・ベクトルインデックス定義を変更する際は、新ベクトル列（またはテーブル）と専用インデックスを追加し、非同期バックフィル後にクエリを切り替える。
- **ロック・安全性確認観点**:
  - 稼働中テーブルで埋め込み列の次元数を直接変更しない。
  - 重いベクトルインデックス作成は対話型 OLTP プールから分離し、事前に空き容量余裕を確認する。
  - フィルタ付き検索やメタデータ列が新埋め込み列と整合しているか確認する。
- **移行・切り戻し方針**: 新列の再現率確認が完了するまで旧ベクトル列・旧インデックスを稼働維持し、問題時は検索クエリを旧列へ戻す。
- **変更後検証**: 旧ベクトル削除前に、検証サンプルで新旧埋め込み列の top-k 再現率と検索安定性を比較確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **DDL Change Pattern**: When updating Chinese text-search parser settings, custom dictionaries, or indexed columns, create a parallel tsvector column or replacement full-text index before switching queries.
- **Lock & Safety Checks**:
  - Avoid blocking active document writes with synchronous full-table reindexing.
  - Verify UTF-8 encoding and custom dictionary edits against staging text before rebuilding production-shaped indexes.
  - Confirm dependent views or ranking queries remain compatible with the updated text-search configuration.
- **Transition & Rollback**: Retain the legacy parser configuration and index until search relevance passes review; roll back by redirecting search queries to the prior configuration.
- **Post-Change Verification**: Compare representative Chinese keyword searches on old and new indexes before dropping deprecated columns or indexes.

#### JA
- **DDL変更パターン**: 中国語全文検索のパーサー設定・カスタム辞書・インデックス対象列を更新する際は、クエリ切替前に並列 tsvector 列または置換全文検索インデックスを作成する。
- **ロック・安全性確認観点**:
  - 同期的な全表再インデックスで稼働中の文書書き込みを長時間ブロックしない。
  - 本番相当インデックス再構築の前に、検証文書で UTF-8 文字コードとカスタム辞書変更を確認する。
  - 依存ビューやランキングクエリが更新後テキスト検索設定と互換性を保つか確認する。
- **移行・切り戻し方針**: 検索適合性レビュー通過まで旧パーサー設定・旧インデックスを保持し、問題時は検索クエリ参照先を旧設定へ戻す。
- **変更後検証**: 廃止予定の列やインデックスを削除する前に、代表的な中国語キーワード検索で新旧結果を比較確認する。

