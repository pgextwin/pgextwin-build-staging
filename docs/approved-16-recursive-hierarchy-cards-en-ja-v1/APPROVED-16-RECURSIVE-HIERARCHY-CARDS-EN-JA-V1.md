# 正式収録16拡張 再帰クエリ・階層データ確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-recursive-hierarchy-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2044`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator for distinct counts across rolled-up hierarchy levels.
- **Recursive query & hierarchy checks**:
  - Anchor and termination rules when rolling HLL sketches upward from leaf nodes to root ancestors so each node is merged only once per level.
  - Cycle detection on parent-child edges prior to recursive sketch union so loops do not spin indefinitely or inflate distinct counts.
  - Depth/path labeling and handling of orphaned nodes whose missing parent links prevent inclusion in root-level HLL rollups.
- **Search / comparison / display impact**: Duplicate traversal or unguarded cycles skew rolled-up distinct counts, while orphaned leaves silently disappear from top-level summaries and comparative tree dashboards.
- **Pre-change verification**: Run the recursive rollup on a fixture tree containing a multi-level branch, a deliberately cyclic edge, and an orphan node; confirm termination and compare root estimates against deduplicated leaf-only HLL unions.
- **Troubleshooting**: If rollup counts look inflated or the query hangs, inspect the recursive term for missing CYCLE detection, duplicate diamond edges, or repeated union passes across depths.

### JA (`hll-ja`)
- **役割**: 階層レベルごとのロールアップでユニーク件数を近似集計する確率的カーディナリティ推定拡張。
- **再帰クエリ・階層データの確認観点**:
  - 葉ノードからルート祖先へHLLスケッチを集約する際の起点と終了条件を明確にし、各階層で同一ノードが二重結合されないこと。
  - 再帰的なスケッチ和集合を行う前に親子エッジの循環検出を行い、ループによる無停止や推定値水増しを防ぐこと。
  - 深さ・経路ラベルの整合性と、親リンク欠落でルート集約から漏れる孤立ノードの扱い。
- **検索・比較・表示への影響**: 重複走査や未ガードの循環はロールアップ後のユニーク数を歪め、孤立した葉ノードは上位サマリーや階層比較画面から静かに欠落します。
- **移行や設定変更前の検証手順**: 多段ブランチ・意図的な循環エッジ・孤立ノードを含む検証ツリーで再帰集約を実行し、正常終了と葉のみ重複排除したHLL和集合との整合性を確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 集約値が膨らむ・処理が終わらない場合は、再帰項のCYCLE検出漏れ、ダイヤモンド重複経路、深さ間の多重結合有無を切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Recursive query & hierarchy checks**:
  - Anchor and termination rules when building locale-ordered recursive trees so collation-based ordering does not alter which rows qualify as roots.
  - Cycle detection performed on stable binary node IDs rather than locale-formatted path labels whose collated equality could merge distinct nodes.
  - Delimiter safety and deterministic path/depth sorting when ICU-localized names contain punctuation or diacritics.
- **Search / comparison / display impact**: Using localized display names in cycle checks or materialized paths can prematurely stop traversal on colliding labels, reorder siblings unexpectedly, or split displayed tree paths.
- **Pre-change verification**: Traverse a test hierarchy with accented, mixed-case, and delimiter-containing labels under each target locale; confirm identical row counts, node IDs, and deterministic depth ordering.
- **Troubleshooting**: When sibling order shifts or nodes vanish mid-tree, check whether recursion joined/checked equality on display strings instead of canonical IDs and inspect delimiter escaping in path labels.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **再帰クエリ・階層データの確認観点**:
  - ロケール順を伴う再帰ツリー生成で、照合順序の違いがルート抽出などの起点・終了条件を変えないこと。
  - 循環検出をロケール整形済みラベルではなく安定したノードIDで行い、照合等価による別ノード誤合流を防ぐこと。
  - ICUロケール名に区切り文字や発音記号が含まれる場合の経路結合の安全性と決定的な深さ順ソート。
