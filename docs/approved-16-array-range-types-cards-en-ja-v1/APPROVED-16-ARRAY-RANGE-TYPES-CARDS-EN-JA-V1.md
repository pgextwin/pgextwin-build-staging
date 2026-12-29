# Approved 16 Array & Range Types Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: Array & Range Types Confirmation Cards / 配列・範囲型確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2041`): `0` overlapping PRs (direct implementation)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Array & Range Type Checks**:
  - Use explicit array deduplication or unnest filtering when feeding array elements into HLL sketches so NULL elements are handled intentionally.
  - Specify inclusive vs exclusive bounds ([) vs []) when rolling up HLL sketches over time or numeric range buckets.
  - Confirm empty arrays ('{}') and empty ranges do not trigger unintended sketch entries or join amplification.
- **Search, Comparison & Display Impact**: Unfiltered unnest joins duplicate rows or drop NULLs unexpectedly, and overlapping range buckets double-count HLL union inputs.
- **Pre-Change Verification**: Test staging HLL rollups with duplicate array entries, NULL array elements, empty arrays, and adjacent/overlapping ranges.
- **Troubleshooting Unexpected Counts or Ranges**: If rolled-up counts differ from expectations, check unnest row expansion, range boundary inclusivity ([)/[]), and empty-array/NULL filtering.

#### JA
- **配列・範囲型の確認観点**:
  - 配列要素を HLL スケッチへ投入する際は unnest 後の NULL 除外方針を明示する。
  - 時間・数値の範囲バケットで HLL を集計する際、境界の含む／含まない（[)／[]）を統一する。
  - 空配列（'{}'）や空範囲が不要なスケッチ行や結合増幅を生まないか確認する。
- **検索・比較・表示への影響**: 未制御の unnest は行増幅や NULL 欠落を招き、重複する範囲バケットは HLL union 集計を二重計上させる。
- **移行・設定変更前の検証手順**: 検証環境で重複要素・NULL 要素・空配列・隣接／重複範囲を含む HLL 集計結果を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 集計件数が想定とずれた場合は、unnest による行数展開、範囲境界の開閉指定、空配列／NULL フィルタを確認する。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Array & Range Type Checks**:
  - Specify explicit element ordering when aggregating text arrays under PG18 ICU collations so display order stays deterministic.
  - Distinguish NULL array columns, empty arrays ('{}'), and arrays containing NULL or empty-string elements.
  - Verify range or prefix bounds on ICU-collated text match intended inclusive/exclusive boundaries.
- **Search, Comparison & Display Impact**: Unordered array_agg results fluctuate across plans, and mixing empty arrays with NULL affects equality and UI rendering.
- **Pre-Change Verification**: Run staging array_agg, unnest, and text-range boundary checks under the target ICU collation on multilingual elements.
- **Troubleshooting Unexpected Counts or Ranges**: If array element ordering or range membership looks wrong, check ORDER BY inside array_agg, NULL vs empty-array storage, and active collation.

#### JA
- **配列・範囲型の確認観点**:
  - PG18 ICU 照合順序下で文字列配列を集約する際は、表示順を安定させるため ORDER BY を明示する。
  - 配列列自体の NULL、空配列（'{}'）、NULL／空文字要素を含む配列を明確に区別する。
  - ICU 照合順序を用いた文字列範囲・境界比較の開閉意図を確認する。
- **検索・比較・表示への影響**: 順序指定なしの array_agg は実行計画次第で並びが揺れ、空配列と NULL の混同は等価比較・UI 表示を乱す。
- **移行・設定変更前の検証手順**: 検証環境で多言語要素を含む配列の array_agg・unnest・文字列範囲境界テストを確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 要素順や範囲判定が不自然な場合は、array_agg 内の ORDER BY、NULL／空配列の違い、適用照合順序を確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Array & Range Type Checks**:
  - Verify whether the remote ODBC source natively supports array or range types or exposes delimited strings requiring local parsing.
  - Confirm empty arrays, NULL elements, and unbounded ranges serialize cleanly across foreign-table reads.
  - Evaluate range overlap/containment filters locally if pushdown dialect differs from PostgreSQL.
- **Search, Comparison & Display Impact**: Delimited-string representations lose element ordering/type fidelity and break array containment or range-overlap predicates.
- **Pre-Change Verification**: Test staging foreign-table queries with empty, duplicate, NULL-element, and boundary-range representations against the remote ODBC source.
- **Troubleshooting Unexpected Counts or Ranges**: If array counts or range overlaps disagree with expectations, inspect raw remote text/types, foreign-table column definitions, and pushdown behavior.

