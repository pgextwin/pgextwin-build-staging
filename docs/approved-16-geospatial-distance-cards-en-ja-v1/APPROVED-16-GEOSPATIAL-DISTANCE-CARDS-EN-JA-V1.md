# 正式収録16拡張 地理空間・距離計算確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-geospatial-distance-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2043`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator for distinct counts across regions or spatial buckets.
- **Geospatial & distance checks**:
  - Coordinate quantization and grid-cell unit assumptions before hashing locations into HLL sets (ensuring degree vs. meter bucket definitions match across producers).
  - Longitude/latitude pair ordering inside the canonical key serialized into HLL input so swapped axes do not create distinct phantom cells.
  - Distance-bucket and boundary behavior when aggregating nearby points into spatial tiles or geofence IDs prior to HLL union operations.
- **Search / comparison / display impact**: HLL does not compute distances directly; inconsistent grid units, SRID transforms, or axis swaps inflate distinct-location counts and distort regional comparisons or dashboard heat-map totals.
- **Pre-change verification**: Hash a controlled sample of known coordinates in both current and proposed bucket schemes, verify union commutativity across overlapping regions, and confirm HLL estimates align within expected approximation behavior against exact distinct cell counts.
- **Troubleshooting**: If regional unique counts diverge from expectations, check whether producers mixed lon/lat vs. lat/lon string formatting, changed rounding precision before hashing, or combined cells derived from different spatial reference definitions.

### JA (`hll-ja`)
- **役割**: 地域や空間バケットごとのユニーク件数を近似集計する確率的カーディナリティ推定拡張。
- **地理空間・距離計算の確認観点**:
  - 座標をHLL集合へ投入する前に用いる量子化・グリッドセルの単位前提（度ベースかメートルベースか）が生成元間で一致していること。
  - HLL入力へシリアライズする正規化キー内の経度・緯度の順序が統一され、軸反転による別セル誤計上が起きないこと。
  - 近傍地点を空間タイルやジオフェンスIDへ集約してからHLL和集合を取る際の、境界またぎと丸め方向の扱い。
- **検索・比較・表示への影響**: HLL自体は距離を直接計算しませんが、グリッド単位・座標系変換・軸順の不統一はユニーク地点数の水増しや地域比較・集計表示の歪みを招きます。
- **移行や設定変更前の検証手順**: 既知座標の検証サンプルを現行・変更後の両バケット方式でハッシュ化し、重複領域での和集合の結果整合性と、正確なユニークセル数に対する近似挙動を確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: 地域別ユニーク数が想定とずれた場合は、生成元で経度/緯度順の文字列化が混在していないか、ハッシュ前の丸め桁数が変わっていないか、異なる座標系から生成したセルを結合していないかを切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Geospatial & distance checks**:
  - Locale-aware formatting and parsing of coordinate strings (decimal separator vs. grouping separator) so unit values are not misread across locales.
  - Consistent axis order labels when presenting longitude/latitude pairs in localized UI formats without altering stored numeric ordering.
  - Canonical sorting and comparison of region codes, place names, or boundary identifiers used alongside distance-filtered queries.
- **Search / comparison / display impact**: Formatting or parsing coordinates under an unintended locale shifts decimal places or drops separators, producing wrong distance inputs and inconsistent region-name tie-breaking in nearest-neighbor result lists.
- **Pre-change verification**: Round-trip sample coordinate strings and region labels under every target locale, verify numeric conversions stay invariant, and confirm tie-break ordering in distance-sorted reports.
- **Troubleshooting**: When parsed coordinates jump unexpectedly or place-name tie-breaks shift, inspect active locale settings, decimal-symbol handling, and whether display-formatted strings were accidentally fed back into distance calculations.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **地理空間・距離計算の確認観点**:
  - 座標文字列を扱う際のロケール別小数点・桁区切り解釈が統一され、単位値が誤変換されないこと。
  - ローカライズされた表示形式で経度・緯度を示す際も、保存済みの数値順序と対応ラベルが入れ替わらないこと。
  - 距離フィルタと併用する地域コード・地名・境界識別子の正規比較と並び順が一貫していること。
