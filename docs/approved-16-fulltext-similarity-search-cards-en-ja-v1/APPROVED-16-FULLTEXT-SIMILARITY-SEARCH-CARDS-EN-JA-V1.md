# Approved 16 Full-Text & Similarity Search Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: Full-Text & Similarity Search Confirmation Cards / 全文検索・類似検索確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2042`): `0` thematic overlaps (`#1946`/`#1967`/`#1971` are catalog/SEO search metadata only, non-overlapping)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Use HLL only for distinct-count estimation over search logs or matched document sets—not for ranking or exact keyword retrieval.
  - Normalize search terms consistently before hashing them into HLL sketches for query-analytics dashboards.
  - Keep language/casing rules aligned between full-text query logging and HLL cardinality reporting.
- **Search, Comparison & Display Impact**: HLL sketches cannot return matching documents; inconsistent query normalization splits identical searches into separate counted terms.
- **Pre-Change Verification**: Verify staging search-analytics queries aggregate normalized terms into HLL sketches consistently alongside exact sample counts.
- **Troubleshooting Missing Docs / Ranking Issues**: If unique-query estimates diverge from expectations, check term normalization, stopword removal, and casing rules before hashing.

#### JA
- **全文検索・類似検索の確認観点**:
  - HLL は検索ログやヒット集合のユニーク件数推定専用とし、ランキングや厳密検索の代替に使わない。
  - 検索分析ダッシュボード向け HLL 投入前に、検索語の正規化規則を統一する。
  - 全文検索クエリのログ記録と HLL 集計間で言語・大小文字ルールを揃える。
- **検索・比較・表示への影響**: HLL スケッチから該当文書は取得できず、検索語正規化の不統一は同一検索を別語として重複計上させる。
- **移行・設定変更前の検証手順**: 検証環境で正規化済み検索語が HLL 集計へ一貫投入されるか、サンプル厳密件数と併せて確認する。
- **文書欠落・順位ズレ時の切り分け**: ユニーク検索数推定がずれた場合は、ハッシュ化前の正規化・ストップワード除去・大小文字統一を確認する。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Apply consistent ICU Unicode normalization and case-folding before indexing or comparing multilingual search text on PG18.
  - Align database text-search language configurations with the ICU locales expected by users.
  - Define deterministic secondary sort keys when multiple matched documents share equal relevance ranks.
- **Search, Comparison & Display Impact**: Mismatched locale or normalization rules cause missed accent/case variants and unstable tie-breaking in ranked search displays.
- **Pre-Change Verification**: Run staging multilingual search tests covering accented Latin, CJK, mixed case, and punctuation variants under the target ICU locale.
- **Troubleshooting Missing Docs / Ranking Issues**: If relevant multilingual documents are missing or misordered, inspect active collation/locale, normalization parity, and tie-break ordering.

#### JA
- **全文検索・類似検索の確認観点**:
  - PG18 の多言語検索テキストに対し、索引化前と比較時で ICU Unicode 正規化・大小文字畳み込みを統一する。
  - 利用者の想定 ICU ロケールと DB のテキスト検索言語設定を整合させる。
  - 関連度スコアが同点の文書間で決定論的な第2ソートキーを定義する。
- **検索・比較・表示への影響**: ロケールや正規化の不一致はアクセント／大小文字差異の検索漏れや、同点ランキング表示の揺らぎを生む。
- **移行・設定変更前の検証手順**: 検証環境でアクセント付き文字・CJK・大小文字混在・記号差異を含む多言語検索テストを確認する。
- **文書欠落・順位ズレ時の切り分け**: 関連文書が漏れる／順位が不自然な場合は、適用ロケール／照合順序、正規化一致、同点ソートキーを確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Verify whether full-text or similarity predicates run locally in PostgreSQL or push down to a remote ODBC engine with different tokenization.
  - Confirm text columns fetched from remote sources preserve clean UTF-8 encoding before local indexing or scoring.
  - Avoid assuming remote ORDER BY or ranking scores match PostgreSQL text-search ranking semantics.
- **Search, Comparison & Display Impact**: Remote engine dialect differences alter match counts and relevance ordering unexpectedly across foreign tables.
- **Pre-Change Verification**: Execute staging foreign-table search queries against representative multilingual phrases and compare matches directly with the remote source.
- **Troubleshooting Missing Docs / Ranking Issues**: If expected remote rows are missing or out of order, inspect pushdown behavior, encoding conversion, and local vs remote language rules.

