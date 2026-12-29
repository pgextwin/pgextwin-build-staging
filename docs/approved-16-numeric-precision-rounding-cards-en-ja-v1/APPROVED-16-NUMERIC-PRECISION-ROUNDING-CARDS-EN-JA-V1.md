# Approved 16 Numeric Precision & Rounding Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: Numeric Precision & Rounding Confirmation Cards / 数値精度・丸め確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2036`): `0` thematic overlapping PRs (direct implementation; `#1965` matched `round 3` substring only)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Remember HLL cardinality returns probabilistic floating-point estimates rather than exact integer counts.
  - Verify rounding rules (round, floor, ceil) applied when presenting estimated counts as whole numbers in reports.
  - Ensure numeric IDs cast to text or bigint before hashing do not lose precision or emit scientific notation.
- **Aggregation, Comparison & Display Impact**: Approximate cardinality naturally fluctuates around exact counts; inconsistent float-to-text formatting or rounding causes apparent mismatches between dashboards and SQL checks.
- **Pre-Change Verification**: Compare raw HLL estimate outputs, rounded display values, and exact DISTINCT counts on a bounded staging sample before changing reporting queries.
- **Troubleshooting Calculation Discrepancies**: If counts appear unexpectedly skewed or inconsistent, separate normal probabilistic estimation error from casting/rounding discrepancies in downstream BI layers.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - HLL のカーディナリティ結果は厳密整数ではなく確率的な浮動小数点推定値であることを前提とする。
  - レポートで整数表示する際の丸め規則（四捨五入・切り捨て・切り上げ）を明確化する。
  - 数値 ID をハッシュ前に text／bigint へ変換する際、指数表記や精度落ちが起きないか確認する。
- **集計・比較・表示への影響**: 近似推定値は厳密件数から揺らぐのが正常であり、浮動小数点から文字列への整形・丸め不一致はダッシュボードと SQL 検証の見かけ上のズレを生む。
- **移行・設定変更前の検証手順**: レポート変更前に、範囲を限定した検証サンプルで生推定値・丸め表示値・厳密 DISTINCT 件数を比較確認する。
- **計算差異発生時の切り分け**: 件数が想定外にずれた場合は、通常の確率推定誤差なのか、下流 BI 層での型変換・丸め差異なのかを切り分ける。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Keep canonical numeric calculations in PostgreSQL numeric/integer types rather than formatting numbers via locale strings first.
  - Verify locale-specific decimal separators and rounding symbols only at the final presentation layer.
  - Confirm numeric-looking text columns sorted with ICU collations follow intended lexicographic vs numeric ordering.
- **Aggregation, Comparison & Display Impact**: Sorting numeric strings lexically places '10' before '2', while premature locale formatting introduces commas or decimal symbols that break casting and aggregation.
- **Pre-Change Verification**: Run staging checks on numeric values with fractional digits, negatives, and large magnitudes under target ICU locales before changing formatting queries.
- **Troubleshooting Calculation Discrepancies**: If sums or sort orders look wrong, check whether columns store formatted text instead of numeric types, inspect locale decimal separators, and verify rounding casts.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - 正本となる数値計算は PostgreSQL の numeric／整数型で行い、ロケール整形文字列を先に作らない。
  - ロケール固有の小数点記号・桁区切り・丸め表示は最終表示層のみに限定する。
  - ICU 照合順序でソートする数値風文字列が辞書順と数値順のどちらを期待するか明確にする。
- **集計・比較・表示への影響**: 数値文字列の辞書順ソートでは '10' が '2' より前に並び、早期のロケール整形はカンマや記号混入によるキャスト・集計エラーを招く。
- **移行・設定変更前の検証手順**: 整形クエリ変更前に、小数・負数・大きな桁数を含む検証データで対象 ICU ロケール下の表示・並び順を確認する。
- **計算差異発生時の切り分け**: 合計や並び順が不自然な場合は、数値型でなく整形済み文字列を格納していないか、小数点記号差異、丸めキャストを確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Verify numeric precision/scale mapping between the remote ODBC source and local PostgreSQL foreign-table columns.
  - Watch for large bigint/decimal values converting through floating-point driver paths that silently truncate digits.
  - Confirm negative numbers, zero, and boundary integer values survive round-trip fetches without overflow.