- **検索・比較・表示への影響**: 表示名で循環検出や経路比較を行うと、ラベル衝突で走査が早期終了したり、兄弟ノードの並びや表示経路が意図せず変化したりします。
- **移行や設定変更前の検証手順**: アクセント記号・大文字小文字混在・区切り文字を含む階層データで対象ロケールごとに走査し、行数・ノードID・深さ順の一致を確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 兄弟順が変わる・途中のノードが消える場合は、再帰結合や循環判定に表示文字列を使っていないか、経路区切り文字のエスケープ漏れがないかを切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Recursive query & hierarchy checks**:
  - Confirming anchor and termination predicates evaluate identically on remote ODBC tables, including NULL parent-ID handling across drivers.
  - Applying cycle detection and path tracking in PostgreSQL when remote ODBC sources lack native CYCLE clauses or rewrite recursive terms.
  - Handling missing remote parent rows caused by replication lag, permissions, or partial syncs without corrupting depth or path displays.
- **Search / comparison / display impact**: Repeated remote round-trips per recursion level amplify latency and may return inconsistent snapshots if remote rows mutate mid-traversal, causing missing or duplicated branches.
- **Pre-change verification**: Compare recursive traversal results between a direct remote query and the foreign table on a small test hierarchy containing NULL roots, a cycle, and a dangling parent key; inspect execution plans.
- **Troubleshooting**: If row counts fluctuate or traversal stalls, check remote fetch frequency, ODBC NULL/type mapping for parent keys, snapshot consistency, and whether cycle guards ran locally.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **再帰クエリ・階層データの確認観点**:
  - 起点・終了条件（特に親IDのNULL扱い）がドライバ差を含めリモートODBCテーブル上で同一に評価されること。
  - リモートODBC側がCYCLE句をネイティブ支援しない場合、PostgreSQL側で循環検出と経路追跡を実施すること。
  - 同期遅延・権限差・部分同期でリモート親行が欠落しても、深さや経路表示が破損しないこと。
- **検索・比較・表示への影響**: 再帰階層ごとのリモート往復は遅延を増大させ、走査中のリモート更新によってスナップショット不整合や枝の欠落・重複を招きます。
- **移行や設定変更前の検証手順**: NULLルート・循環・参照先欠落を含む小規模テスト階層でリモート直接照会と外部テーブル経由を比較し、結果と実行計画を確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 行数が揺らぐ・処理が終わらない場合は、リモート取得回数、親キーのODBC型/NULL変換、スナップショット整合性、ローカル側サイクルガード有無を切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Recursive query & hierarchy checks**:
  - Documenting clear anchor rules and maximum selection depth boundaries so nested GraphQL hierarchy queries terminate predictably.
  - Enforcing cycle detection in underlying SQL views/functions before exposing recursive node edges through GraphQL fields.
  - Representing computed depth, materialized path, and nullable/missing parent references consistently in GraphQL schema types.
- **Search / comparison / display impact**: Unbounded nested queries can exhaust API execution resources, while exposing dangling parent IDs without consistent nullability breaks tree UI rendering across clients.
- **Pre-change verification**: Test GraphQL queries for root-only reads, multi-level nested expansions, cyclic-edge fixtures, and orphaned children; verify serialized depth/path values match underlying SQL outputs.
- **Troubleshooting**: When API tree responses truncate or time out, check selection-depth limits, underlying SQL CYCLE guards, nullable parent field definitions, and pagination ordering on sibling lists.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **再帰クエリ・階層データの確認観点**:
  - ネストしたGraphQL階層クエリが予測可能に終了するよう、起点規則と選択深さの上限方針を仕様上で明示すること。
  - 再帰ノードエッジをGraphQLフィールドへ公開する前に、下層SQLビュー/関数側で循環検出を強制すること。
  - 計算済みの深さ・経路文字列・欠落可能な親参照のNULL許容性をGraphQLスキーマ型上で一貫させること。
