# Approved 16 Connection Pooling & Session Management Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: Gemini App Task (`GeminiアプリTask担当`)
> Theme: Connection Pooling & Session Management Confirmation Cards / コネクションプーリング・セッション管理確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)

## Overlap Check & Theme Pivot

The requested theme ("Performance tuning consultation & bottleneck isolation cards / 性能チューニング相談・ボトルネック切り分け確認カード") overlapped with existing staging draft PRs:

- **#2020** (`19bf67861b97f6ecb2382ce7418483fc00bd27d0`, `rehearsal/approved-16-perf-index-design-cards-en-ja-v1`)
- **#1979** (`21573c71a7e9c2fc5dc5ad990af2b8d55aeb9d41`, `rehearsal/troubleshooting-support-routing-41-en-ja-v1`)
- **#1947** (`5cf69a549a2b5aa5b684840b6ac47af4b26f0222`, `rehearsal/approved-16-catalog-faq-troubleshooting-en-ja-v1`)

Therefore, this draft pivots to an uncovered theme: **Connection Pooling & Session Management Confirmation Cards (EN/JA, 32 units)**.

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Pooling Compatibility**: Core HLL aggregation and query functions operate without relying on persistent per-session state, making transaction pooling generally viable when default settings suffice.
- **Session State Checks**:
  - Verify whether any session-local HLL parameters or search_path overrides are set outside the transaction.
  - Confirm temporary staging tables used for batch HLL unions are not retained across pooled checkouts.
  - Check that custom casts or roles accessing HLL types resolve consistently under pooled connections.
- **Connection Lifecycle**: Ensure pooled connections reset search_path and clear any temporary tables before returning to the pool; verify clean behavior when a backend reconnects after a planned restart.
- **Pooling Risk Signals**: Unexpected function-not-found errors from drifted search_path, leftover temp-table collisions across unrelated workloads, or unexplained memory growth in long-lived pooled backends.
- **Consultation Evidence**: Pooler mode summary (session vs transaction), anonymized search_path/GUC change patterns, representative query shape, and whether temp tables are used during HLL aggregation.

#### JA
- **プーリング適性**: 中核となる HLL 集計・参照関数は永続的なセッション固有状態に依存せず、既定設定で利用する範囲ではトランザクションプーリングとの相性は概ね良好。
- **セッション状態の確認観点**:
  - トランザクション外でセッションローカルな HLL 設定や search_path の上書きを行っていないか確認する。
  - バッチ union 処理用の一時テーブルがプール返却後に残留しないか確認する。
  - プール接続間で HLL 型を参照するロール権限・キャストが一貫して解決されるか確認する。
- **接続ライフサイクル方針**: プール返却前に search_path のリセットおよび一時テーブル破棄が行われるようにし、計画再起動後の再接続でも正常に動作するか確認する。
- **問題・リスクの兆候**: search_path のドリフトによる関数未検出エラー、別処理間での一時テーブル名衝突、または長寿命バックエンドでの意図しないメモリ増加。
- **相談時に揃える情報**: プーリング方式（セッション／トランザクション）、匿名化した search_path・GUC 変更パターン、代表的なクエリ形状、一時テーブル利用の有無。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Pooling Compatibility**: Stateless ICU string and collation calls work across pooled connections provided the target database encoding, collation, and search_path remain consistent.
- **Session State Checks**:
  - Verify whether application sessions dynamically change locale or ICU-related GUCs outside transaction boundaries.
  - Confirm pooled backends reuse the expected database collation and do not inherit stale session settings from prior callers.
  - Check prepared statement behavior if the pooler caches statements alongside locale-sensitive queries.
- **Connection Lifecycle**: Reset session-level locale or search_path customizations on checkin so subsequent clients receive predictable sorting and normalization behavior.
- **Pooling Risk Signals**: Intermittent sort-order shifts between consecutive requests, unexpected locale fallback warnings, or inconsistent expression results on reused connections.
- **Consultation Evidence**: Pooler mode, database encoding/collation summary, anonymized list of session-level SET statements, and sample input/output showing inconsistent ordering.