- **Aggregation, Comparison & Display Impact**: Driver-level numeric truncation or float conversion causes cumulative rounding drift in SUM/AVG aggregations and false inequality in JOIN keys.
- **Pre-Change Verification**: Fetch high-precision decimals, large integers, and fractional boundary values through a staging foreign table and compare digit-for-digit against the remote source.
- **Troubleshooting Calculation Discrepancies**: If totals drift from the remote system, inspect foreign-table column types (numeric vs double precision), ODBC driver numeric options, and decimal pushdown behavior.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - リモート ODBC 接続先と PostgreSQL 外部テーブル列の numeric 精度・スケール対応を確認する。
  - 大きな bigint や decimal 値がドライバ経路で浮動小数点化され、下位桁が黙って落ちないか注意する。
  - 負数・ゼロ・整数境界値がオーバーフローなしで往復取得できるか確認する。
- **集計・比較・表示への影響**: ドライバ層での数値切り詰めや浮動小数点変換は、SUM／AVG 集計での累積丸め誤差や結合キーの不一致を引き起こす。
- **移行・設定変更前の検証手順**: 検証用外部テーブルから高精度小数・大整数・境界小数を取得し、リモート直接参照の値と桁単位で比較確認する。
- **計算差異発生時の切り分け**: リモート側と合計値が合わない場合は、外部テーブル列型（numeric／double precision）、ODBC ドライバ数値設定、プッシュダウン有無を確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Check how large integer (bigint) and high-precision numeric/decimal values serialize through JSON to JavaScript/web clients.
  - Keep monetary or exact decimal values represented safely (such as string-serialized decimals) when client IEEE-754 numbers risk precision loss.
  - Verify float vs int scalar mappings align with underlying PostgreSQL column types.
- **Aggregation, Comparison & Display Impact**: JSON numbers exceeding client safe-integer precision silently round in browsers, corrupting IDs, financial totals, and equality filters.
- **Pre-Change Verification**: Run staging GraphQL reads and mutations with large integers, high-precision decimals, and fractional boundary values, verifying exact SQL persistence.
- **Troubleshooting Calculation Discrepancies**: If client values differ in trailing digits from PostgreSQL rows, check JSON serialization format, client-side number parsing (IEEE-754), and GraphQL scalar types.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - 大きな整数（bigint）や高精度 numeric／decimal 値が JSON 経由で Web／JS クライアントへ渡る際の表現を確認する。
  - 金額や厳密小数などクライアント IEEE-754 表現で精度落ちの恐れがある項目は安全な文字列表現等を検討する。
  - GraphQL の Int／Float／String スカラー割り当てが下位 PostgreSQL 列型と整合しているか確認する。
- **集計・比較・表示への影響**: クライアントの安全整数範囲を超える JSON 数値はブラウザ側で黙って丸められ、ID・金額合計・同値フィルタを破損しうる。
- **移行・設定変更前の検証手順**: 検証環境で大整数・高精度小数・境界小数を含む GraphQL 参照・更新を実行し、SQL 格納値と桁単位で一致するか確認する。
- **計算差異発生時の切り分け**: PostgreSQL 行とクライアント表示の下位桁が異なる場合は、JSON シリアライズ形式、クライアント数値パース、GraphQL スカラー型を確認する。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Verify integer input ranges (int vs bigint, non-negative bounds) supported by your encoding/decoding helper functions on PG18.
  - Avoid passing floating-point expressions into hashids encoding where implicit rounding could collide distinct values.
  - Confirm large IDs decoded back from tokens round-trip identically without integer overflow.
- **Aggregation, Comparison & Display Impact**: Overflow or implicit float-to-integer rounding maps distinct source values to identical or failed hashid tokens, breaking lookup integrity.
- **Pre-Change Verification**: Test staging encode/decode round-trips with zero, typical IDs, and the largest integer values expected by the application.
- **Troubleshooting Calculation Discrepancies**: If decoded IDs fail to match original integers or throw overflow errors, inspect source column types (bigint vs integer) and client-side number precision.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - PG18 上のエンコード／デコード関数が扱う整数範囲（integer／bigint、非負制約）を確認する。
  - 暗黙丸めで別値が衝突する恐れがあるため、浮動小数点式を hashids エンコードへ渡さない。
  - 大きな ID を往復変換した際にオーバーフローなく完全一致することを確認する。