- **検索・比較・表示への影響**: 上限のないネストクエリはAPIリソース枯渇を招き、参照切れの親IDを不整合なNULL規則で返すとクライアント側のツリー表示が崩れます。
- **移行や設定変更前の検証手順**: ルート単体取得・多段展開・循環データ・孤立子ノードのGraphQLクエリを実行し、深さ/経路値が下層SQL結果と一致することを確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: API応答が途中で切れる・タイムアウトする場合は、選択深さ制限、下層SQLのCYCLEガード、親フィールドのNULL許容定義、兄弟ページング順を切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Recursive query & hierarchy checks**:
  - Performing recursive anchor and termination checks on raw integer keys rather than encoded hashid strings so joins remain fast and unambiguous.
  - Detecting cycles using canonical integer node IDs so hashid configuration changes never bypass cycle tracking.
  - Encoding depth/path segments consistently (or keeping path strings human-readable) and documenting behavior when a decoded parent hashid fails to match any row.
- **Search / comparison / display impact**: Encoding parent/child keys with mismatched salt or alphabet breaks hierarchy joins, causing entire subtrees to appear orphaned or producing misleading displayed paths.
- **Pre-change verification**: Decode sample root, leaf, and path hashids and verify exact join integrity against the underlying integer tree table, including invalid-token negative tests.
- **Troubleshooting**: If child nodes detach from parents or root queries return empty sets, verify salt/alphabet/min-length parity across all hierarchy tables and ensure recursion runs on decoded integer keys.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **再帰クエリ・階層データの確認観点**:
  - 再帰の起点・終了条件は符号化済みhashid文字列ではなく元の整数キーで評価し、結合を高速かつ一意に保つこと。
  - 循環検出は正規の整数ノードIDで行い、hashid設定変更によってサイクル追跡がすり抜けないこと。
  - 深さ・経路セグメントの符号化方針（または可読経路文字列との使い分け）と、復号した親hashidが一致しない場合の扱いを明記すること。
- **検索・比較・表示への影響**: salt/alphabet不一致で親子キーを符号化すると階層結合が切れ、サブツリー全体が孤立したり経路表示が誤ったりします。
- **移行や設定変更前の検証手順**: ルート・葉・経路のhashidサンプルを復号して整数ツリーテーブルとの結合整合性を確認し、不正トークンの負テストも実施します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 子ノードが親から外れる・ルート取得が空になる場合は、階層テーブル間のsalt/alphabet/最小長設定一致と、再帰が復号済み整数キー上で動作しているかを切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Recursive query & hierarchy checks**:
  - Separating structural hierarchy traversal (anchor/termination on node IDs) from jieba full-text filtering so keyword mismatches do not prematurely cut off descendant branches.
  - Ensuring cycle detection tracks node IDs independently of segmented title/path tokens.
  - Preserving delimiter boundaries when indexing materialized Chinese path strings so category-level depth matching remains accurate.
- **Search / comparison / display impact**: Filtering recursive terms directly with full-text predicates hides matching descendants under non-matching parents, while merged path tokens blur parent/child depth distinctions.
- **Pre-change verification**: Search test keywords that appear only at child/leaf depth beneath non-matching parents; verify ancestor-path display and confirm no duplicate or dropped nodes.
- **Troubleshooting**: If descendant hits vanish in category searches, check whether the jieba predicate was placed inside the recursive step instead of after traversal, and inspect path-delimiter tokenization.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **再帰クエリ・階層データの確認観点**:
  - 構造的な階層走査（ノードIDでの起点・終了）とjieba全文フィルタを分離し、親のキーワード不一致で子孫枝が途切れないこと。
  - 循環検出は形態素分割後のタイトル/経路トークンとは独立にノードIDで追跡すること。
  - 中国語の実体化経路文字列を索引化する際に区切り境界を保持し、カテゴリ階層の深さ判定が正確であること。