#### JA
- **配列・範囲型の確認観点**:
  - リモート ODBC 接続先が配列／範囲型を直接扱うか、区切り文字列で返るためローカル解析が必要か確認する。
  - 空配列・NULL 要素・片側無制限の範囲が外部テーブル経由で破損なく表現されるか確認する。
  - プッシュダウン方言が異なる場合、範囲重なり・包含条件を PostgreSQL ローカルで評価する。
- **検索・比較・表示への影響**: 区切り文字表現は要素順や型精度を失いやすく、配列包含や範囲重複フィルタの誤判定を招く。
- **移行・設定変更前の検証手順**: 検証用外部テーブルで空・重複・NULL 要素・境界範囲パターンをリモート直接参照と比較する。
- **件数・範囲が期待と異なる場合の切り分け**: 要素件数や範囲重なりが期待と違う場合は、リモート生値／型、外部テーブル列定義、プッシュダウン有無を確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Array & Range Type Checks**:
  - Keep GraphQL list fields explicit about nullable list vs nullable elements (for example empty list [] vs null).
  - Document array ordering guarantees and duplicate-element expectations exposed via API responses.
  - Represent PostgreSQL range boundaries clearly (start/end plus inclusivity flags) if exposing range filters through GraphQL.
- **Search, Comparison & Display Impact**: Confusing null lists with empty arrays breaks client iteration logic; ambiguous range boundaries cause off-by-one API results.
- **Pre-Change Verification**: Run staging GraphQL queries and mutations with empty arrays, duplicate elements, NULL items, and range boundary inputs.
- **Troubleshooting Unexpected Counts or Ranges**: If API list counts or range results look off, compare the GraphQL payload against raw SQL array values and range lower/upper inclusivity.

#### JA
- **配列・範囲型の確認観点**:
  - GraphQL リスト項目で、リスト自体の null と要素の null、および空リスト（[]）の区別を明確化する。
  - API 応答で公開する配列の要素順序保証と重複許容方針を文書化する。
  - 範囲フィルタを GraphQL で公開する場合、開始／終了値と境界開閉（含む／含まない）を明示表現する。
- **検索・比較・表示への影響**: null リストと空配列の混同はクライアント側の反復処理エラーを招き、曖昧な範囲境界は1件ズレの原因になる。
- **移行・設定変更前の検証手順**: 検証環境で空配列・重複要素・NULL 要素・範囲境界値を含む GraphQL 参照／更新を実行する。
- **件数・範囲が期待と異なる場合の切り分け**: API の件数や範囲結果が合わない場合は、GraphQL 入出力と SQL の実配列・範囲下限／上限の開閉指定を比較する。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Array & Range Type Checks**:
  - Preserve exact element ordering whenever encoding or decoding multi-ID arrays into hashids on PG18.
  - Define how empty arrays, duplicate IDs, and NULL elements are handled before encoding.
  - Avoid assuming hashid tokens preserve numeric range ordering across ID intervals.
- **Search, Comparison & Display Impact**: Reordering array elements produces a completely different encoded token; range queries over encoded hashid strings do not match integer ranges.
- **Pre-Change Verification**: Test staging array encode/decode round-trips with reordered pairs, duplicates, empty arrays, and NULL elements.
- **Troubleshooting Unexpected Counts or Ranges**: If decoded ID arrays fail to match expectations, inspect element ordering, duplicate handling, and confirm range filtering happens on numeric IDs.

#### JA
- **配列・範囲型の確認観点**:
  - PG18 で複数 ID 配列を hashids へエンコード／デコードする際は、要素順序の完全維持を確認する。
  - エンコード前に空配列・重複 ID・NULL 要素をどう扱うか方針を定める。
  - hashid 文字列の範囲比較が元の数値範囲順序を保持するとは仮定しない。
- **検索・比較・表示への影響**: 配列順序が入れ替わると別トークンが生成され、hashid 文字列に対する範囲検索は数値範囲と一致しない。
- **移行・設定変更前の検証手順**: 検証環境で順序入れ替え・重複・空配列・NULL 要素を含む配列の往復変換を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: デコード結果配列が期待と異なる場合は、要素順・重複処理、および範囲検索を数値 ID 側で行っているか確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Array & Range Type Checks**:
  - Join text arrays (such as tags or aliases) with explicit separators before tokenizing so adjacent elements do not merge into bogus Chinese words.
  - Filter NULL or empty elements before array concatenation for full-text indexing.
  - Specify inclusive/exclusive bounds when combining full-text searches with date or numeric range filters.