#### JA
- **プーリング適性**: 対象のデータベース文字コード・照合順序・search_path が一貫している限り、ステートレスな ICU 文字列処理・照合呼び出しはプール接続間で利用しやすい。
- **セッション状態の確認観点**:
  - アプリケーションがトランザクション境界外で動的にロケールや関連 GUC を変更していないか確認する。
  - 再利用されるバックエンドが直前利用者のセッション設定を引き継がず、想定の照合順序で動作するか確認する。
  - プーラーがプリペアドステートメントを保持する場合、ロケール依存クエリとの整合性を確認する。
- **接続ライフサイクル方針**: プール返却時にロケールや search_path のセッション変更をリセットし、後続クライアントで再現性のある並び順・正規化結果が得られる状態を保つ。
- **問題・リスクの兆候**: 連続リクエスト間でソート順が変動する事象、意図しないロケールフォールバック警告、または接続再利用時の式評価結果のばらつき。
- **相談時に揃える情報**: プーリング方式、DB 文字コード・照合順序の概要、匿名化したセッション SET 文の一覧、並び順不一致を示すサンプル入出力。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pooling Compatibility**: Remote ODBC connections held inside PostgreSQL backends tie backend lifetimes to external sources; isolate FDW traffic or prefer session pooling with bounded concurrency.
- **Session State Checks**:
  - Verify how external ODBC connections are opened, reused, and closed per PostgreSQL backend session.
  - Confirm user mappings do not accidentally leak between distinct application roles sharing a pool.
  - Check whether long-running remote reads block pooled backends from returning promptly.
- **Connection Lifecycle**: Configure bounded timeouts and separate pool groups for FDW queries so slow remote endpoints do not starve local database transactions.
- **Pooling Risk Signals**: Pool exhaustion caused by backends waiting on remote ODBC I/O, leaked external connections on the target source, or authentication errors after role switching.
- **Consultation Evidence**: Pooler topology (shared vs isolated FDW pool), anonymized foreign-server timeout/option notes, concurrent FDW query pattern, and backend wait symptoms.

#### JA
- **プーリング適性**: PostgreSQL バックエンド内で保持される外部 ODBC 接続はセッション寿命に紐付くため、FDW 通信はプールを分離するか同時実行数を抑えたセッションプーリングを優先検討する。
- **セッション状態の確認観点**:
  - PostgreSQL バックエンドごとに外部 ODBC 接続が開設・再利用・切断される挙動を確認する。
  - プールを共有する異なるアプリケーションロール間でユーザーマッピングが意図せず流用されないか確認する。
  - 時間のかかる外部参照によってバックエンドのプール返却が滞らないか確認する。
- **接続ライフサイクル方針**: 外部接続に適切なタイムアウトを設定し、FDW 用プールを通常トランザクション用と分離して遅延波及を防ぐ。
- **問題・リスクの兆候**: リモート ODBC 応答待ちによるプール枯渇、接続先側での外部接続リーク、またはロール切替後の認証エラー。
- **相談時に揃える情報**: プーラー構成（共有／FDW分離）、匿名化した外部サーバー設定・タイムアウト方針、FDW 同時実行パターン、バックエンド待機状況。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Pooling Compatibility**: GraphQL requests typically run cleanly under transaction pooling when per-request roles and JWT/context claims are strictly transaction-local (SET LOCAL).
- **Session State Checks**:
  - Verify every role switch and request-context variable uses transaction-local scoping rather than session-wide SET.
  - Confirm Row-Level Security policies read only transaction-local claims that reset automatically on commit or rollback.
  - Check whether schema introspection caches inside pooled sessions reflect recent DDL updates cleanly.
- **Connection Lifecycle**: Ensure request failures trigger rollback cleanly before returning the connection so no role or claim persists into the next request.
- **Pooling Risk Signals**: Cross-request authorization anomalies, stale claim values appearing in RLS checks, or outdated GraphQL schema responses on specific backends.
- **Consultation Evidence**: Pooler mode, anonymized role/claim switching pattern (SET vs SET LOCAL), RLS policy usage summary, and sample redacted error logs.