- **集計・比較・表示への影響**: オーバーフローや浮動小数点→整数の暗黙丸めは、異なる元値を同一トークン化・変換失敗させ参照整合を損なう。
- **移行・設定変更前の検証手順**: 検証環境で 0・代表 ID・アプリが想定する最大級整数を用いて往復変換を確認する。
- **計算差異発生時の切り分け**: デコード結果の不一致やオーバーフローが出た場合は、元列型（bigint／integer）およびクライアント側数値精度を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Verify how floating-point full-text ranking scores (such as ts_rank) are rounded or compared for display.
  - Keep numeric weights inside custom dictionary files formatted consistently without unintended truncation.
  - Confirm numeric codes or product numbers embedded in Chinese text tokenize cleanly without unexpected splitting.
- **Aggregation, Comparison & Display Impact**: Ranking scores are floating-point heuristics that can shift slightly across query updates; exact equality tests on unrounded ranks are brittle.
- **Pre-Change Verification**: Compare sample ranking orders and dictionary weight parsing on staging documents before updating dictionary definitions or query sorting.
- **Troubleshooting Calculation Discrepancies**: If ranked results reorder unexpectedly, inspect floating-point tie-breaking, secondary deterministic sort keys, and dictionary numeric formatting.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - 全文検索の浮動小数点ランキングスコア（ts_rank 等）を表示・比較する際の丸め方針を確認する。
  - カスタム辞書ファイル内の数値重みが意図しない切り詰めなく一貫した形式で記述されているか確認する。
  - 中国語文中の数値コードや型番が想定外に分割されないか確認する。
- **集計・比較・表示への影響**: ランキングスコアは浮動小数点の近似評価値であるため、丸めなしの完全一致テストや同点時の並び順は不安定になりやすい。
- **移行・設定変更前の検証手順**: 辞書定義やソート条件更新前に、検証文書でランキング順序と辞書重み解釈を確認する。
- **計算差異発生時の切り分け**: 順位が変動した場合は、浮動小数点の同点処理、第2ソートキー（決定論的順序）の有無、辞書の数値書式を確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Distinguish JSON schema integer vs number constraints and confirm how decimal values with trailing zeros (for example 1.0) are validated.
  - Verify very large numbers or high-precision decimals survive JSON serialization without scientific-notation drift.
  - Confirm minimum/maximum and multipleOf boundary checks work accurately for fractional decimals.
- **Aggregation, Comparison & Display Impact**: Floating-point representation quirks can cause multipleOf or boundary validations to unexpectedly reject seemingly valid decimal values.
- **Pre-Change Verification**: Validate staging JSON payloads covering boundary integers, trailing-zero decimals, negatives, and high-precision values against agreed schemas.
- **Troubleshooting Calculation Discrepancies**: If valid numeric payloads are rejected by CHECK constraints, inspect raw JSON representation, schema type (integer vs number), and multipleOf decimal precision.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - JSON Schema の integer 型と number 型の区別、および末尾ゼロ付き小数（例: 1.0）の判定挙動を確認する。
  - 大きな数値や高精度小数が JSON 変換時に指数表記や桁落ちを起こさないか確認する。
  - minimum／maximum／multipleOf 境界チェックが小数でも期待どおり機能するか確認する。
- **集計・比較・表示への影響**: 浮動小数点表現の丸め癖により、multipleOf や境界チェックが妥当に見える小数を誤って拒否しうる。
- **移行・設定変更前の検証手順**: CHECK 制約展開前に、境界整数・末尾ゼロ小数・負数・高精度数値を含む検証 JSON で合否挙動を確認する。
- **計算差異発生時の切り分け**: 妥当な数値ペイロードが拒否された場合は、生 JSON 表記、スキーマ型指定（integer／number）、multipleOf の小数精度を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Verify numeric/decimal precision and scale survive Parquet export and re-import round-trips on PG18 without downgrading to float.
  - Check large bigint and unsigned-integer compatibility with downstream Parquet readers.
  - Confirm special floating-point values (NaN, Infinity) behave explicitly when allowed by source columns.
- **Aggregation, Comparison & Display Impact**: Implicit decimal-to-double conversion during export/import introduces subtle rounding differences in financial or analytical totals.
- **Pre-Change Verification**: Export and re-import a staging sample containing high-precision decimals, bigints, negatives, and fractional boundary values, verifying exact equality.
- **Troubleshooting Calculation Discrepancies**: If totals drift after Parquet round-trips, inspect Parquet logical column types, target table numeric scale, and downstream reader precision settings.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - PG18 での Parquet エクスポート・再インポート往復で numeric／decimal の精度・スケールが浮動小数点へ格下げされないか確認する。
  - 大きな bigint や符号なし整数が下流 Parquet リーダーと互換性を保つか確認する。
  - 元列で許容される場合の特殊浮動小数点値（NaN／Infinity）の扱いを確認する。