- **検索・比較・表示への影響**: 再帰項の内部で全文述語を直接適用すると非一致親の下にある一致子孫が隠れ、経路トークンが結合されると親子境界が曖昧になります。
- **移行や設定変更前の検証手順**: 親には含まれず子/葉のみに含まれるキーワードで検証検索を行い、祖先経路表示とノードの欠落・重複なしを確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: カテゴリ検索で子孫の一致が消える場合は、jieba条件が走査後ではなく再帰ステップ内に置かれていないか、経路区切りの分割結果を切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Recursive query & hierarchy checks**:
  - Validating required root/parent keys and explicit nullability rules on JSON hierarchy documents before recursive SQL expansion.
  - Documenting whether self-referencing or cyclic IDs are checked outside JSON Schema (since schema validation alone cannot detect multi-row cycles).
  - Constraining path arrays and depth fields to consistent element types and valid bounds before display or sorting.
- **Search / comparison / display impact**: Malformed JSON parent links or mixed-type IDs (string vs. integer) cause recursive casts to fail, drop subtrees silently, or distort rendered tree depth.
- **Pre-change verification**: Validate positive and negative JSON fixtures covering root nodes, valid children, missing parent keys, mismatched ID types, and deep/empty path arrays.
- **Troubleshooting**: When JSON-backed trees fail mid-query or lose branches, inspect schema rules for ID typing and required parent fields, then check SQL-side cycle detection across multi-row relationships.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **再帰クエリ・階層データの確認観点**:
  - 再帰SQL展開の前に、JSON階層ドキュメントの必須ルート/親キーとNULL許容規則をスキーマ検証すること。
  - 複数行にまたがる循環参照はJSON Schema単体では検出できないため、SQL側での循環検出と併用する方針を明記すること。
  - 表示・ソート前に、経路配列や深さフィールドの要素型と有効範囲を制約すること。
- **検索・比較・表示への影響**: 不正なJSON親リンクやID型混在（文字列と整数）は再帰時の型変換失敗、サブツリー欠落、表示深さの歪みを招きます。
- **移行や設定変更前の検証手順**: ルートノード・正常子ノード・親キー欠落・ID型不一致・空/深い経路配列を含む正負テストデータを適用スキーマで検証します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: JSON由来のツリーが途中で失敗・欠落する場合は、ID型と必須親キーのスキーマ制約を確認し、複数行間の循環検出をSQL側で切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Recursive query & hierarchy checks**:
  - Ensuring root-indicator NULL parent IDs survive Parquet export/import without turning into empty strings or sentinel zeros that break anchor queries.
  - Validating edge integrity and running cycle detection after importing Parquet snapshots before exposing hierarchical tables.
  - Preserving computed depth integers and path array/string columns accurately across Parquet schema round-trips.
- **Search / comparison / display impact**: Partial Parquet shard loads leave dangling parent keys, splitting one tree into disconnected fragments and producing incorrect depth counts or incomplete search rollups.
- **Pre-change verification**: Export a reference hierarchy to Parquet, re-import it, and compare anchor root counts, max depth, cycle-check results, and full path lists against the source table.
- **Troubleshooting**: If imported hierarchy row counts or roots mismatch the source, check NULL vs. empty-string encoding, missing partition shards (orphan parents), and path column schema types.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **再帰クエリ・階層データの確認観点**:
  - ルートを示すNULLの親IDがParquet入出力後に空文字や番兵値へ変化せず、起点クエリが壊れないこと。
  - Parquetスナップショット取り込み後にエッジ整合性検証と循環検出を実施してから階層テーブルを公開すること。
  - 計算済みの深さ整数値や経路配列/文字列列がParquetスキーマの往復変換で正確に保持されること。