- **検索・比較・表示への影響**: 意図しないロケールで座標文字列を解析すると小数点位置ずれや区切り脱落が起き、距離計算入力の誤りや近傍結果リストの同距離時並び順不整合を引き起こします。
- **移行や設定変更前の検証手順**: 対象ロケールごとに座標文字列と地域ラベルの往復変換を確認し、数値変換の不変性と距離順レポートのタイブレーク順序を検証します。
- **距離や近傍結果が想定と違う場合の切り分け**: 解析した座標が極端に飛んだり同距離時の地名順が変わったりする場合は、有効なロケール設定、小数点記号の扱い、表示用に整形した文字列が距離計算へ再投入されていないかを確認します。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Geospatial & distance checks**:
  - Coordinate reference assumptions and unit conventions (degrees, meters, feet) on the remote ODBC source compared with local PostgreSQL tables.
  - Longitude/latitude column mapping and axis order preservation across ODBC driver type conversions so axes are never swapped in transit.
  - Pushdown behavior for distance expressions, bounding-box predicates, and planar vs. spherical calculation differences between remote and local engines.
- **Search / comparison / display impact**: Differences in remote distance formulas, numeric truncation over ODBC, or untranslated bounding-box predicates alter nearest-neighbor candidates, sort order, and displayed distances.
- **Pre-change verification**: Run identical bounding-box and distance queries on the remote source directly and through the foreign table, compare returned coordinate precision and row sets, and inspect execution plans for pushdown behavior.
- **Troubleshooting**: If foreign-table distance results differ from direct remote queries, verify remote SRID/unit definitions, ODBC driver float/numeric precision mapping, column alias order, and whether filtering ran remotely or locally.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **地理空間・距離計算の確認観点**:
  - リモートODBC側の座標系前提および単位規約（度・メートル・フィートなど）がローカルPostgreSQLテーブルと一致していること。
  - ODBCドライバの型変換を経由しても経度・緯度カラムのマッピングと軸順が保持され、転送中に入れ替わらないこと。
  - 距離計算式・バウンディングボックス条件のプッシュダウン有無と、リモート側・ローカル側の平面/球面計算方式の差異。
- **検索・比較・表示への影響**: リモート側の距離式差異、ODBC経由の数値丸め、未変換の矩形条件は、近傍候補の取りこぼし・並び順変化・表示距離のずれを引き起こします。
- **移行や設定変更前の検証手順**: 同一の矩形検索・距離計算をリモート直接実行と外部テーブル経由の双方で実施し、返却座標精度・結果集合・実行計画のプッシュダウン有無を比較します。
- **距離や近傍結果が想定と違う場合の切り分け**: 外部テーブル経由の結果がリモート直接照会と異なる場合は、リモートの座標系/単位定義、ODBCドライバの浮動小数・数値精度マッピング、列エイリアス順、フィルタ実行位置を切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Geospatial & distance checks**:
  - Schema contract documentation for coordinate units and reference systems exposed on GraphQL input/output types.
  - Explicit named fields (such as longitude and latitude) in GraphQL inputs and filters to prevent positional axis-order confusion by clients.
  - Nullability, rounding, and inclusive vs. exclusive boundary semantics when exposing distance-threshold arguments and nearest-neighbor lists via GraphQL.
- **Search / comparison / display impact**: Ambiguous GraphQL field names or inconsistent boundary operators return different neighbor sets and displayed distances across web and mobile clients using the same endpoint.
- **Pre-change verification**: Execute sample GraphQL queries covering boundary distances, swapped-coordinate negative checks, and pagination tie-breakers; compare serialized outputs directly against underlying SQL results.
- **Troubleshooting**: When API callers report mismatched distances or missing neighbors, compare GraphQL input argument values and units against SQL function arguments, check field mapping for lon/lat, and inspect pagination ordering for ties.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **地理空間・距離計算の確認観点**:
  - GraphQL入出力型で公開する座標単位・座標系の前提がスキーマ仕様上で明記されていること。
  - クライアント側の位置順誤認を防ぐため、GraphQL入力・フィルタでは経度・緯度のように明示的なフィールド名を用いること。
  - 距離しきい値引数や近傍リストをGraphQL経由で公開する際のNULL扱い、丸め、境界の包含/排他セマンティクス。