#### JA
- **全文検索・類似検索の確認観点**:
  - 全文検索・類似度条件が PostgreSQL ローカル評価か、語分割規則が異なるリモート ODBC 側プッシュダウンか確認する。
  - リモートから取得する文字列列がローカル索引・スコア計算前に UTF-8 を正しく維持しているか確認する。
  - リモート側の ORDER BY やスコア意味論が PostgreSQL 全文検索と一致するとは仮定しない。
- **検索・比較・表示への影響**: リモートエンジン方言の差は、外部テーブル検索におけるヒット件数や関連度順位の不整合を招く。
- **移行・設定変更前の検証手順**: 検証用外部テーブルで代表的な多言語フレーズ検索を実行し、リモート直接参照結果と比較する。
- **文書欠落・順位ズレ時の切り分け**: 期待行の欠落や順位ズレが出た場合は、プッシュダウン有無、文字コード変換、ローカル／リモート言語規則を確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Clarify which GraphQL filters expose exact matching vs substring or full-text/similarity search backed by SQL functions.
  - Keep input normalization (whitespace trimming, casing) consistent between API search parameters and indexed columns.
  - Define deterministic tie-break ordering (for example rank plus primary key) for paginated GraphQL search results.
- **Search, Comparison & Display Impact**: Missing tie-break keys cause duplicated or skipped items across cursor-paginated search screens.
- **Pre-Change Verification**: Run staging GraphQL search queries with multi-word phrases, special characters, mixed case, and paginated boundary pages.
- **Troubleshooting Missing Docs / Ranking Issues**: If API search results omit expected items or repeat rows across pages, compare API arguments against raw SQL ranking and pagination keys.

#### JA
- **全文検索・類似検索の確認観点**:
  - GraphQL フィルタが完全一致・部分一致・SQL 関数裏付けの全文／類似検索のどれを提供するか明示する。
  - API 検索引数と索引列の間で空白トリムや大小文字などの正規化を統一する。
  - ページング付き GraphQL 検索結果には決定論的な同点ソートキー（スコア＋主キー等）を設定する。
- **検索・比較・表示への影響**: 同点ソートキー欠落はカーソルページング画面での行重複やスキップを引き起こす。
- **移行・設定変更前の検証手順**: 検証環境で複数語句・特殊文字・大小文字混在・境界ページを含む GraphQL 検索クエリを確認する。
- **文書欠落・順位ズレ時の切り分け**: API 検索で取りこぼしやページ間重複が出た場合は、API 引数と下位 SQL のランキング／ページングキーを比較する。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Treat hashid tokens strictly as exact-match opaque identifiers—never apply full-text tokenization or fuzzy similarity matching to them.
  - Keep lookup indexes case-sensitive to avoid colliding distinct encoded tokens on PG18.
  - Perform full-text or similarity searches on source text columns first, then expose hashids in returned results.
- **Search, Comparison & Display Impact**: Applying fuzzy matching or case-insensitive searches to hashid tokens returns wrong records or misses exact IDs.
- **Pre-Change Verification**: Confirm staging lookup queries match hashids via exact case-sensitive equality while text search targets dedicated content columns.
- **Troubleshooting Missing Docs / Ranking Issues**: If hashid lookups return wrong or empty rows, verify exact case-sensitive equality, trim whitespace, and confirm salt parity.

#### JA
- **全文検索・類似検索の確認観点**:
  - hashid トークンは完全一致専用の不透明識別子として扱い、全文検索トークナイズやあいまい類似検索を適用しない。
  - PG18 上で別トークン同士が衝突しないよう検索インデックスを大小文字区別設定にする。
  - 全文／類似検索は本文列に対して実行し、返却結果として hashid を付与する。
- **検索・比較・表示への影響**: hashid トークンへのあいまい検索や大小文字無視比較は、誤レコード取得や検索漏れの原因になる。
- **移行・設定変更前の検証手順**: 検証環境で hashid 検索が大小文字区別の完全一致であり、本文検索列と分離されていることを確認する。
- **文書欠落・順位ズレ時の切り分け**: hashid 検索が誤行／0件になった場合は、大小文字区別の完全一致・前後空白除去・ソルト一致を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Use the same text-search configuration and custom dictionary for both document indexing (tsvector) and query parsing (tsquery).
  - Verify Chinese word segmentation, stopword lists, and mixed Chinese/ASCII terms on domain-specific phrases.
  - Define deterministic ranking and secondary sort keys so tied relevance scores display consistently.