- **集計・比較・表示への影響**: 入出力時の暗黙 decimal→double 変換は、金額・分析合計に微細な丸め差異を生む。
- **移行・設定変更前の検証手順**: 高精度小数・bigint・負数・境界小数を含む検証サンプルで往復入出力を行い、桁単位の一致を確認する。
- **計算差異発生時の切り分け**: 往復後に合計値がずれた場合は、Parquet 論理列型、取込先テーブルの numeric スケール、下流リーダー精度設定を確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Similarity scores are floating-point metrics; avoid exact equality checks against unrounded scores.
  - Define consistent rounding rules when presenting similarity scores or percentages in application UIs.
  - Verify threshold comparisons behave cleanly near boundary values (for example inclusive >= vs exclusive >).
- **Aggregation, Comparison & Display Impact**: Floating-point rounding right at a matching threshold can cause borderline candidates to flip between matched and unmatched.
- **Pre-Change Verification**: Evaluate curated near-threshold comparison pairs in staging and inspect raw unrounded scores alongside rounded UI display values.
- **Troubleshooting Calculation Discrepancies**: If borderline records flip unexpectedly, inspect raw floating-point score values, threshold boundary operator (>= vs >), and rounding order.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - 類似度スコアは浮動小数点指標であるため、丸めなしの厳密等価比較を避ける。
  - アプリ UI でスコアや百分率を表示する際の丸め規則を統一する。
  - しきい値付近での比較演算子（以上 >= ／ 超 >）の境界挙動を確認する。
- **集計・比較・表示への影響**: しきい値直上での浮動小数点丸めは、境界候補が一致・不一致の間で反転する原因になりうる。
- **移行・設定変更前の検証手順**: 検証環境でしきい値付近の比較ペアを評価し、生スコアと丸め表示値の双方を確認する。
- **計算差異発生時の切り分け**: 境界レコードの判定が揺らいだ場合は、生の浮動小数点スコア、境界演算子（>=／>）、丸め順序を確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Monitor cumulative counter deltas carefully to avoid integer overflow or reset-induced negative spikes in scrapers.
  - Standardize units (bytes vs MiB/MB, seconds vs ms) and rounding rules across dashboards.
  - Avoid averaging pre-rounded ratios when computing aggregate resource trends.
- **Aggregation, Comparison & Display Impact**: Mixing decimal (SI) and binary (IEC) units or aggregating rounded values distorts capacity and trend reporting.
- **Pre-Change Verification**: Compare raw kcache view values against dashboard-formatted figures on a staging workload to confirm unit conversion parity.
- **Troubleshooting Calculation Discrepancies**: If graphs show negative deltas or unit jumps, check for recent stats resets, counter delta handling, and dashboard unit scaling.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - 累積カウンタの差分計算で桁あふれやリセット起因の負値スパイクが起きないよう配慮する。
  - ダッシュボード間で単位（byte／MiB／MB、秒／ms 等）および丸め規則を統一する。
  - 集約トレンド計算時に、事前丸め済みの比率をそのまま再平均しない。
- **集計・比較・表示への影響**: 10進単位と2進単位の混在や丸め済み値の再集計は、容量・傾向レポートを歪める。
- **移行・設定変更前の検証手順**: 検証負荷上で kcache ビューの生値とダッシュボード表示値を比較し、単位換算の一致を確認する。
- **計算差異発生時の切り分け**: グラフに負の差分や急変が出た場合は、直近の統計リセット有無、差分計算ロジック、単位スケーリング設定を確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Standardize byte, block-size, and duration unit conversions consistently in custom PG18 diagnostic reports.
  - Avoid premature rounding before computing delta rates between consecutive snapshots.
  - Handle snapshot counter resets gracefully so derived deltas never wrap or show spurious negatives.
- **Aggregation, Comparison & Display Impact**: Inconsistent unit conversion or early rounding obscures gradual resource growth and skews operational comparisons.
- **Pre-Change Verification**: Cross-check derived diagnostic report figures against underlying snapshot rows on a staging workload before releasing custom dashboards.
- **Troubleshooting Calculation Discrepancies**: If summary metrics diverge from raw snapshots, verify unit multipliers, division-by-zero guards, and rounding placement.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - PG18 のカスタム診断レポートで、バイト・ブロックサイズ・時間の単位換算規則を統一する。
  - 連続スナップショット間の変化率計算前に、途中丸めを行わない。
  - カウンタリセット時に異常な負値や桁あふれを出さないよう差分処理を保護する。