- **検索・比較・表示への影響**: Parquetシャードの部分読込は参照切れ親キーを残し、1つのツリーを分断して深さ集計や検索ロールアップを不完全化します。
- **移行や設定変更前の検証手順**: 基準階層をParquetへ書き出して再読込し、ルート件数・最大深さ・循環検出結果・全経路一覧を元テーブルと比較します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 取込後の行数やルートが元と一致しない場合は、NULL/空文字の符号化差、シャード欠落による孤立親、経路列スキーマ型を切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Recursive query & hierarchy checks**:
  - Driving recursive anchor and termination logic strictly by exact node/parent ID equality rather than fuzzy similarity thresholds.
  - Preventing similarity-based matching from creating unintended parent-child edges that introduce cycles during traversal.
  - Clearly separating fuzzy label match scores from structural hierarchy depth when rendering search results and breadcrumbs.
- **Search / comparison / display impact**: Attaching children via similarity scores instead of exact keys merges unrelated branches, spawns runaway cycles, and displays misleading ancestor paths.
- **Pre-change verification**: Run exact-ID traversal as a baseline alongside similarity-assisted candidate matching; confirm zero spurious cycles and consistent depth/path labeling.
- **Troubleshooting**: If unrelated categories merge or recursion runs away, verify parent-child join predicates use exact IDs only and confirm similarity functions run solely in post-traversal ranking.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **再帰クエリ・階層データの確認観点**:
  - 再帰の起点・終了制御はあいまい類似度ではなく、ノードID・親IDの完全一致のみで駆動すること。
  - 類似度ベースの一致で意図しない親子エッジが形成され、走査中に循環が発生しないよう分離すること。
  - 検索結果やパンくず表示で、あいまいラベル一致スコアと構造上の階層深さを明確に区別すること。
- **検索・比較・表示への影響**: 厳密キーでなく類似度スコアで子を結合すると無関係な枝が合流し、暴走する循環や誤った祖先経路表示を引き起こします。
- **移行や設定変更前の検証手順**: 厳密ID走査をベースラインとして類似度補助候補と比較し、誤った循環が発生しないことと深さ/経路ラベルの整合性を確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 無関係なカテゴリが混ざる・再帰が暴走する場合は、親子結合条件が完全一致IDのみか、類似度関数が走査後ランキングだけに限定されているかを切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Recursive query & hierarchy checks**:
  - Monitoring CPU and I/O baselines for recursive CTE workloads to catch runaway loops or missing termination bounds early.
  - Checking temporary spill/I/O growth when wide materialized path columns or unguarded cycles inflate recursive working tables.
  - Comparing resource impact before and after adding parent-ID indexes or CYCLE/SEARCH clauses.
- **Search / comparison / display impact**: pg_stat_kcache does not modify hierarchy rows, but overlooking rising CPU/I/O deltas hides non-terminating traversals or missing-index scans that stall interactive tree views.
- **Pre-change verification**: Capture baseline kcache deltas for standard root-to-leaf and ancestor-lookup queries in staging before modifying recursive SQL or adding depth/path columns.
- **Troubleshooting**: When a recursive query runs slowly or stalls, compare kcache CPU vs. read/write I/O deltas to distinguish CPU-heavy path formatting/loops from large working-table disk spills.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **再帰クエリ・階層データの確認観点**:
  - 再帰CTEワークロードのCPU・I/Oベースラインを観測し、暴走ループや終了条件漏れを早期検知できること。
  - 幅広の実体化経路列や未ガードの循環で再帰作業テーブルが肥大化する際の一時領域/I/O増加を確認すること。
  - 親IDインデックス追加やCYCLE/SEARCH句導入の前後のリソース影響を比較すること。