- **検索・比較・表示への影響**: 曖昧なGraphQLフィールド名や境界演算子の不整合があると、同一エンドポイントを使うクライアント間で近傍結果集合や表示距離が食い違います。
- **移行や設定変更前の検証手順**: 境界距離・軸順誤りチェック・ページング同距離タイブレークを含むサンプルGraphQLクエリを実行し、返却値を下層SQL結果と突き合わせます。
- **距離や近傍結果が想定と違う場合の切り分け**: API利用者から距離不一致や近傍欠落が報告された場合は、GraphQL引数とSQL関数引数の単位・値を比較し、経度/緯度フィールド対応とページング順序を切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Geospatial & distance checks**:
  - Confirming that coordinate quantization or spatial grid-index scaling units remain fixed before converting integer cell IDs into hashids.
  - Documenting whether paired integer encodings represent (longitude, latitude) or (latitude, longitude) so decoded values are never transposed.
  - Verifying that negative coordinates or signed offsets are safely mapped to non-negative integers before encoding, avoiding wraparound at hemisphere boundaries.
- **Search / comparison / display impact**: Changing scaling units, offsets, or integer ordering invalidates previously issued location hashids, silently resolving lookups to wrong tiles or distant hemispheres.
- **Pre-change verification**: Round-trip encode and decode boundary coordinates across all hemispheres and prime-meridian/equator crossings, verifying exact restoration of original integer keys.
- **Troubleshooting**: If decoded location tokens map to wrong places or fail distance checks, check the salt/alphabet configuration, integer scaling offset, negative-coordinate shift rule, and pair ordering.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **地理空間・距離計算の確認観点**:
  - 整数セルIDをhashidへ変換する前の座標量子化・空間グリッドのスケール単位が固定されていること。
  - 2要素の整数符号化が（経度, 緯度）と（緯度, 経度）のどちらを表すかを明記し、復号時に転置されないこと。
  - 負の座標や符号付きオフセットが符号化前に非負整数へ安全に写像され、半球境界で折り返しが発生しないこと。
- **検索・比較・表示への影響**: スケール単位・オフセット・整数順序を変更すると既存の位置hashidが無効化され、検索結果が別タイルや別半球へ誤解決されます。
- **移行や設定変更前の検証手順**: 全半球および本初子午線・赤道境界の座標で符号化・復号を往復検証し、元の整数キーが完全に復元されることを確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: 復号した位置トークンが別地点を指す・距離検査に通らない場合は、salt/alphabet設定、整数スケールオフセット、負座標シフト規則、要素順序を切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Geospatial & distance checks**:
  - Ensuring place-name tokens, administrative suffixes, and landmark aliases align with the coordinate table's region boundaries and unit definitions.
  - Checking that numeric coordinate text or mixed-script address entries are not split in ways that invert longitude/latitude pairs or detach minus signs.
  - Confirming how text-based location search results merge with distance-based ranking (text relevance vs. geographic proximity ordering).
- **Search / comparison / display impact**: Unexpected segmentation of Chinese addresses or unit words degrades hybrid text-and-distance searches, dropping nearby locations or ranking distant exact-token matches ahead of closer places.
- **Pre-change verification**: Test segmentation on representative place names, street addresses, and coordinate strings; verify combined text-plus-distance queries return expected nearby candidates and tie-break order.
- **Troubleshooting**: If expected nearby places fail to surface in address searches, inspect jieba tokenization of administrative names and numeric fragments, dictionary entries, and the weighting between text rank and distance sort.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **地理空間・距離計算の確認観点**:
  - 地名トークン・行政区分接尾辞・ランドマーク別名が、座標テーブル側の地域境界・単位定義と整合していること。
  - 数値座標文字列や混在スクリプト住所の分割で、経度/緯度ペアの反転や負号の切り離しが起きないこと。
  - テキストベースの位置検索結果と距離ランキング（テキスト関連度と地理的近傍順）の合成規則が明確であること。