- **Search, Comparison & Display Impact**: Mismatched index vs query dictionaries split domain terms differently, dropping valid hits and distorting relevance ranking.
- **Pre-Change Verification**: Inspect parsed tokens and ranked search results on staging domain phrases before updating dictionaries or text-search configs.
- **Troubleshooting Missing Docs / Ranking Issues**: If expected Chinese documents are missing or misranked, compare index tsvector tokens with query tsquery tokens and verify custom dictionary loading.

#### JA
- **全文検索・類似検索の確認観点**:
  - 文書索引化（tsvector）と検索クエリ解析（tsquery）で同一のテキスト検索設定およびカスタム辞書を使用する。
  - 業務固有名詞・ストップワード・中国語／ASCII 混在語の分かち書き結果を確認する。
  - 関連度スコア同点時の表示揺れを防ぐため、決定論的な第2ソートキーを設定する。
- **検索・比較・表示への影響**: 索引時と検索時の辞書不一致は語句の分割ズレを生み、ヒット漏れや関連度順位の崩れを招く。
- **移行・設定変更前の検証手順**: 辞書や検索設定の更新前に、検証用業務フレーズで解析トークンとランキング順位を確認する。
- **文書欠落・順位ズレ時の切り分け**: 期待する中国語文書が漏れる／順位が違う場合は、索引 tsvector とクエリ tsquery のトークン比較および辞書読み込みを確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Validate searchable text attributes inside JSON payloads (required fields, types, max/min lengths) before indexing them for search.
  - Distinguish missing JSON keys and null values from meaningful empty/text values in search-indexed schemas.
  - Keep schema constraints aligned with downstream full-text or similarity extraction paths.
- **Search, Comparison & Display Impact**: Invalid JSON shapes or unexpected types prevent text extraction pipelines from indexing documents cleanly.
- **Pre-Change Verification**: Test staging JSON payloads with valid, missing-field, null, and wrong-type text properties before enabling search-indexing jobs.
- **Troubleshooting Missing Docs / Ranking Issues**: If documents fail to appear in search indexes, check whether schema validation rejected payloads or extraction paths missed renamed keys.

#### JA
- **全文検索・類似検索の確認観点**:
  - 検索索引へ投入する前に、JSON ペイロード内の検索対象項目（必須・型・長さ）をスキーマ検証する。
  - 検索索引向けスキーマで、キー欠落・JSON null・有効文字列を明確に区別する。
  - スキーマ制約と後段の全文／類似検索用抽出パスを整合させる。
- **検索・比較・表示への影響**: 不正な JSON 構造や型違いは、検索インデックスへのテキスト抽出パイプライン停止や取りこぼしを招く。
- **移行・設定変更前の検証手順**: 検索索引ジョブ有効化前に、正常・欠落・null・型違いを含む検証 JSON ペイロードを確認する。
- **文書欠落・順位ズレ時の切り分け**: 文書が検索索引に反映されない場合は、スキーマ検証による拒否有無と抽出パスのキー名不一致を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Keep Parquet exports focused on source document text and metadata rather than assuming PostgreSQL tsvector/ranking indexes transfer directly.
  - Verify UTF-8 integrity and consistent normalization across round-tripped documents before rebuilding search indexes on PG18.
  - Ensure exported document IDs align cleanly so search results map back to canonical records.
- **Search, Comparison & Display Impact**: Text normalization drift during Parquet transfer changes tokenization and similarity scoring after re-import.
- **Pre-Change Verification**: Round-trip staging document text through Parquet, rebuild sample search indexes, and verify expected hits and ordering match source data.
- **Troubleshooting Missing Docs / Ranking Issues**: If search hits differ after Parquet re-import, compare raw document text encoding/whitespace before and after transfer.

#### JA
- **全文検索・類似検索の確認観点**:
  - PostgreSQL の tsvector や検索索引がそのまま移送されるとは仮定せず、Parquet は元本文とメタデータ保持に使う。
  - PG18 での再取り込み後に検索索引を再構築する前に、UTF-8 整合と正規化一致を確認する。
  - 検索結果から正本レコードへ戻せるよう文書 ID の対応を維持する。