#### JA
- **プーリング適性**: リクエスト単位のロール切替やコンテキスト変数をトランザクションローカル（SET LOCAL）に限定すれば、GraphQL リクエストはトランザクションプーリングと親和性が高い。
- **セッション状態の確認観点**:
  - ロール切替やリクエストコンテキスト設定がセッション全体（SET）ではなく SET LOCAL になっているか確認する。
  - 行レベルセキュリティ（RLS）がコミット／ロールバック時に自動リセットされるトランザクションローカル値のみを参照するか確認する。
  - プール接続内でキャッシュされるスキーマ情報が、DDL 変更後に正しく更新されるか確認する。
- **接続ライフサイクル方針**: エラー発生時に確実にロールバックを完了させてから接続を返却し、直前のロールやクレームが次リクエストへ残らないようにする。
- **問題・リスクの兆候**: リクエストをまたぐ認可挙動の不整合、RLS 判定での古いクレーム残留、または特定バックエンドでの古い GraphQL スキーマ応答。
- **相談時に揃える情報**: プーリング方式、匿名化したロール・クレーム切替パターン（SET／SET LOCAL）、RLS 利用概要、マスク済みエラーログ抜粋。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Pooling Compatibility**: Pure encoding and decoding calls are stateless and compatible with both session and transaction pooling when salt and alphabet arguments are passed explicitly.
- **Session State Checks**:
  - Verify whether any wrapper functions read salt or alphabet values from session-level custom GUCs.
  - Confirm search_path consistency across pooled roles invoking hashids functions.
  - Check that prepared statement plans remain valid when pooled connections are recycled.
- **Connection Lifecycle**: Keep salt/alphabet configuration passed explicitly or reset custom GUCs per transaction; no external handle cleanup is required on disconnect.
- **Pooling Risk Signals**: Unexpected empty or mismatched decoded IDs after switching requests, or undefined-setting errors when custom GUCs are not reset or initialized.
- **Consultation Evidence**: Pooler mode, whether salt/alphabet are passed per call or via GUCs, anonymized wrapper query pattern, and sample mismatch observation.

#### JA
- **プーリング適性**: ソルトと文字集合を明示引数で渡す純粋なエンコード・デコード呼び出しはステートレスであり、セッション／トランザクション両方のプーリングに対応する。
- **セッション状態の確認観点**:
  - ラッパー関数がセッション単位のカスタム GUC からソルトや文字集合を参照していないか確認する。
  - プールされた各ロールで hashids 関数を呼び出す際の search_path の一貫性を確認する。
  - 接続リサイクル時にプリペアドステートメントが正常に動作するか確認する。
- **接続ライフサイクル方針**: ソルト・文字集合は呼び出しごとに明示するかトランザクション単位で管理し、切断時の外部ハンドル解放は不要。
- **問題・リスクの兆候**: リクエスト切替後にデコード結果が空・不一致になる事象、またはカスタム GUC 未初期化による設定未定義エラー。
- **相談時に揃える情報**: プーリング方式、ソルト／文字集合の渡し方（引数／GUC）、匿名化したラッパークエリ例、不一致発生時の状況メモ。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pooling Compatibility**: Read/search queries work under pooling, though per-backend dictionary initialization memory should be weighed when choosing pool size and backend lifetime.
- **Session State Checks**:
  - Verify whether dictionary customization relies on session-level settings or reloads that could diverge across backends.
  - Confirm consistent text-search configuration selection via search_path or schema-qualified references.
  - Observe whether newly spawned pooled backends exhibit one-time warmup latency on first segmentation call.
- **Connection Lifecycle**: Use controlled backend recycling to avoid simultaneous cold dictionary loads across many new connections, and verify memory stabilizes after warmup.
- **Pooling Risk Signals**: Latency spikes coinciding with new backend creation, inconsistent segmentation between older and newer backends after dictionary edits, or steadily rising resident memory.
- **Consultation Evidence**: Pooler mode and sizing approach (qualitative), custom dictionary usage flag, observed warmup symptom notes, and backend lifecycle policy.

#### JA
- **プーリング適性**: 検索・参照クエリ自体はプーリング下でも動作するが、プールサイズやバックエンド寿命の設計時にはバックエンドごとの辞書初期化メモリを考慮する必要がある。
- **セッション状態の確認観点**:
  - 辞書カスタマイズがセッション設定や再読み込みに依存し、バックエンド間で挙動が乖離しないか確認する。
  - search_path またはスキーマ修飾により、テキスト検索設定が一貫して選択されるか確認する。
  - 新規作成されたプール接続の初回トークナイズ時にウォームアップ遅延が出ないか観察する。