- **集計・比較・表示への影響**: 単位換算の不統一や早期丸めは、緩やかなリソース増加の見落としや運用比較の歪みにつながる。
- **移行・設定変更前の検証手順**: カスタムダッシュボード公開前に、検証負荷上でレポート数値と元スナップショット行を突き合わせる。
- **計算差異発生時の切り分け**: サマリ指標が生スナップショットと合わない場合は、単位係数、ゼロ除算ガード、丸め位置を確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Keep token IDs stored as exact integer types (never floating-point) to prevent silent rounding.
  - Confirm integer width matches the maximum vocabulary/token ID range of the configured tokenizer.
  - Define consistent rounding rules if downstream scoring converts token counts or weights into floating-point metrics.
- **Aggregation, Comparison & Display Impact**: Storing or passing token IDs through float formats corrupts lookup IDs, while mismatched integer widths risk overflow.
- **Pre-Change Verification**: Validate boundary token IDs in staging from generation through storage and retrieval queries to confirm exact integer round-trip.
- **Troubleshooting Calculation Discrepancies**: If token IDs mismatch or fail constraints, inspect column integer widths, JSON/client numeric serialization, and vocabulary configuration.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - トークン ID の丸め破損を防ぐため、浮動小数点ではなく厳密整数型で格納する。
  - 整数型の桁幅がトークナイザ設定の語彙・ID 上限範囲を収容できるか確認する。
  - 後段スコア計算でトークン件数や重みを浮動小数点化する場合は丸め規則を統一する。
- **集計・比較・表示への影響**: トークン ID を浮動小数点経由で扱うと ID が破損し、整数桁幅不足はオーバーフローを引き起こす。
- **移行・設定変更前の検証手順**: 検証環境で境界トークン ID の生成・格納・取得を通しで確認し、整数完全一致を検証する。
- **計算差異発生時の切り分け**: トークン ID の不一致や制約エラーが出た場合は、列の整数桁幅、JSON／クライアント数値変換、語彙設定を確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Treat UUIDv7 as a 128-bit identifier stored in native uuid columns; never cast UUIDv7 to integer or floating-point numbers.
  - Note that UUIDv7 embeds millisecond-precision Unix epoch timestamps; sub-millisecond events share the same timestamp component.
  - Verify application comparisons rely on full UUID equality rather than truncated timestamp prefixes.
- **Aggregation, Comparison & Display Impact**: Attempting numeric conversion overflows standard integer/float types; assuming microsecond precision in UUIDv7 causes false ordering expectations.
- **Pre-Change Verification**: Generate rapid consecutive UUIDv7 values in staging and confirm native uuid uniqueness and expected millisecond-level time extraction.
- **Troubleshooting Calculation Discrepancies**: If derived timestamps appear rounded or ties occur within the same millisecond, verify millisecond granularity expectations and avoid numeric casts.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - UUIDv7 はネイティブ uuid 型の128ビット識別子として扱い、整数や浮動小数点へキャストしない。
  - UUIDv7 に内包される時刻はミリ秒精度の Unix エポックであるため、同一ミリ秒内の複数イベントは同じ時刻部を持ちうる。
  - アプリ側の比較は時刻部プレフィックスの切り詰めではなく UUID 全体の一致で行う。
- **集計・比較・表示への影響**: 数値型への変換はオーバーフローを起こし、マイクロ秒精度を前提にすると順序期待が外れる。
- **移行・設定変更前の検証手順**: 検証環境で連続生成した UUIDv7 について、一意性とミリ秒精度の時刻抽出挙動を確認する。
- **計算差異発生時の切り分け**: 抽出時刻が丸まって見える／同一ミリ秒で並ぶ場合は、ミリ秒粒度仕様の確認と数値キャスト有無を点検する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Account for SQLite dynamic typing (INTEGER/REAL/TEXT) when mapping columns to strict PG18 numeric or bigint types.
  - Verify large 64-bit integers and decimal values stored as REAL in SQLite do not suffer precision loss across foreign tables.
  - Check rounding behavior for fractional values stored as TEXT vs REAL before aggregating in PostgreSQL.