- **検索・比較・表示への影響**: pg_stat_kcache自体は階層行を変えませんが、CPU/I/O悪化を見逃すと無停止走査やインデックス欠落によりツリー画面が遅延します。
- **移行や設定変更前の検証手順**: 再帰SQL変更や深さ/経路列追加の前に、検証環境で標準的な子孫・祖先検索クエリのkcache差分ベースラインを取得します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 再帰クエリが遅い・終わらない場合は、kcacheのCPUと読込/書込I/O差分を比較し、経路整形/ループ負荷（CPU律速）か作業テーブルのディスク溢れ（I/O律速）かを切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Recursive query & hierarchy checks**:
  - Tracking long-running recursive queries across snapshots to surface missing termination conditions or unexpected cyclic data.
  - Monitoring temporary file usage and memory pressure caused by deep path arrays or high-fanout recursive CTE expansions.
  - Verifying table statistics and autovacuum health after bulk parent-child reparenting or hierarchy rebuilds.
- **Search / comparison / display impact**: Monitoring does not alter hierarchy outputs, but stale planner statistics after bulk reparenting cause inefficient join orders and degraded tree-expansion latency.
- **Pre-change verification**: Confirm snapshot collection stays active during staged hierarchy rebuilds and recursive benchmark queries, ensuring long-query visibility.
- **Troubleshooting**: If tree queries suddenly slow down or time out, review pg_statsinfo snapshots for long-running recursive states, temp-file spikes, lock waits, or missed analyze runs.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **再帰クエリ・階層データの確認観点**:
  - スナップショット間で長時間実行中の再帰クエリを追跡し、終了条件漏れや想定外の循環データを検知できること。
  - 深い経路配列や高ファンアウト再帰CTE展開に伴う一時ファイル増加・メモリ圧迫を監視できること。
  - 親子付け替えの大量更新や階層再構築後にテーブル統計情報・autovacuum健全性を確認すること。
- **検索・比較・表示への影響**: 監視自体は階層結果を変えませんが、大量の親変更後に統計情報が陳腐化すると結合順が悪化しツリー展開が遅くなります。
- **移行や設定変更前の検証手順**: 検証環境での階層再構築と再帰ベンチマーク中にスナップショット収集が継続し、長時間クエリが捕捉できることを確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: ツリークエリが急に遅くなった・タイムアウトした場合は、pg_statsinfoから長時間再帰・一時ファイル急増・ロック待ち・ANALYZE漏れを切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Recursive query & hierarchy checks**:
  - Keeping structural anchor, termination, and cycle-detection logic strictly on node IDs rather than tokenized document strings.
  - Preserving separator boundaries when tokenizing hierarchical breadcrumbs or path labels so ancestor/descendant levels stay distinct.
  - Applying tokenized text filtering after or cleanly alongside recursive traversal so non-matching intermediate nodes do not hide matching leaves.
- **Search / comparison / display impact**: Flattening path delimiters during tokenization blurs depth boundaries, while filtering parent rows early drops matching child documents from hierarchical search results.
- **Pre-change verification**: Preview tokens for multi-level path strings containing punctuation and repeated segment names; verify recursive search results match expected descendant counts and breadcrumbs.
- **Troubleshooting**: If hierarchical text search misses leaf documents or mixes levels, check where the token predicate executes relative to the recursive CTE and review delimiter handling.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **再帰クエリ・階層データの確認観点**:
  - 構造的な起点・終了・循環検出はトークン化済み文字列ではなくノードID上で厳密に維持すること。
  - パンくずや経路ラベルをトークン化する際も区切り境界を保持し、祖先・子孫レベルを区別できること。
  - 非一致の中間ノードが一致する葉を隠さないよう、トークンフィルタを走査後または再帰と分離して適用すること。
- **検索・比較・表示への影響**: トークン化で経路区切りが潰れると深さ境界が曖昧になり、親行を先に絞り込むと一致する子文書が階層検索結果から脱落します。
- **移行や設定変更前の検証手順**: 記号や同名セグメントを含む多段経路文字列のトークン出力を確認し、再帰検索結果の子孫件数とパンくず表示が一致することを検証します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 階層テキスト検索で葉文書が漏れる・階層が混ざる場合は、トークン条件が再帰CTEの前後どこで適用されているかと区切り文字処理を切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Recursive query & hierarchy checks**:
  - Avoiding assumptions that UUIDv7 creation order matches parent-before-child hierarchy order during recursive anchor/termination checks.
  - Using explicit UUIDv7 node IDs for cycle detection and path arrays so newly reparented older nodes still terminate cleanly.
  - Handling missing parent UUIDv7 references gracefully when backfills or out-of-order imports insert children before parents.