- **Search, Comparison & Display Impact**: Concatenating array elements without delimiters creates false merged terms; missing range-bound discipline drops boundary documents.
- **Pre-Change Verification**: Inspect generated tsvectors on staging tag arrays with empty/NULL elements and test boundary-range filtered Chinese searches.
- **Troubleshooting Unexpected Counts or Ranges**: If searches match unintended merged terms or miss boundary rows, check array_to_string delimiters, NULL handling, and range bounds.

#### JA
- **配列・範囲型の確認観点**:
  - タグ等の文字列配列をトークナイズ前に連結する際、隣接要素が結合して誤語句にならないよう区切り文字を明示する。
  - 全文検索索引化前に配列内の NULL や空要素を適切に除外する。
  - 全文検索と日付／数値範囲フィルタを組み合わせる際は境界開閉（含む／含まない）を明示する。
- **検索・比較・表示への影響**: 区切りなしの配列連結は偽の結合語句を生み、曖昧な範囲境界は境界文書の取りこぼしを招く。
- **移行・設定変更前の検証手順**: 空／NULL 要素を含む検証タグ配列の tsvector 内容と、境界範囲フィルタ付き中国語検索結果を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 意図しない結合語にヒットする／境界行が抜ける場合は、array_to_string の区切り文字・NULL 処理・範囲境界を確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Array & Range Type Checks**:
  - Verify JSON Schema array rules (uniqueItems, minItems/maxItems, item types) reflect exact duplicate and empty-array policies.
  - Align numeric/string range bounds (minimum/exclusiveMinimum, maximum/exclusiveMaximum) with database range expectations.
  - Distinguish missing array properties from explicit empty arrays ('[]') and NULL items.
- **Search, Comparison & Display Impact**: Misconfigured exclusive vs inclusive bounds reject valid boundary values or accept out-of-range inputs silently.
- **Pre-Change Verification**: Validate staging JSON payloads covering empty arrays, duplicate items, NULL items, and exact min/max boundary values.
- **Troubleshooting Unexpected Counts or Ranges**: If valid arrays or boundary numbers fail CHECK constraints, inspect uniqueItems, minItems, and exclusive/inclusive bound keywords.

#### JA
- **配列・範囲型の確認観点**:
  - JSON Schema の配列制約（uniqueItems・minItems／maxItems・要素型）が重複・空配列方針と一致しているか確認する。
  - 数値の最小／最大境界（inclusive／exclusive）を DB 側の範囲仕様と揃える。
  - 配列キー欠落と明示的空配列（'[]'）、NULL 要素を明確に区別する。
- **検索・比較・表示への影響**: 開閉境界の設定誤りは正当な境界値の誤拒否や範囲外入力の通過を引き起こす。
- **移行・設定変更前の検証手順**: 空配列・重複要素・NULL 要素・ちょうど境界値を含む検証 JSON で CHECK 制約の合否を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 妥当な配列や境界値が拒否された場合は、uniqueItems・minItems および開閉境界キーワード定義を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Array & Range Type Checks**:
  - Confirm array element order, duplicate elements, empty arrays ('{}'), and NULL elements survive Parquet export and re-import on PG18.
  - Document how PostgreSQL range types (lower/upper values and bounds) are represented when exported to Parquet.
  - Avoid flattening nested arrays ambiguously without preserving row-level provenance.
- **Search, Comparison & Display Impact**: Loss of array ordering or range inclusivity flags corrupts downstream analytical comparisons and round-trip fidelity.
- **Pre-Change Verification**: Round-trip staging rows with nested/empty/NULL-element arrays and bounded/unbounded ranges through Parquet export and re-import.
- **Troubleshooting Unexpected Counts or Ranges**: If re-imported array counts or range bounds shift, inspect Parquet list/struct schemas and source/target column definitions.

#### JA
- **配列・範囲型の確認観点**:
  - PG18 での Parquet 往復入出力で、配列の要素順・重複・空配列（'{}'）・NULL 要素が維持されるか確認する。
  - PostgreSQL の範囲型（下限／上限値および開閉境界）を Parquet へどう表現するか明記する。
  - 行との対応関係を失う曖昧な配列フラット化を避ける。