- **検索・比較・表示への影響**: 中国語住所や単位語の想定外な分割はハイブリッド検索（全文＋距離）の精度を落とし、近傍地点の漏れや遠方一致の上位表示を招きます。
- **移行や設定変更前の検証手順**: 代表的な地名・住所・座標文字列で分割結果を検証し、全文＋距離の複合クエリで期待する近傍候補と順位が得られることを確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: 住所検索で近傍地点が見つからない場合は、行政名や数値断片のjieba分割結果、辞書登録内容、テキストスコアと距離ソートの重み付けを切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Geospatial & distance checks**:
  - Schema rules enforcing coordinate reference/unit metadata and numeric bounds (valid longitude and latitude ranges) on stored JSON payloads.
  - Position-array schemas that strictly document and validate longitude-first vs. latitude-first ordering so inverted pairs are rejected on write.
  - Validation of boundary shapes (closed rings, minimum vertex counts, distance-unit enums) before downstream distance or geofence evaluation.
- **Search / comparison / display impact**: Permissive schemas allow swapped coordinates, missing units, or out-of-range values into tables, causing runtime distance errors, skewed nearest-neighbor results, or silent query exclusions.
- **Pre-change verification**: Validate positive and negative fixtures covering valid coordinates, swapped out-of-range pairs, missing unit fields, and boundary edge coordinates against the deployed JSON Schema.
- **Troubleshooting**: When valid rows are rejected or bad coordinates slip through, compare the active schema constraints (min/max bounds, required keys, array item order) against producer payload samples.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **地理空間・距離計算の確認観点**:
  - 保存されるJSONペイロード上で座標系/単位メタデータおよび数値範囲（有効な経度・緯度範囲）を強制するスキーマ定義があること。
  - 位置配列スキーマで経度優先か緯度優先かを明確に規定・検証し、軸が逆転したペアを書き込み時に拒否できること。
  - 距離・ジオフェンス評価の前段で境界形状（閉リング・最小頂点数・距離単位列挙値など）を検証すること。
- **検索・比較・表示への影響**: 緩いスキーマは軸反転・単位欠落・範囲外座標の混入を許し、距離計算エラー、近傍結果の歪み、暗黙の検索除外を引き起こします。
- **移行や設定変更前の検証手順**: 正常座標、軸反転した範囲外ペア、単位欠落、境界値座標の正負テストデータを適用スキーマで検証します。
- **距離や近傍結果が想定と違う場合の切り分け**: 正常行が拒否される・不正座標が通過する場合は、有効なスキーマ制約（最小/最大値・必須キー・配列要素順）と生成元ペイロード実例を比較します。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Geospatial & distance checks**:
  - Preserving coordinate system metadata and unit definitions when reading or writing Parquet columns (numeric precision and float width).
  - Explicitly verifying column names and axis order between Parquet schemas and PostgreSQL tables during import/export cycles.
  - Handling bounding-box min/max statistics in Parquet row groups so predicate pushdown does not skip valid points near boundaries or antimeridian crossings.
- **Search / comparison / display impact**: Loss of double precision, missing CRS notes, or stale row-group min/max stats skew distance calculations, drop boundary points during pushdown scans, or misalign displayed locations.
- **Pre-change verification**: Export a reference geospatial dataset to Parquet and re-import it; verify exact coordinate value parity, row counts, boundary-point inclusion, and distance-query equality against the source table.
- **Troubleshooting**: If re-imported Parquet data yields different distances or missing neighbors, check float32 vs. float64 typing, CRS metadata retention, NULL handling, and Parquet row-group min/max pruning.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **地理空間・距離計算の確認観点**:
  - Parquet列の読み書き時に座標系メタデータ・単位定義および浮動小数精度（桁幅）が保持されること。
  - 入出力時にParquetスキーマとPostgreSQLテーブル間の列名・経度/緯度軸順が明示的に一致していること。
  - Parquet行グループのmin/max統計によるプッシュダウンで、境界付近や日付変更線付近の有効地点が誤ってスキップされないこと。