- **検索・比較・表示への影響**: Parquet 転送中の正規化・文字コード変化は、再取り込み後のトークナイズや類似度スコアを変化させる。
- **移行・設定変更前の検証手順**: 検証用文書を Parquet 往復させてサンプル索引を再構築し、元データと検索ヒット・順位が一致するか確認する。
- **文書欠落・順位ズレ時の切り分け**: 再取り込み後に検索結果が変わった場合は、転送前後の本文文字コード・空白・改行を比較する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Select the similarity metric (and matching threshold GUC) deliberately for your domain text characteristics.
  - Keep runtime threshold overrides strictly transaction-local (SET LOCAL) under pooled connections.
  - Normalize whitespace, casing, and Unicode forms consistently before comparing candidate strings.
- **Search, Comparison & Display Impact**: Inappropriate thresholds either miss true matches or flood top results with noisy false positives; leaked session GUCs shift results randomly.
- **Pre-Change Verification**: Evaluate curated positive, near-match, and negative staging pairs to observe score separation and ranking behavior before setting thresholds.
- **Troubleshooting Missing Docs / Ranking Issues**: If expected matches drop out or rankings shift unexpectedly, inspect active threshold GUCs, raw similarity scores, and input normalization.

#### JA
- **全文検索・類似検索の確認観点**:
  - 対象データの性質に応じて、採用する類似度指標およびしきい値 GUC を意図的に選定する。
  - プール接続下では、実行時のしきい値上書きを必ずトランザクションローカル（SET LOCAL）に限定する。
  - 候補文字列の比較前に、空白・大小文字・Unicode 正規化を一貫して適用する。
- **検索・比較・表示への影響**: 不適切なしきい値は一致漏れやノイズ増大を招き、セッション GUC 漏れはリクエストごとに結果を揺らがせる。
- **移行・設定変更前の検証手順**: しきい値決定前に、検証用の正解・近似・無関係ペアでスコア分布と順位付けを確認する。
- **文書欠落・順位ズレ時の切り分け**: 期待候補の脱落や順位変動が起きた場合は、適用中のしきい値 GUC、生スコア、入力正規化を確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Use kcache resource metrics to observe CPU/I/O footprint of full-text and similarity search workloads—not to alter search ranking.
  - Compare resource profiles before and after dictionary, index, or threshold adjustments in staging.
  - Sanitize query strings captured in statistics before sharing search-tuning findings.
- **Search, Comparison & Display Impact**: Unindexed full-text or overly broad similarity scans elevate CPU/I/O usage and degrade concurrent query responsiveness.
- **Pre-Change Verification**: Collect a staging baseline of representative search queries using kcache before modifying text-search configs or similarity thresholds.
- **Troubleshooting Missing Docs / Ranking Issues**: If search latency spikes without ranking errors, check kcache CPU/I/O deltas to distinguish resource contention from query logic.

#### JA
- **全文検索・類似検索の確認観点**:
  - kcache 指標は全文／類似検索ワークロードの CPU・I/O 負荷観測に用い、検索順位ロジック自体には使わない。
  - 検証環境での辞書・インデックス・しきい値変更前後でリソース傾向を比較する。
  - チューニング知見を共有する前に、捕捉されたクエリ文字列をサニタイズする。
- **検索・比較・表示への影響**: インデックス未活用の全文検索や広すぎる類似スキャンは CPU／I/O 負荷を押し上げ、同時検索応答を悪化させる。
- **移行・設定変更前の検証手順**: テキスト検索設定や類似度しきい値の変更前に、検証環境で代表検索クエリの kcache ベースラインを確認する。
- **文書欠落・順位ズレ時の切り分け**: 順位は正しいのに検索が遅くなった場合は、kcache の CPU／I/O 差分を見て負荷競合とロジック問題を切り分ける。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Track PG18 snapshot diagnostics over time to spot regressions after full-text index or search-configuration updates.
  - Keep diagnostic repository log searches scoped to authorized operations staff.
  - Verify multi-line search SQL snippets remain readable inside diagnostic reports.
- **Search, Comparison & Display Impact**: Diagnostic visibility helps distinguish slow search regressions from unrelated database background activity.
- **Pre-Change Verification**: Capture before/after staging snapshots when introducing new text-search or vector/similarity indexes.
- **Troubleshooting Missing Docs / Ranking Issues**: If search degradation appears after deployment, compare snapshot intervals for lock waits, I/O shifts, or unexpected query plans.