- **検索・比較・表示への影響**: 配列順序や範囲境界フラグの欠落は、下流分析の比較不整合や往復再現性の崩れを招く。
- **移行・設定変更前の検証手順**: 空・NULL 要素を含む配列および境界／片側無制限範囲を含む検証データで Parquet 往復入出力を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 再取り込み後に件数や範囲境界が変わった場合は、Parquet の list／struct スキーマと入出力列定義を確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Array & Range Type Checks**:
  - When comparing string arrays via unnest or joined text, control duplicate elements and ordering deliberately.
  - Filter empty strings and NULL array elements before computing similarity scores.
  - Define explicit inclusive/exclusive bounds when filtering similarity results by score ranges.
- **Search, Comparison & Display Impact**: Unfiltered duplicate elements skew similarity rankings, and ambiguous score-range bounds flip borderline matches.
- **Pre-Change Verification**: Test staging array-backed similarity queries with duplicates, NULL elements, empty arrays, and near-boundary score thresholds.
- **Troubleshooting Unexpected Counts or Ranges**: If candidate counts jump or borderline pairs flip, inspect unnest expansion, NULL/empty filtering, and score-range inclusivity.

#### JA
- **配列・範囲型の確認観点**:
  - 配列を unnest や連結して類似度比較する際は、重複要素と順序を意識的に制御する。
  - スコア計算前に空文字や NULL 配列要素を除外する。
  - スコア範囲で絞り込む際は境界の含む／含まない（>=／> 等）を明示する。
- **検索・比較・表示への影響**: 未制御の重複要素はランキングを歪め、曖昧なスコア範囲境界は境界候補の合否反転を招く。
- **移行・設定変更前の検証手順**: 検証環境で重複・NULL 要素・空配列・しきい値境界スコアを含む配列類似度クエリを確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 候補件数の急変や境界反転が起きた場合は、unnest 展開・NULL／空要素除外・スコア範囲境界を確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Array & Range Type Checks**:
  - Use consistent non-overlapping time-range windows ([start, end)) when aggregating scraped kcache metrics.
  - Ensure alert summaries handling arrays of top queries preserve deterministic ordering.
  - Handle empty query sets or zero-row time ranges cleanly without misleading spikes.
- **Search, Comparison & Display Impact**: Inclusive-on-both-ends ([start, end]) windows double-count boundary metric samples across consecutive reporting periods.
- **Pre-Change Verification**: Verify staging metric rollups across adjacent time-range buckets to confirm boundary samples are counted exactly once.
- **Troubleshooting Unexpected Counts or Ranges**: If rolled-up totals exceed raw samples, inspect range boundary inclusivity and duplicate-sample ingestion.

#### JA
- **配列・範囲型の確認観点**:
  - kcache 指標を期間集計する際は、重複しない半開区間（[開始, 終了)）の時間範囲を統一する。
  - 上位クエリ配列を扱うアラートサマリで決定論的な並び順を維持する。
  - 0件の時間範囲や空クエリ配列で誤ったスパイク表示を出さないようにする。
- **検索・比較・表示への影響**: 両端含む閉区間（[開始, 終了]）を使うと連続期間間で境界サンプルが二重計上される。
- **移行・設定変更前の検証手順**: 検証環境で隣接する時間範囲バケットの集計を確認し、境界サンプルが1回だけ計上されることを検証する。
- **件数・範囲が期待と異なる場合の切り分け**: 集計合計が生サンプルを上回る場合は、範囲境界の開閉指定と重複取り込み有無を確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Array & Range Type Checks**:
  - Define snapshot reporting ranges on PG18 using consistent half-open intervals so adjacent reports do not overlap.
  - Handle empty snapshot ranges (no activity or missing snapshot) explicitly in operational summaries.
  - Verify multi-value list fields in custom reports keep deterministic element ordering.
- **Search, Comparison & Display Impact**: Overlapping snapshot ranges double-count event totals and obscure trend comparisons across reporting cycles.
- **Pre-Change Verification**: Inspect two consecutive staging report windows to confirm boundary snapshots appear in only one interval.
- **Troubleshooting Unexpected Counts or Ranges**: If diagnostic event counts look duplicated or missing, check snapshot range bounds and interval gap continuity.

#### JA
- **配列・範囲型の確認観点**:
  - PG18 のスナップショット集計範囲を半開区間で統一し、隣接レポートの重複を防ぐ。
  - 活動なし／欠落による空のスナップショット範囲を運用サマリで明示的に扱う。
  - カスタムレポートの複数値リスト項目で決定論的な要素順を保つ。