- **検索・比較・表示への影響**: 倍精度の喪失、CRS情報の欠落、古い行グループ統計は、距離計算誤差・プッシュダウン時の境界漏れ・表示位置ずれの原因になります。
- **移行や設定変更前の検証手順**: 基準データセットをParquetへ書き出して再読込し、座標値・件数・境界地点の包含・距離クエリ結果が元テーブルと一致することを確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: 再読込後の距離や近傍結果が異なる場合は、float32/float64の型差、CRSメタデータ保持有無、NULL扱い、行グループ統計による絞り込みを切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Geospatial & distance checks**:
  - Separating string-similarity units (normalized score) from physical distance units (meters/kilometers) so metrics are never conflated.
  - Verifying coordinate strings are not compared via edit distance when numeric proximity is intended, preventing axis-order or formatting noise from dominating scores.
  - Documenting how similarity thresholds and tie-breaking interact with geographic bounding boxes and nearest-neighbor ordering.
- **Search / comparison / display impact**: Mixing text-similarity scores with geographic distance without explicit normalization biases rankings toward lexically similar distant places over physically closer candidates.
- **Pre-change verification**: Compare sample queries across pure distance ordering, pure similarity ordering, and combined ranking; verify score ranges and threshold cutoffs produce expected candidate sets.
- **Troubleshooting**: If ranked results appear geographically wrong, check whether string similarity replaced or outweighed physical distance, verify algorithm selection, and inspect threshold/normalization parameters.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **地理空間・距離計算の確認観点**:
  - 文字列類似度（正規化スコア）と物理距離（メートル/キロメートルなど）の単位を明確に分離し、混同しないこと。
  - 数値近傍が目的の場面で座標文字列に編集距離を適用せず、軸順や書式差によるノイズがスコアを支配しないこと。
  - 類似度しきい値やタイブレークが、地理的矩形条件や近傍順序とどのように相互作用するかを明記すること。
- **検索・比較・表示への影響**: 正規化なしに文字列類似度と物理距離を混在させると、物理的に近い地点より表記が似た遠方地点が上位に並ぶバイアスが生じます。
- **移行や設定変更前の検証手順**: 純粋な距離順・純粋な類似度順・複合ランキングで検証クエリを比較し、スコア範囲としきい値境界が期待通りの候補集合を返すことを確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: ランキング結果が地理的に不自然な場合は、文字列類似度が物理距離を置換または過剰に上回っていないか、アルゴリズム選定としきい値/正規化設定を切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Geospatial & distance checks**:
  - Using kcache counters strictly for resource units (CPU time, bytes read/written) rather than geospatial units, keeping query-metric labels unambiguous.
  - Comparing resource profiles across planar vs. spherical/geodesic distance expressions and axis-order transform overhead in production-like workloads.
  - Observing I/O and CPU spikes on boundary-wide bounding boxes or high-fanout nearest-neighbor scans.
- **Search / comparison / display impact**: pg_stat_kcache does not alter search results, but misinterpreting its OS metrics can hide expensive distance recalculations or full-table scans that degrade interactive map latency.
- **Pre-change verification**: Capture baseline kcache deltas for representative bounding-box and k-nearest-neighbor queries before and after index, SRID, or distance-formula changes.
- **Troubleshooting**: When geospatial query latency regresses, check kcache CPU vs. disk-read deltas to separate heavy geodesic math (CPU-bound) from unindexed boundary scans (I/O-bound).

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **地理空間・距離計算の確認観点**:
  - kcacheの数値はリソース単位（CPU時間・読込/書込バイト数）に限定され、地理空間単位と混同されないこと。
  - 平面計算と球面/測地距離計算、および軸順変換処理の負荷差を実運用相当ワークロードで比較できること。
  - 広域バウンディングボックスや高ファンアウトの近傍探索に伴うCPU/I/O急増を観測できること。