- **接続ライフサイクル方針**: 多数の接続が同時にコールドロードを起こさないようバックエンドのローテーションを制御し、ウォームアップ後のメモリ安定性を確認する。
- **問題・リスクの兆候**: 新規バックエンド生成と一致するレイテンシスパイク、辞書更新後の新旧バックエンド間の分割結果差異、または常駐メモリの継続増加。
- **相談時に揃える情報**: プーリング方式とサイズ設計方針（定性的）、カスタム辞書利用有無、初回遅延の観察メモ、バックエンド再生成方針。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Pooling Compatibility**: Validation functions and table CHECK constraints are stateless per call and work cleanly under both session and transaction pooling.
- **Session State Checks**:
  - Verify search_path consistency so validation functions resolve identically across pooled application roles.
  - Confirm no session-level temp schemas or temporary tables mask production constraint targets.
  - Check prepared statement compatibility if the application submits large recurring JSON payloads.
- **Connection Lifecycle**: Standard pool reset behavior is sufficient; confirm rejected payloads roll back cleanly without leaving lingering open transactions.
- **Pooling Risk Signals**: Idle-in-transaction connections left open by clients handling validation errors, or intermittent function-resolution failures from inconsistent search_path.
- **Consultation Evidence**: Pooler mode, client error-handling/rollback behavior note, search_path setup summary, and representative validation query shape.

#### JA
- **プーリング適性**: 検証関数およびテーブルの CHECK 制約は呼び出しごとにステートレスであり、セッション／トランザクション両方式のプーリングで問題なく動作する。
- **セッション状態の確認観点**:
  - プールされる各ロール間で検証関数が同一に解決されるよう、search_path の一貫性を確認する。
  - セッション固有の一時スキーマや一時テーブルが本番制約対象を隠蔽しないか確認する。
  - 反復的な JSON ペイロード送信時にプリペアドステートメントとの互換性を確認する。
- **接続ライフサイクル方針**: 通常のプールリセット動作で足りるが、検証エラーで拒否された際にトランザクションが開いたまま放置されないか確認する。
- **問題・リスクの兆候**: 検証エラー処理中のクライアントによる idle-in-transaction 接続の滞留、または search_path 不整合による断続的な関数未検出エラー。
- **相談時に揃える情報**: プーリング方式、エラー時のクライアント側ロールバック方針、search_path 設定概要、代表的な検証クエリ形状。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Pooling Compatibility**: Heavy export/import operations occupy backends and perform file I/O; isolate bulk Parquet jobs into a dedicated session pool rather than sharing OLTP pools.
- **Session State Checks**:
  - Verify whether Parquet read/write statements run inside long transactions that block pool reuse.
  - Confirm file-path and role permissions apply consistently across every backend in the dedicated pool.
  - Check client disconnect handling so aborted exports do not leave orphaned operations or partial files.
- **Connection Lifecycle**: Route scheduled Parquet transfers through separate credentials/pools and keep timeouts aligned with expected transfer duration so interactive pools stay responsive.
- **Pooling Risk Signals**: OLTP request queueing during Parquet exports, backend memory retention after large transfers, or partial-output files after abrupt disconnects.
- **Consultation Evidence**: Pool separation status, anonymized transfer workflow timing (qualitative), permission model summary, and disconnect/error observations.

#### JA
- **プーリング適性**: 大規模なエクスポート／インポートはバックエンドとファイル I/O を長時間占有するため、OLTP プールと共有せず専用のセッションプールへ分離することを検討する。
- **セッション状態の確認観点**:
  - Parquet の読み書きが長いトランザクション内で実行され、プール再利用を阻害していないか確認する。
  - 専用プール内の全バックエンドでファイルパスおよびロール権限が一貫して適用されるか確認する。
  - クライアント切断時に、中断された出力処理が孤立ジョブや不完全ファイルを残さないか確認する。