#### JA
- **全文検索・類似検索の確認観点**:
  - 全文検索インデックスや検索設定更新後の変化を追うため、PG18 スナップショット診断を時系列で比較する。
  - リポジトリ内のログ検索権限は認可された運用担当者に限定する。
  - 診断レポート内で複数行の検索 SQL 抜粋が読める状態を保つ。
- **検索・比較・表示への影響**: 診断履歴により、検索クエリ劣化と他バックグラウンド負荷を切り分けやすくなる。
- **移行・設定変更前の検証手順**: 新規テキスト検索や類似検索インデックス導入時に、検証環境で変更前後のスナップショットを比較する。
- **文書欠落・順位ズレ時の切り分け**: 展開後に検索性能が劣化した場合は、スナップショット区間でロック待ち・I/O 変動・実行計画変化を確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Use the exact same tokenizer configuration for both document ingestion and search-query tokenization.
  - Verify language handling, punctuation stripping, and Unicode normalization rules on multilingual samples.
  - Preserve deterministic token ordering whenever downstream phrase or positional search depends on it.
- **Search, Comparison & Display Impact**: Configuration drift between indexing and query tokenization silently breaks term matches and lowers search recall.
- **Pre-Change Verification**: Tokenize representative staging documents and queries together before deploying tokenizer config updates.
- **Troubleshooting Missing Docs / Ranking Issues**: If queries miss indexed documents, compare document tokens vs query tokens side-by-side and confirm config parity.

#### JA
- **全文検索・類似検索の確認観点**:
  - 文書投入時と検索クエリ時で、完全に同一のトークナイザ設定を使用する。
  - 多言語サンプルで言語処理・記号除去・Unicode 正規化ルールを確認する。
  - フレーズ／位置検索が前提となる場合はトークン順序の決定論性を維持する。
- **検索・比較・表示への影響**: 投入時と検索時の設定ドリフトは、語句一致の破損や検索再現率低下を静かに引き起こす。
- **移行・設定変更前の検証手順**: トークナイザ設定更新前に、検証環境で代表文書と検索クエリの双方をトークナイズ確認する。
- **文書欠落・順位ズレ時の切り分け**: 索引済み文書が検索に出ない場合は、文書トークンとクエリトークンを並べて比較し設定一致を確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Use UUIDv7 as a deterministic secondary tie-break key (after relevance score) when ranking search results.
  - Keep UUIDv7 lookups exact on native uuid columns—never run fuzzy similarity or full-text matching against UUIDs.
  - Confirm time-based UUIDv7 ordering aligns with newest-first display expectations when scores tie.
- **Search, Comparison & Display Impact**: Pairing relevance rank with UUIDv7 prevents pagination jitter and ensures newest-first consistency on equal scores.
- **Pre-Change Verification**: Test staging search queries containing tied relevance scores to verify stable pagination order using UUIDv7.
- **Troubleshooting Missing Docs / Ranking Issues**: If search pages reorder or repeat rows, check whether a deterministic tie-break key (such as UUIDv7) is included in ORDER BY.

#### JA
- **全文検索・類似検索の確認観点**:
  - 検索結果の関連度スコアが同点の際の決定論的な第2ソートキーとして UUIDv7 を活用する。
  - UUIDv7 検索はネイティブ uuid 型の完全一致で行い、全文／あいまい類似検索をかけない。
  - スコア同点時の新着順表示期待と UUIDv7 の時刻順が合致しているか確認する。
- **検索・比較・表示への影響**: 関連度順位＋UUIDv7 の組み合わせにより、ページング時の揺れや同点行の重複を防げる。
- **移行・設定変更前の検証手順**: 検証環境で同点スコアが発生する検索クエリを実行し、UUIDv7 による安定したページング順を確認する。
- **文書欠落・順位ズレ時の切り分け**: ページ間で順位変動や行重複が出た場合は、ORDER BY に決定論的タイブレーク（UUIDv7 等）が入っているか確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Verify whether text searches execute via PostgreSQL local indexing/scoring or pushed-down SQLite LIKE/FTS predicates.
  - Confirm UTF-8 encoding and whitespace handling on SQLite source text before local tokenization or similarity checks.
  - Avoid assuming remote SQLite matching or ranking matches PostgreSQL text-search semantics.
- **Search, Comparison & Display Impact**: SQLite case-insensitivity defaults for ASCII and missing local FTS indexes produce divergent hits and ordering.
- **Pre-Change Verification**: Compare staging foreign-table search hits and ranking against direct SQLite queries on multilingual and mixed-case samples.
- **Troubleshooting Missing Docs / Ranking Issues**: If matches differ from SQLite directly, check pushdown behavior, case-sensitivity rules, and local vs remote tokenization.