- **検索・比較・表示への影響**: pg_stat_kcache自体は検索結果を変えませんが、統計の誤読は高負荷な距離再計算や全表走査を見逃し、地図検索の応答悪化を招きます。
- **移行や設定変更前の検証手順**: インデックス・座標系・距離式の変更前後で、代表的な矩形検索・近傍検索クエリのkcache差分ベースラインを取得して比較します。
- **距離や近傍結果が想定と違う場合の切り分け**: 地理空間クエリが遅延した場合は、CPUとディスク読込の差分を確認し、測地計算負荷（CPU律速）か未インデックス広域走査（I/O律速）かを切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Geospatial & distance checks**:
  - Ensuring snapshot dashboards keep timing/storage units distinct from geospatial distance metrics referenced in slow-query logs.
  - Tracking long-running queries that perform coordinate transforms, axis-order rewrites, or repeated distance calculations across snapshots.
  - Monitoring table bloat, vacuum progress, and checkpoint spikes after bulk boundary/geometry reloads or spatial index rebuilds.
- **Search / comparison / display impact**: Monitoring does not modify distance values, but missed snapshot alerts or stale statistics after bulk location loads lead to poor query plans and degraded nearest-neighbor response times.
- **Pre-change verification**: Confirm snapshot collection stays active during staged geospatial data loads and distance-query benchmarks, and verify alert thresholds remain aligned with operations policy.
- **Troubleshooting**: If distance-query performance degrades after data updates, review pg_statsinfo snapshots for autovacuum/analyze gaps, lock waits, or plan regressions triggered by boundary skew.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **地理空間・距離計算の確認観点**:
  - スナップショットレポート上で、時間・容量単位とスロークエリログ内の地理空間距離指標が混同されないこと。
  - 座標変換・軸順修正・距離再計算を繰り返す長時間クエリをスナップショット間で追跡できること。
  - 境界・ジオメトリの大量再投入や空間インデックス再構築後のテーブル肥大化・VACUUM進捗・チェックポイント増大を監視できること。
- **検索・比較・表示への影響**: 監視自体は距離値を変えませんが、大量位置データ投入後の統計陳腐化やアラート漏れは実行計画悪化と近傍検索応答低下を招きます。
- **移行や設定変更前の検証手順**: 検証環境での地理空間データ投入と距離クエリベンチマーク中にスナップショット収集が継続すること、および運用方針に沿った監視設定を確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: データ更新後に距離検索が遅くなった場合は、pg_statsinfoスナップショットからVACUUM/ANALYZE不足・ロック待ち・境界データ偏りに伴う計画劣化を切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Geospatial & distance checks**:
  - Ensuring address/location tokens preserve place qualifiers and directional words tied to regional coordinate units.
  - Checking that numeric coordinate tokens or hyphenated negative signs are handled consistently without inverting longitude/latitude text representations.
  - Verifying how tokenized text matches combine with geographic distance filters and boundary cutoffs in search pipelines.
- **Search / comparison / display impact**: Aggressive stripping of numeric signs, directional prefixes, or district suffixes causes hybrid search pipelines to match wrong regions or rank distant locations ahead of true neighbors.
- **Pre-change verification**: Run tokenizer previews on sample addresses, compass directions, and signed coordinate strings; validate merged search results alongside distance-ordered reference outputs.
- **Troubleshooting**: If location-aware text search misses nearby records, inspect token output for dropped signs or split place names and check whether distance filtering ran before or after token ranking.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **地理空間・距離計算の確認観点**:
  - 住所・位置トークンが地域の座標単位に紐づく地名修飾語や方角語を保持すること。
  - 数値座標トークンや負号（ハイフン）が一貫して扱われ、経度/緯度の文字列表現が反転しないこと。
  - トークン一致結果と地理的距離フィルタ・境界条件の合成手順が検索パイプライン上で明確であること。