- **接続ライフサイクル方針**: 定期 Parquet 転送は別資格情報・別プールに分離し、対話型ワークロードへの波及を抑えるタイムアウト方針を設定する。
- **問題・リスクの兆候**: Parquet 出力中の OLTP リクエスト待機増加、大規模転送後のバックエンドメモリ保持、または急な切断後の不完全ファイル残留。
- **相談時に揃える情報**: プール分離の有無、匿名化した転送処理の傾向（定性的）、権限モデル概要、切断・エラー時の観察メモ。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pooling Compatibility**: Core similarity expressions can run under pooling, but threshold/configuration GUCs (when adjusted per query) require transaction-local scoping or reset on checkin.
- **Session State Checks**:
  - Verify whether the application modifies similarity threshold GUCs at runtime and ensure SET LOCAL is used under transaction pooling.
  - Confirm pooled connections do not retain stale threshold overrides from unrelated search requests.
  - Check search_path consistency across roles calling similarity functions.
- **Connection Lifecycle**: Reset similarity-related GUCs on pool checkin or wrap overrides strictly within explicit transactions so matching behavior stays deterministic.
- **Pooling Risk Signals**: Unexplained shifts in matching recall/precision across identical requests, or different results depending on which backend handled the query.
- **Consultation Evidence**: Pooler mode, anonymized list of runtime GUC changes (SET vs SET LOCAL), representative matching query shape, and sample result drift notes.

#### JA
- **プーリング適性**: 中核の類似度計算はプーリング下で実行できるが、しきい値等の関連 GUC を動的に変更する場合はトランザクションローカル設定または返却時リセットが必要。
- **セッション状態の確認観点**:
  - アプリケーションが実行時に類似度しきい値 GUC を変更する場合、トランザクションプーリング下では SET LOCAL を使っているか確認する。
  - 無関係な検索リクエストが残した古いきい値上書きが後続接続へ引き継がれないか確認する。
  - 類似度関数を呼ぶロール間で search_path が一貫しているか確認する。
- **接続ライフサイクル方針**: プール返却時の GUC リセットを行うか明示トランザクション内での上書きに限定し、照合結果の決定論性を保つ。
- **問題・リスクの兆候**: 同一リクエストでも適合率・再現率が揺らぐ事象、または担当バックエンドによって結果が変化する事象。
- **相談時に揃える情報**: プーリング方式、匿名化した実行時 GUC 変更一覧（SET／SET LOCAL）、代表的な照合クエリ形状、結果ドリフト観察メモ。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pooling Compatibility**: Statistics collection runs per backend automatically under both session and transaction pooling; monitoring queries can share an isolated low-concurrency read session pool.
- **Session State Checks**:
  - Confirm monitoring dashboards authenticate with dedicated read-only roles rather than sharing application write pools.
  - Verify whether pooler query multiplexing affects how per-user or per-database statistics are attributed.
  - Check that statistics reset operations (if ever used in staging) are restricted from regular pooled accounts.
- **Connection Lifecycle**: No per-request cleanup is required; ensure monitoring pollers release connections promptly and do not hold idle sessions unnecessarily.
- **Pooling Risk Signals**: All queries attributed to a single shared pooler database user making attribution harder, or monitoring pollers competing with app connections during incidents.
- **Consultation Evidence**: Pooler authentication/user-mapping model, monitoring query cadence description (qualitative), role separation summary, and attribution requirements.

#### JA
- **プーリング適性**: 統計収集自体はセッション／トランザクション両方式でバックエンドごとに自動動作する。監視クエリは低同時実行の参照専用プールへ分離すると安全。
- **セッション状態の確認観点**:
  - 監視ダッシュボードがアプリケーション更新用プールを共有せず、専用の参照ロールで接続しているか確認する。
  - プーラーによる接続集約が、ユーザー別・DB 別統計の帰属（見え方）に影響しないか確認する。
  - 統計リセット操作（検証時など）が一般のプールアカウントから実行不可になっているか確認する。