- **Search / comparison / display impact**: Sorting siblings by UUIDv7 reflects insertion time rather than logical tree order, and out-of-order inserts temporarily break parent links in tree displays.
- **Pre-change verification**: Test recursive queries with an older UUIDv7 reparented beneath a newer UUIDv7, plus a child whose parent UUIDv7 is absent; verify cycle safety and expected depth/path output.
- **Troubleshooting**: If reparented nodes disappear or tree order looks chronological instead of structural, verify anchor predicates do not filter by UUIDv7 timestamp order and inspect orphan-handling joins.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **再帰クエリ・階層データの確認観点**:
  - 再帰の起点・終了チェックで、UUIDv7の生成順が「親が先・子が後」という階層順と一致する前提を置かないこと。
  - 循環検出と経路配列には明示的なUUIDv7ノードIDを用い、新しい親の下へ古いノードを付け替えても正常終了すること。
  - バックフィルや順序逆転取込で親より先に子が入った場合でも、欠落親UUIDv7を安全に扱えること。
- **検索・比較・表示への影響**: 兄弟ノードをUUIDv7順で並べると論理階層順ではなく挿入時刻順になり、順序逆転取込中はツリー表示で親リンクが一時的に切れます。
- **移行や設定変更前の検証手順**: 新しいUUIDv7配下へ古いUUIDv7を付け替えたケースと親UUIDv7欠落ケースで再帰クエリを実行し、循環安全性と深さ/経路表示を確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 付け替えノードが消える・表示が時系列順になる場合は、起点条件がUUIDv7時刻順に依存していないかと孤立ノード結合条件を切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Recursive query & hierarchy checks**:
  - Verifying SQLite parent-ID storage classes (NULL vs. empty string vs. integer/text mismatch) so recursive anchor and join conditions match accurately.
  - Running cycle detection in PostgreSQL and confirming foreign-table joins terminate even when SQLite lacks strict foreign-key enforcement.
  - Checking for orphaned rows and consistent depth/path formatting across FDW reads where SQLite foreign keys may be disabled.
- **Search / comparison / display impact**: Unenforced SQLite foreign keys or mixed TEXT/INTEGER IDs silently sever hierarchy links, yielding unexpected root nodes, missing subtrees, or divergent row counts.
- **Pre-change verification**: Inspect SQLite storage classes and orphan-parent counts directly, then run the recursive traversal via the foreign table with a cycle fixture and compare against expected tree output.
- **Troubleshooting**: If row counts mismatch or traversal loops, check SQLite storage-class consistency on parent/node IDs, disabled FK constraints creating cycles/orphans, and local CYCLE guard behavior.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **再帰クエリ・階層データの確認観点**:
  - SQLiteの親IDストレージクラス（NULL/空文字/整数・文字列混在）を確認し、再帰の起点・結合条件が正確に一致すること。
  - SQLite側で外部キー制約が無効でもPostgreSQL側で循環検出を行い、外部テーブル結合が確実に終了すること。
  - 外部キー未強制により生じ得る孤立行の扱いと、FDW経由での深さ/経路表示の一貫性。
- **検索・比較・表示への影響**: SQLiteの外部キー未強制やTEXT/INTEGER混在は階層リンクを静かに切断し、想定外ルート化・サブツリー欠落・行数不一致を招きます。
- **移行や設定変更前の検証手順**: SQLite側のストレージクラスと孤立親件数を直接確認した上で、循環データを含む外部テーブルで再帰走査し期待結果と比較します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 行数が合わない・処理がループする場合は、親子IDのストレージクラス整合性、FK無効による循環/孤立、ローカルCYCLEガード動作を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Recursive query & hierarchy checks**:
  - Separating recursive graph traversal (exact anchor, termination, and cycle detection on IDs) from approximate nearest-neighbor (ANN) vector queries.
  - Avoiding use of vector similarity links as recursive parent-child edges to prevent unintended dense cycles and runaway expansions.
  - Applying subtree/path predicates consistently when combining hierarchical scoping with ANN vector ranking.