- **検索・比較・表示への影響**: 符号・方角接頭辞・地区接尾辞の過剰な除去は、ハイブリッド検索で別地域への誤一致や近傍地点より遠方地点の上位表示を招きます。
- **移行や設定変更前の検証手順**: 代表的な住所・方角・符号付き座標文字列でトークン化結果を確認し、距離順の基準結果と突き合わせて複合検索を検証します。
- **距離や近傍結果が想定と違う場合の切り分け**: 位置併用テキスト検索で近傍レコードが漏れる場合は、符号脱落や地名分断の有無と、距離フィルタがトークン順位付けの前後どちらで実行されているかを切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Geospatial & distance checks**:
  - Keeping record identity keys (UUIDv7) strictly separate from coordinate values and spatial reference units in table design.
  - Avoiding assumptions that UUIDv7 ordering implies geographic proximity or consistent longitude/latitude ordering.
  - Checking that time-ordered inserts still work cleanly alongside spatial partitioning or bounding-box filters during nearest-neighbor queries.
- **Search / comparison / display impact**: UUIDv7 improves temporal locality but does not cluster records spatially; relying on primary-key order as a proxy for proximity produces arbitrary geographic results and inefficient range scans.
- **Pre-change verification**: Verify query plans for nearest-neighbor and bounding-box filters confirm spatial index usage rather than UUIDv7 primary-key scans, and validate tie-break determinism.
- **Troubleshooting**: If proximity lists look chronological instead of spatial, check ORDER BY clauses for accidental fallback to UUIDv7 keys and verify spatial predicate syntax and index availability.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **地理空間・距離計算の確認観点**:
  - レコード識別キー（UUIDv7）と座標値・座標系単位をテーブル設計上で明確に分離すること。
  - UUIDv7の並び順が地理的近傍性や経度/緯度順を意味するといった前提を置かないこと。
  - 時系列挿入特性が、近傍検索時の空間パーティショニングやバウンディングボックス条件と問題なく併用できること。
- **検索・比較・表示への影響**: UUIDv7は時間局所性を高めますが空間クラスタリングは行わないため、主キー順を近傍性の代用にすると恣意的な結果や非効率な範囲走査になります。
- **移行や設定変更前の検証手順**: 近傍検索・矩形フィルタの実行計画がUUIDv7主キー走査ではなく空間インデックスを利用すること、および同距離時のタイブレーク決定性を確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: 近傍リストが地理順ではなく時系列順に見える場合は、ORDER BY句がUUIDv7キーにフォールバックしていないか、空間述語とインデックス有無を切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Geospatial & distance checks**:
  - Verifying coordinate system and unit assumptions stored in SQLite tables match PostgreSQL expectations (especially where SQLite lacks strict column typing).
  - Checking longitude/latitude column order and affinity conversion so text-typed coordinates or swapped columns do not distort calculations.
  - Accounting for differences in math functions (planar vs. spherical distance) and predicate pushdown between SQLite and PostgreSQL.
- **Search / comparison / display impact**: SQLite dynamic typing can return strings or rounded numbers across the FDW boundary, breaking numeric distance comparisons, altering boundary inclusion, or reordering nearest-neighbor outputs.
- **Pre-change verification**: Inspect SQLite column types and sample values directly, run matching bounding-box and distance queries on both sides, and verify exact numeric parity and row counts.
- **Troubleshooting**: When FDW distance results diverge from expected values, check SQLite storage classes (TEXT vs. REAL vs. NULL), axis column order, pushdown flags, and distance formula parity.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **地理空間・距離計算の確認観点**:
  - SQLiteテーブル側の座標系・単位前提がPostgreSQL側と一致していること（厳密型が効きにくい点に留意）。
  - 経度・緯度列の順序と型アフィニティ変換を確認し、文字列型座標や列の入れ替わりによる計算歪みを防ぐこと。
  - SQLiteとPostgreSQL間の数学関数差異（平面対球面距離）および述語プッシュダウン有無を考慮すること。
- **検索・比較・表示への影響**: SQLiteの動的型付けによりFDW境界で文字列や丸め値が生じると、数値距離比較の破綻・境界包含変化・近傍順の乱れを引き起こします。
- **移行や設定変更前の検証手順**: SQLiteの列型と実値サンプルを直接確認し、同一の矩形検索・距離計算を双方で実行して数値一致と件数一致を検証します。
- **距離や近傍結果が想定と違う場合の切り分け**: FDW経由の距離結果が期待と異なる場合は、SQLiteのストレージクラス（TEXT/REAL/NULL）、軸列順、プッシュダウン設定、距離式の整合性を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Geospatial & distance checks**:
  - Keeping vector distance metrics (cosine, L2, inner product) strictly distinct from physical geographic distance units (meters/kilometers) in schemas and docs.
  - Documenting whether geographic coordinates are encoded into vectors and verifying axis order and scaling normalization before indexing.
  - Checking how approximate nearest-neighbor (ANN) recall boundaries interact with exact geographic bounding-box filters and post-filtering.