- **接続ライフサイクル方針**: リクエスト単位のクリーンアップは不要だが、監視ポーラーが不要にアイドル接続を保持せず速やかに返却するようにする。
- **問題・リスクの兆候**: 全クエリが単一のプーラー共通ユーザーに帰属し切り分けにくくなる事象、または障害時に監視クエリがアプリ接続と競合する事象。
- **相談時に揃える情報**: プーラー認証・ユーザーマッピング方式、監視クエリ実行方針（定性的）、ロール分離概要、統計帰属の要件。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Pooling Compatibility**: Repository snapshot jobs and diagnostic reporting should bypass general OLTP transaction pools and use dedicated maintenance/session connections.
- **Session State Checks**:
  - Confirm snapshot-taking roles connect directly or via a dedicated maintenance pool so jobs are not interrupted mid-snapshot.
  - Verify reporting views remain accessible under authorized read-only pooled roles without elevated privileges.
  - Check whether pooler connection counts affect reported session metrics or alert thresholds.
- **Connection Lifecycle**: Keep maintenance/reporting sessions short and explicitly closed after snapshot inspection; verify alerts reflect actual backend activity rather than pooler churn.
- **Pooling Risk Signals**: Missing or interrupted snapshots under aggressive transaction pooling, misleading idle-connection alerts caused by pooler keepalives, or repository lock waits.
- **Consultation Evidence**: Connection path for snapshot collector (direct vs pooled), reporting role model, observed alert noise notes, and backend count comparison.

#### JA
- **プーリング適性**: リポジトリのスナップショット取得や診断レポート処理は汎用 OLTP トランザクションプールを経由させず、専用の保守／セッション接続を使う。
- **セッション状態の確認観点**:
  - スナップショット取得ロールが直接接続または専用保守プールを使い、処理途中で中断されないか確認する。
  - レポートビューが過剰な権限なしで認可済み参照ロールからプール経由で参照できるか確認する。
  - プーラーの接続維持がセッション統計やアラート判定に影響しないか確認する。
- **接続ライフサイクル方針**: 保守・参照セッションは短時間に抑え確認後に確実に解放し、アラートがプーラー挙動ではなく実バックエンド活動を捉えるか検証する。
- **問題・リスクの兆候**: 過度なトランザクションプーリングによるスナップショット欠落・中断、キープアライブに起因するアイドル接続誤検知、またはリポジトリロック待ち。
- **相談時に揃える情報**: スナップショット収集の接続経路（直接／プール）、参照ロール構成、アラートノイズ観察メモ、実バックエンド数との差異。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Pooling Compatibility**: Tokenization queries can operate under pooled connections, though first-use model or dictionary loading overhead should be factored into pool sizing and backend recycling.
- **Session State Checks**:
  - Verify whether tokenizer configuration relies on session-level settings that differ across pooled callers.
  - Confirm repeated calls on reused connections return identical tokens without hidden state leakage.
  - Check whether memory used by loaded tokenizers remains bounded over long-lived pooled backends.
- **Connection Lifecycle**: Avoid aggressive idle-backend churn that triggers repeated cold tokenizer loads; stagger backend restarts when applying configuration changes.
- **Pooling Risk Signals**: Latency spikes on cold backends, differing token outputs across backends following config edits, or steadily climbing per-backend memory footprint.
- **Consultation Evidence**: Pooler mode and backend recycling policy, tokenizer config pattern (session vs global), warmup observation notes, and memory trend summary.

#### JA
- **プーリング適性**: トークナイズクエリはプール接続で動作するが、初回モデル・辞書読み込み負荷をプールサイズやバックエンド再生成方針に織り込む必要がある。
- **セッション状態の確認観点**:
  - トークナイザ設定がセッション単位の変更に依存し、プール呼び出し元ごとに差異が生じないか確認する。
  - 再利用接続での反復呼び出しが、隠れた状態漏れなく同一トークンを返すか確認する。
  - 長寿命のプールバックエンド上でトークナイザのメモリ使用量が安定しているか確認する。