- **Search / comparison / display impact**: Running ANN post-filtering on small subtrees can return fewer results than requested, while conflating vector neighbors with tree descendants distorts depth and breadcrumb displays.
- **Pre-change verification**: Compare ANN-scoped subtree queries against exact scans for a root node, a narrow deep branch, and an orphaned node; verify cycle-free traversal and accurate path attribution.
- **Troubleshooting**: If subtree vector results return too few rows or look hierarchically wrong, verify whether traversal used exact IDs vs. vector neighbors and check pre- vs. post-filter placement.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **再帰クエリ・階層データの確認観点**:
  - IDに基づく厳密な再帰走査（起点・終了・循環検出）と近似近傍（ANN）ベクトル検索を明確に分離すること。
  - 高密度な循環や暴走展開を防ぐため、ベクトル類似度リンクを再帰の親子エッジとして使わないこと。
  - 階層スコープとANNランキングを組み合わせる際、サブツリー/経路条件を一貫した位置で適用すること。
- **検索・比較・表示への影響**: 小さなサブツリーへのANN事後フィルタは要求件数未満を返す場合があり、ベクトル近傍と階層子孫を混同すると深さ・パンくず表示が歪みます。
- **移行や設定変更前の検証手順**: ルート・狭い深部ブランチ・孤立ノードの各ケースでANN絞り込み結果と厳密走査を比較し、循環なしと経路表示の正確性を確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: サブツリー内ベクトル検索が少なすぎる・階層が誤っている場合は、走査が厳密IDで実行されているかと事前/事後フィルタ位置を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Recursive query & hierarchy checks**:
  - Running recursive anchor, termination, and cycle checks purely on structural IDs rather than SCWS-segmented category or title text.
  - Keeping explicit delimiter characters outside indexed path words so hierarchical depth segments stay unambiguous after parsing.
  - Separating recursive expansion from SCWS full-text filtering so non-matching ancestor categories do not prune matching descendant entries.
- **Search / comparison / display impact**: Filtering intermediate Chinese category labels during recursion hides matching leaf items, and delimiter loss flattens displayed breadcrumb hierarchies.
- **Pre-change verification**: Test queries matching leaf-only Chinese terms under non-matching parents; verify complete ancestor paths, accurate depth counts, and deterministic ordering.
- **Troubleshooting**: If expected child nodes are absent in Chinese category searches, check whether the SCWS predicate ran inside the recursive term and inspect custom dictionary splitting of path delimiters.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **再帰クエリ・階層データの確認観点**:
  - 再帰の起点・終了・循環チェックをSCWS分割後のカテゴリ/タイトル文字列ではなく、構造IDのみで実行すること。
  - パース後も階層深さの区切りが曖昧にならないよう、明示的な区切り文字を索引語と分離して扱うこと。
  - 非一致の祖先カテゴリで一致する子孫が刈り取られないよう、再帰展開とSCWS全文フィルタを分離すること。
- **検索・比較・表示への影響**: 再帰途中で中国語カテゴリラベルを絞り込むと一致する葉項目が隠れ、区切り消失はパンくず階層表示を平坦化させます。
- **移行や設定変更前の検証手順**: 非一致の親配下にある葉のみ一致する中国語語句で検索検証し、完全な祖先経路・正確な深さ・決定的な並び順を確認します。
- **行数が想定と違う／処理が終わらない場合の切り分け**: 中国語カテゴリ検索で期待する子ノードが出ない場合は、SCWS条件が再帰項内に入っていないかとカスタム辞書による区切り分割を切り分けます。