- **Search / comparison / display impact**: Raw unscaled coordinates in vector indexes skew L2/cosine distance across latitudes, while ANN post-filtering with strict geographic boundaries can return fewer neighbors than requested.
- **Pre-change verification**: Benchmark ANN vector results against exact distance scans on sample geographic queries, verifying coordinate scaling, filter placement (pre- vs. post-filter), and boundary completeness.
- **Troubleshooting**: If expected nearby records vanish or distances look distorted, verify whether vector metric units were confused with meters, check coordinate normalization/axis order, and test with exact scan comparison.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **地理空間・距離計算の確認観点**:
  - ベクトル距離指標（cosine、L2、内積）と物理的地理距離単位（メートル/キロメートルなど）をスキーマ・文書上で明確に区別すること。
  - 地理座標をベクトルへ埋め込む場合に、経度/緯度の軸順とスケール正規化を明記・検証してからインデックス化すること。
  - 近似近傍探索（ANN）の再現率境界と、厳密な地理的矩形フィルタ・事後フィルタの相互作用を確認すること。
- **検索・比較・表示への影響**: 未正規化の生座標をベクトルインデックスに入れると緯度差でL2/cosine距離が歪み、厳しい地理境界の事後フィルタでは要求件数未満の返却が起こりえます。
- **移行や設定変更前の検証手順**: 検証用の地理クエリでANN結果と厳密走査を比較し、座標スケーリング・フィルタ適用位置（事前/事後）・境界の網羅性を確認します。
- **距離や近傍結果が想定と違う場合の切り分け**: 期待する近傍レコードが消える・距離が歪む場合は、ベクトル指標とメートル単位の混同、座標正規化/軸順、厳密走査との差分を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Geospatial & distance checks**:
  - Verifying SCWS segmentation preserves Chinese place names, district suffixes, and distance-related descriptors aligned with coordinate region metadata.
  - Ensuring coordinate text, numeric strings, and negative signs are not broken into misleading tokens that reverse longitude/latitude meaning.
  - Confirming how full-text relevance ranks merge with exact distance ordering and boundary predicates in hybrid queries.
- **Search / comparison / display impact**: Missegmented Chinese place names or address units cause missed nearby matches or rank faraway partial matches above closer geographic neighbors.
- **Pre-change verification**: Inspect parsed tokens for representative regional addresses, landmarks, and numeric coordinate strings; confirm combined text-plus-distance queries match expected neighbor order.
- **Troubleshooting**: When nearby Chinese-named locations fail to appear or rank poorly, review SCWS token output, custom dictionary coverage, and how text relevance combines with physical distance sorting.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **地理空間・距離計算の確認観点**:
  - SCWS分割が中国語地名・行政区分接尾辞・距離関連語を保持し、座標側の地域メタデータと整合していること。
  - 座標文字列・数値・負号が誤って分断され、経度/緯度の意味が逆転しないこと。
  - ハイブリッドクエリにおいて、全文関連度順位と厳密な距離順・境界条件の合成規則が明確であること。
- **検索・比較・表示への影響**: 中国語地名や住所単位の誤分割は、近傍一致の取りこぼしや遠方の部分一致が近傍候補より上位に出る現象を引き起こします。
- **移行や設定変更前の検証手順**: 代表的な地域住所・ランドマーク・数値座標文字列の分割結果を確認し、全文＋距離の複合クエリが期待する近傍順になることを検証します。
- **距離や近傍結果が想定と違う場合の切り分け**: 中国語名の近傍地点が出ない・順位が低い場合は、SCWSトークン出力、カスタム辞書の網羅性、テキスト関連度と物理距離ソートの合成方法を切り分けます。