- **接続ライフサイクル方針**: アイドル切断の繰り返しでコールドロードが多発しないよう制御し、設定変更時のバックエンド再起動は段階的に行う。
- **問題・リスクの兆候**: コールドバックエンドでのレイテンシスパイク、設定変更後のバックエンド間トークン差異、またはバックエンド当たりのメモリ継続増加。
- **相談時に揃える情報**: プーリング方式・バックエンド再生成方針、トークナイザ設定方式（セッション／全体）、ウォームアップ観察メモ、メモリ傾向サマリ。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pooling Compatibility**: Stateless UUIDv7 generation works seamlessly across both session and transaction pooling with minimal per-backend state.
- **Session State Checks**:
  - Verify search_path resolution when DEFAULT expressions invoke uuid_generate_v7 across different pooled roles.
  - Confirm application retry logic handles pooled transaction resets without accidentally reusing generated IDs.
  - Check clock consistency on the host serving pooled backends so generated values stay time-ordered.
- **Connection Lifecycle**: No custom disconnect cleanup is required; rely on normal pool transaction rollback and reset behavior.
- **Pooling Risk Signals**: Default-expression resolution errors after role switches, or unexpected time-order regressions attributable to host clock jumps rather than pooling.
- **Consultation Evidence**: Pooler mode, schema/search_path usage for DEFAULT definitions, client retry behavior summary, and host clock sync status.

#### JA
- **プーリング適性**: ステートレスな UUIDv7 生成はセッション／トランザクション両方式のプーリングで円滑に動作し、バックエンド固有状態への依存が極めて小さい。
- **セッション状態の確認観点**:
  - 異なるプールロール間で DEFAULT 式から UUIDv7 生成関数を呼ぶ際の search_path 解決を確認する。
  - トランザクション再試行時に生成済み ID を誤って再利用しないよう、アプリケーション側リトライ方針を確認する。
  - プールバックエンドをホストする OS の時刻同期が一貫し、生成値の時刻順が保たれるか確認する。
- **接続ライフサイクル方針**: 固有の切断時クリーンアップは不要で、通常のプール内ロールバックおよびリセット動作に委ねる。
- **問題・リスクの兆候**: ロール切替後の DEFAULT 式関数解決エラー、またはプーリング以外のホスト時刻ジャンプによる順序逆転。
- **相談時に揃える情報**: プーリング方式、DEFAULT 定義におけるスキーマ／search_path 利用方針、クライアント側リトライ概要、ホスト時刻同期状況。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Pooling Compatibility**: File-backed SQLite access ties backend sessions to OS file handles and SQLite locking semantics; isolate writes/heavy reads to a dedicated session pool with strict concurrency control.
- **Session State Checks**:
  - Verify whether pooled backends hold open SQLite file handles after queries finish or release them promptly.
  - Confirm write concurrency is serialized or restricted so multiple pooled backends do not trigger lock contention.
  - Check that role-based user mappings and OS file permissions stay consistent across all pooled backends.
- **Connection Lifecycle**: Keep SQLite FDW queries short, separate them from OLTP pools, and close or recycle backends cleanly before rotating or replacing the underlying SQLite file.
- **Pooling Risk Signals**: Database-locked errors under concurrent pooled requests, Windows file-sharing violations preventing file maintenance, or backend handle accumulation.
- **Consultation Evidence**: Pool isolation setup, read-only vs write access pattern, observed file-lock/sharing errors, and file rotation procedure.

#### JA
- **プーリング適性**: ファイルベースの SQLite アクセスは OS ファイルハンドルと SQLite のロック特性に結び付くため、更新や重い参照は同時実行数を絞った専用セッションプールへ分離する。
- **セッション状態の確認観点**:
  - クエリ完了後にプールバックエンドが SQLite ファイルハンドルを保持し続けないか、速やかに解放されるか確認する。
  - 複数プールバックエンドからの同時書き込みによるロック競合を防ぐため、直列化や権限制限があるか確認する。
  - 全プールバックエンド間でユーザーマッピングと OS ファイル権限が一貫しているか確認する。
- **接続ライフサイクル方針**: SQLite FDW クエリは短時間に抑えて OLTP プールから分離し、元 SQLite ファイルの差し替え・保守前には関連バックエンドを適切に解放する。
- **問題・リスクの兆候**: 同時プールリクエスト時の database locked エラー、ファイル保守を阻害する Windows 共有違反、またはファイルハンドル蓄積。
- **相談時に揃える情報**: プール分離構成、参照専用／更新ありの利用パターン、ロック・共有違反エラー観察メモ、ファイル差し替え手順。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Pooling Compatibility**: Vector similarity queries can run under transaction pooling when query-time search tuning GUCs are set with SET LOCAL; index builds should use dedicated maintenance connections.
- **Session State Checks**:
  - Verify whether per-query search parameters use SET LOCAL so overrides never bleed across pooled requests.
  - Confirm large index build or reindex operations are excluded from general application pools.
  - Check backend memory behavior after repeated high-dimensional queries on long-lived pooled connections.