- **検索・比較・表示への影響**: 重複したスナップショット範囲はイベント合計の二重計上や周期比較の歪みを招く。
- **移行・設定変更前の検証手順**: 検証環境で連続する2期間レポートを確認し、境界スナップショットが片方のみに含まれることを検証する。
- **件数・範囲が期待と異なる場合の切り分け**: 診断件数が重複／欠落して見える場合は、スナップショット範囲境界と区間連続性を確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Array & Range Type Checks**:
  - Preserve exact ordering and legitimate duplicate tokens in output token arrays where sequence matters.
  - Distinguish empty token arrays ('{}') from SQL NULL (unprocessed document).
  - Avoid collapsing token arrays with DISTINCT unless bag-of-words semantics are explicitly intended.
- **Search, Comparison & Display Impact**: Deduplicating or reordering token arrays breaks phrase/sequence matching and alters downstream retrieval behavior.
- **Pre-Change Verification**: Compare staging token arrays on repeated-word sentences, empty strings, and NULL inputs before building downstream indexes.
- **Troubleshooting Unexpected Counts or Ranges**: If sequence matching fails or counts shrink unexpectedly, check for accidental array deduplication, sorting, or NULL/empty confusion.

#### JA
- **配列・範囲型の確認観点**:
  - 語順が意味を持つ処理では、出力トークン配列の要素順序と正当な重複トークンを保持する。
  - 空のトークン配列（'{}'）と SQL NULL（未処理文書）を明確に区別する。
  - bag-of-words 意図がない限り、DISTINCT 等でトークン配列を安易に重複排除しない。
- **検索・比較・表示への影響**: トークン配列の並べ替えや重複排除はフレーズ・順序検索を破壊し、後段検索挙動を変える。
- **移行・設定変更前の検証手順**: 後段インデックス作成前に、重複語を含む文・空文字・NULL 入力でのトークン配列出力を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 順序一致が効かない／要素数が減った場合は、意図しない重複排除・ソート・NULL／空配列混同を確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Array & Range Type Checks**:
  - Avoid passing duplicates or NULL elements inside UUID lookup arrays unless explicitly handled by downstream joins.
  - Use half-open timestamp ranges ([start, end)) alongside UUIDv7 keys when querying time-bounded batches.
  - Remember UUIDv7 ranges derived from millisecond timestamps can share boundary values across concurrent inserts.
- **Search, Comparison & Display Impact**: Inclusive range endpoints risk double-reading boundary UUIDv7 records across consecutive batch pulls.
- **Pre-Change Verification**: Test staging batch lookups using uuid arrays containing duplicates/NULLs and adjacent half-open time ranges.
- **Troubleshooting Unexpected Counts or Ranges**: If batch pulls miss or repeat rows at boundaries, inspect range inclusivity, array deduplication, and NULL elements.

#### JA
- **配列・範囲型の確認観点**:
  - UUID 検索配列に重複や NULL 要素を含める場合は、後段結合での挙動を明確に制御する。
  - UUIDv7 キーと併用する期間バッチ抽出では半開区間（[開始, 終了)）を採用する。
  - ミリ秒精度の同時生成 UUIDv7 は境界時刻を共有しうる前提で範囲を設計する。
- **検索・比較・表示への影響**: 両端含む範囲指定は、連続バッチ間で境界 UUIDv7 レコードを二重取得する恐れがある。
- **移行・設定変更前の検証手順**: 検証環境で重複／NULL を含む uuid 配列検索および隣接半開区間のバッチ抽出を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 境界での行欠落・重複取得が出た場合は、範囲境界の開閉指定、配列重複排除、NULL 要素有無を確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Array & Range Type Checks**:
  - Account for SQLite lacking native PostgreSQL array/range column types when designing PG18 foreign-table mappings.
  - Validate local parsing of delimited strings or JSON arrays for empty values, duplicates, and NULL elements.
  - Check range BETWEEN/comparison inclusivity carefully across local vs pushed-down predicates.
- **Search, Comparison & Display Impact**: Ad-hoc delimited strings mis-split values containing delimiters and break accurate array membership or range filtering.
- **Pre-Change Verification**: Test staging foreign-table queries with boundary ranges, empty strings, and multi-value text fields against direct SQLite rows.
- **Troubleshooting Unexpected Counts or Ranges**: If counts or range matches differ from SQLite directly, check delimiter splitting, NULL/empty handling, and pushdown range bounds.