#### JA
- **全文検索・類似検索の確認観点**:
  - 文字列検索が PostgreSQL ローカル索引／評価か、SQLite 側の LIKE／FTS プッシュダウンか確認する。
  - ローカルでのトークナイズや類似計算前に、SQLite 元データの UTF-8 整合と空白扱いを確認する。
  - SQLite 側の一致／順位意味論が PostgreSQL 全文検索と同一とは仮定しない。
- **検索・比較・表示への影響**: SQLite の ASCII 大小文字無視既定や索引差は、ヒット件数や並び順の食い違いを生む。
- **移行・設定変更前の検証手順**: 多言語・大小文字混在サンプルで、検証用外部テーブル検索と SQLite 直接参照の結果を比較する。
- **文書欠落・順位ズレ時の切り分け**: SQLite 直接結果と異なる場合は、プッシュダウン有無、大小文字規則、ローカル／リモート分割差を確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Keep embedding models and text preprocessing identical between indexed documents and search queries.
  - Verify approximate nearest-neighbor recall against exact search on a bounded sample when tuning search parameters.
  - Combine vector similarity with explicit metadata filters and deterministic tie-break ordering cleanly.
- **Search, Comparison & Display Impact**: Embedding model drift invalidates similarity rankings completely; aggressive ANN tuning trades recall for speed.
- **Pre-Change Verification**: Compare top-k approximate results against exact distance search on a staging sample before updating index or query parameters.
- **Troubleshooting Missing Docs / Ranking Issues**: If relevant documents vanish from top-k results, inspect embedding model parity, metadata filters, and query-time search GUCs.

#### JA
- **全文検索・類似検索の確認観点**:
  - 索引化する文書と検索クエリで、埋め込みモデルおよびテキスト前処理を完全に一致させる。
  - 検索パラメータ調整時は、範囲を限定したサンプルで厳密距離検索と近似近傍検索の再現率を比較する。
  - ベクトル類似度と明示的メタデータフィルタ・決定論的タイブレークを適切に組み合わせる。
- **検索・比較・表示への影響**: 埋め込みモデルの不一致は類似順位を完全に崩し、過度な近似高速化は再現率低下を招く。
- **移行・設定変更前の検証手順**: インデックス／検索パラメータ変更前に、検証サンプルで近似 top-k と厳密距離検索を比較確認する。
- **文書欠落・順位ズレ時の切り分け**: 関連文書が top-k から消えた場合は、埋め込みモデル一致、メタデータフィルタ、検索時 GUC 設定を確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Full-Text & Similarity Search Checks**:
  - Use consistent Chinese text-search configuration and custom dictionaries across both indexing and query parsing.
  - Verify parser option GUCs are scoped with SET LOCAL under pooled connections.
  - Add deterministic secondary ordering so tied Chinese full-text ranks render stably.
- **Search, Comparison & Display Impact**: Dictionary mismatches or leaked parser GUCs split Chinese queries differently, lowering recall and shifting rankings.
- **Pre-Change Verification**: Test staging Chinese phrases, mixed-language queries, and dictionary updates by inspecting parsed tokens and ranked hits.
- **Troubleshooting Missing Docs / Ranking Issues**: If expected Chinese documents are missing or misranked, compare index vs query tokens, check dictionary encoding/loading, and verify parser GUCs.

#### JA
- **全文検索・類似検索の確認観点**:
  - 索引化とクエリ解析の双方で、同一の中国語テキスト検索設定とカスタム辞書を使用する。
  - プール接続下ではパーサー設定 GUC を SET LOCAL に限定する。
  - 関連度スコア同点時の表示安定のため、決定論的な第2ソートキーを設定する。
- **検索・比較・表示への影響**: 辞書不一致やパーサー GUC 漏れは中国語クエリの分割ズレを招き、再現率低下や順位変動を起こす。
- **移行・設定変更前の検証手順**: 検証環境で中国語フレーズ・多言語混在クエリ・辞書更新の解析トークンとランキング結果を確認する。
- **文書欠落・順位ズレ時の切り分け**: 期待文書が漏れる／順位が違う場合は、索引／クエリ双方のトークン比較、辞書文字コード・読み込み、パーサー GUC を確認する。