- **Aggregation, Comparison & Display Impact**: Mapping REAL columns containing approximate floats into financial aggregates introduces subtle rounding drift compared to exact numeric storage.
- **Pre-Change Verification**: Query staging SQLite rows containing large integers, fractional REALs, negatives, and decimal TEXT strings via the foreign table and verify exact values.
- **Troubleshooting Calculation Discrepancies**: If aggregated totals differ from SQLite directly, inspect SQLite cell storage classes, foreign-table column type definitions, and float rounding.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - SQLite の動的型付け（INTEGER／REAL／TEXT）を PG18 の厳格な numeric／bigint 列へマッピングする際の整合を確認する。
  - SQLite で REAL 格納された大きな64ビット整数や小数が外部テーブル経由で精度落ちしないか確認する。
  - TEXT／REAL 混在の小数を PostgreSQL で集計する前に丸め挙動を確認する。
- **集計・比較・表示への影響**: 近似浮動小数点（REAL）をそのまま金額等の集計に使うと、厳密 numeric 格納と比べて微細な丸め誤差が生じる。
- **移行・設定変更前の検証手順**: 検証用 SQLite の大整数・REAL 小数・負数・小数文字列を外部テーブル経由で取得し、SQLite 直接結果と比較する。
- **計算差異発生時の切り分け**: SQLite 直接集計と差異が出た場合は、SQLite のセル格納クラス、外部テーブル列型、浮動小数点丸めを確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Distance calculations and vector storage use approximate floating-point representations; avoid exact equality checks on distance scores.
  - Check for NaN, Infinity, or unnormalized extreme magnitudes in incoming embeddings before indexing.
  - Define consistent rounding only for display labels of similarity/distance scores.
- **Aggregation, Comparison & Display Impact**: Tiny floating-point differences can reorder near-tied neighbors, and extreme/NaN values distort index quality or fail inserts.
- **Pre-Change Verification**: Test staging inserts and top-k distance queries using representative normalized vectors, near-tied pairs, and validation guards against NaN/Infinity.
- **Troubleshooting Calculation Discrepancies**: If neighbor ordering shifts or inserts fail, inspect raw embedding norms, check for NaN/Infinity values, and confirm consistent rounding in display logic.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - ベクトル格納および距離計算は浮動小数点近似を用いるため、距離スコアの厳密等価比較を避ける。
  - インデックス投入前の埋め込みベクトルに NaN・Infinity・極端なスケールが混入していないか確認する。
  - 丸め処理は類似度／距離スコアの表示ラベルのみに限定する。
- **集計・比較・表示への影響**: 微小な浮動小数点誤差でほぼ同距離の近傍順位が入れ替わりうる。NaN や極端値はインデックス品質劣化や投入エラーを招く。
- **移行・設定変更前の検証手順**: 検証環境で正規化済み代表ベクトル・近接同点ペア・NaN／Infinity ガードを含めて top-k 検索と投入を確認する。
- **計算差異発生時の切り分け**: 近傍順位の揺らぎや投入エラーが出た場合は、埋め込みのノルム確認、NaN／Infinity 混入有無、表示ロジックの丸め位置を確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Precision, Rounding & Overflow Checks**:
  - Verify rounding rules when displaying floating-point Chinese full-text ranking scores (such as ts_rank).
  - Keep custom dictionary numeric weights/parameters formatted cleanly without unintended truncation.
  - Check how numeric strings and decimals inside Chinese text are tokenized for keyword search.
- **Aggregation, Comparison & Display Impact**: Unrounded floating-point rank scores fluctuate slightly across query edits, making brittle exact-score assertions unreliable.
- **Pre-Change Verification**: Inspect sample ranking orders and dictionary weight handling on staging Chinese documents before rolling out search changes.
- **Troubleshooting Calculation Discrepancies**: If search ranking shifts unexpectedly, verify floating-point tie-breaking, deterministic secondary sort keys, and dictionary numeric formatting.

#### JA
- **数値の精度・丸め・桁あふれの確認観点**:
  - 中国語全文検索の浮動小数点ランキングスコア（ts_rank 等）を表示する際の丸め規則を確認する。
  - カスタム辞書の数値重み・パラメータが切り詰めなく一貫書式で管理されているか確認する。
  - 中国語文中の数値文字列や小数がキーワード検索向けにどう分割されるか確認する。
- **集計・比較・表示への影響**: 丸めなしの浮動小数点スコアはクエリ調整で微小に変化するため、スコア完全一致前提の判定は不安定になりやすい。
- **移行・設定変更前の検証手順**: 検索変更展開前に、検証用中国語文書でランキング順序と辞書重みの扱いを確認する。
- **計算差異発生時の切り分け**: ランキング順序が変化した場合は、浮動小数点同点時の処理、決定論的な第2ソートキー、辞書の数値書式を確認する。