#### JA
- **配列・範囲型の確認観点**:
  - SQLite 側にネイティブな PostgreSQL 配列／範囲型がない点を前提に、PG18 外部テーブルを設計する。
  - 区切り文字列や JSON 配列をローカル解析する場合の空値・重複・NULL 要素の扱いを検証する。
  - BETWEEN や範囲比較の境界開閉がローカル評価・プッシュダウン双方で一致するか確認する。
- **検索・比較・表示への影響**: 区切り文字を値に含むデータの誤分割は、配列一致や範囲抽出の件数ズレを引き起こす。
- **移行・設定変更前の検証手順**: 検証用外部テーブルで境界範囲・空値・複数値テキスト項目を SQLite 直接結果と比較する。
- **件数・範囲が期待と異なる場合の切り分け**: SQLite 直接結果と件数が合わない場合は、区切り分割、NULL／空値扱い、プッシュダウン範囲境界を確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Array & Range Type Checks**:
  - Keep tag/category metadata arrays free of unintended NULLs or duplicate entries if used in overlap/containment hybrid filters.
  - Use explicit inclusive/exclusive bounds when filtering vector searches by numeric or timestamp ranges.
  - Preserve exact vector dimension ordering—never reorder or truncate embedding arrays.
- **Search, Comparison & Display Impact**: Reordered embedding arrays corrupt similarity search completely; sloppy array/range metadata filters drop valid candidate vectors.
- **Pre-Change Verification**: Run staging hybrid vector searches combining array overlap/containment and range-bound metadata filters on boundary cases.
- **Troubleshooting Unexpected Counts or Ranges**: If hybrid recall drops unexpectedly, verify embedding dimension order, metadata array contents, and range boundary inclusivity.

#### JA
- **配列・範囲型の確認観点**:
  - ハイブリッド検索の重複／包含フィルタで使うメタデータタグ配列に、意図しない NULL や重複を混ぜない。
  - 数値・日時範囲でベクトル検索を絞り込む際は境界開閉を明示する。
  - 埋め込みベクトル配列の次元順序は厳密に維持し、並べ替えや切り詰めを行わない。
- **検索・比較・表示への影響**: 埋め込み配列の順序崩れは類似検索を完全に破壊し、曖昧な配列／範囲フィルタは有効候補を除外する。
- **移行・設定変更前の検証手順**: 検証環境で配列重複／包含＋範囲境界メタデータ条件を組み合わせたハイブリッドベクトル検索を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 再現率が低下した場合は、ベクトル次元順序、メタデータ配列内容、範囲境界の開閉指定を確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Array & Range Type Checks**:
  - Join Chinese tag/keyword arrays with explicit delimiters before parsing so adjacent terms do not merge.
  - Filter empty or NULL array elements prior to building full-text search vectors.
  - Specify clear inclusive/exclusive bounds when combining zhparser searches with date or numeric ranges.
- **Search, Comparison & Display Impact**: Unseparated array concatenation creates spurious merged tokens; unclear range bounds miss documents right on the boundary.
- **Pre-Change Verification**: Check parsed output on staging Chinese tag arrays with empty/NULL elements and test boundary-range filtered keyword searches.
- **Troubleshooting Unexpected Counts or Ranges**: If searches hit merged nonsense terms or miss boundary documents, inspect array_to_string delimiters, NULL filters, and range bounds.

#### JA
- **配列・範囲型の確認観点**:
  - 中国語タグ／キーワード配列をパース前に連結する際は、隣接語句結合を防ぐ区切り文字を明示する。
  - 全文検索ベクトル構築前に、配列内の空要素や NULL 要素を除外する。
  - zhparser 検索と日付・数値範囲フィルタを組み合わせる際は境界開閉を明確化する。
- **検索・比較・表示への影響**: 区切りなしの配列連結は偽の結合トークンを生み、曖昧な範囲境界は境界上の文書を取りこぼす。
- **移行・設定変更前の検証手順**: 空／NULL 要素を含む検証用中国語タグ配列のパース結果と、境界範囲フィルタ付き検索を確認する。
- **件数・範囲が期待と異なる場合の切り分け**: 誤結合語にヒットする／境界文書が抜ける場合は、array_to_string 区切り文字・NULL フィルタ・範囲境界を確認する。