- **Connection Lifecycle**: Reset query-level GUCs automatically at transaction end, and isolate heavy batch ingestion or index builds into dedicated session connections with appropriate timeouts.
- **Pooling Risk Signals**: Unexplained recall or latency variance between identical requests caused by leaked session GUCs, or OLTP starvation during vector index creation.
- **Consultation Evidence**: Pooler mode (app vs maintenance separation), anonymized list of query-time GUC changes, batch ingestion cadence description, and memory/latency notes.

#### JA
- **プーリング適性**: 検索時のチューニング GUC を SET LOCAL で指定すればベクトル類似検索はトランザクションプーリングで動作しやすい。インデックス構築は専用の保守接続へ分離する。
- **セッション状態の確認観点**:
  - クエリごとの検索パラメータ変更に SET LOCAL を使い、別リクエストへ設定が漏れないか確認する。
  - 大規模インデックス構築や REINDEX が汎用アプリケーションプールから分離されているか確認する。
  - 長寿命のプール接続で高次元クエリを反復した際のメモリ推移を確認する。
- **接続ライフサイクル方針**: トランザクション終了時にクエリ単位 GUC が自動リセットされる構成とし、重い一括投入・インデックス作成は専用セッション接続へ隔離する。
- **問題・リスクの兆候**: セッション GUC 漏れによる同一リクエスト間の再現率・レイテンシばらつき、またはインデックス作成中の OLTP 枯渇。
- **相談時に揃える情報**: プーリング方式（アプリ／保守分離）、匿名化した検索時 GUC 変更一覧、一括投入の運用方針、メモリ・レイテンシ観察メモ。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pooling Compatibility**: Read/search queries are compatible with pooling, while parser configuration GUCs and custom dictionary reloads should be managed carefully across pooled backends.
- **Session State Checks**:
  - Verify whether parser option GUCs are adjusted per session and enforce SET LOCAL under transaction pooling.
  - Confirm dictionary reload procedures account for existing long-lived pooled backends.
  - Check that UTF-8 client encoding remains consistent across all pooled application connections.
- **Connection Lifecycle**: Use staggered backend recycling after dictionary updates so active requests finish cleanly and all backends converge on the same parsing behavior.
- **Pooling Risk Signals**: Inconsistent Chinese segmentation between concurrent requests after dictionary or GUC edits, garbled tokens from encoding drift, or cold-load spikes.
- **Consultation Evidence**: Pooler mode, anonymized parser GUC usage (SET vs SET LOCAL), dictionary update/recycle workflow, and client encoding consistency note.

#### JA
- **プーリング適性**: 検索・参照クエリはプーリングで利用可能だが、パーサー設定 GUC やカスタム辞書の再読み込みはプール内の全バックエンドにわたって慎重に管理する必要がある。
- **セッション状態の確認観点**:
  - パーサー設定 GUC をセッション単位で変更している場合、トランザクションプーリング下では SET LOCAL を徹底しているか確認する。
  - 辞書再読み込み手順が、既存の長寿命プールバックエンドを考慮しているか確認する。
  - 全プール接続でクライアント文字コード（UTF-8）が一貫しているか確認する。
- **接続ライフサイクル方針**: 辞書更新後は進行中リクエストを正常終了させつつ段階的にバックエンドを再生成し、全バックエンドで解析挙動を収束させる。
- **問題・リスクの兆候**: 辞書・GUC 更新後の同時リクエスト間における分かち書き不一致、文字コードドリフトによる文字化け、またはコールドロード遅延。
- **相談時に揃える情報**: プーリング方式、匿名化したパーサー GUC 利用状況（SET／SET LOCAL）、辞書更新・再生成手順、文字コード一貫性メモ。

