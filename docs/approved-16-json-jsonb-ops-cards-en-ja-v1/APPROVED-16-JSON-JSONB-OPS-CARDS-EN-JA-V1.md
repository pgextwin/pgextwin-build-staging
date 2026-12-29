# Approved 16 JSON & JSONB Operations Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: JSON & JSONB Operations Confirmation Cards / JSON・JSONB操作確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2040`): `0` thematic overlaps (`#1968`/`#1972`/`#1974` are SEO `JSON-LD` only, non-overlapping)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Use consistent JSON/JSONB extraction operators (->> for text vs -> for typed JSON) when pulling grouping keys for HLL sketches.
  - Distinguish missing JSON keys (SQL NULL) from explicit JSON null literals ('null') before hashing values into sketches.
  - Preserve strict key-casing and value types (string '1' vs number 1) so distinct keys do not split or merge unintentionally.
- **Search, Comparison & Display Impact**: Extracting keys with -> instead of ->> wraps text in JSON quotes, creating distinct hash inputs and distorting HLL cardinality estimates.
- **Pre-Change Verification**: Run staging HLL aggregation checks against JSON/JSONB payloads containing missing keys, JSON null, numbers, and strings to verify expected bucket counts.
- **Troubleshooting Unexpected Results**: If estimated distinct counts drift unexpectedly, inspect extracted key strings for JSON quotes, missing vs null handling, and string/number type differences.

#### JA
- **JSON・JSONB操作の確認観点**:
  - HLL スケッチのグループキーを JSON／JSONB から抽出する際、->>（文字列）と ->（JSON型）を一貫して使い分ける。
  - ハッシュ化前に、キー欠落（SQL NULL）と明示的 JSON null（'null'）の区別方針を定める。
  - キー名の大文字小文字および値の型（文字列 '1' と数値 1）を統一し、意図しない分離・統合を防ぐ。
- **検索・比較・表示への影響**: ->> ではなく -> で抽出すると文字列に JSON の引用符が残り、別キーとしてハッシュ化され推定カーディナリティが歪む。
- **移行・設定変更前の検証手順**: 検証環境でキー欠落・JSON null・数値・文字列が混在する JSON／JSONB から HLL 集計を実行し期待件数傾向を確認する。
- **期待値が得られない場合の切り分け**: 推定件数がずれた場合は、抽出キーへの引用符混入、欠落と null の扱い差、文字列／数値型の混在を切り分ける。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Extract text values using ->> before applying PG18 ICU collation, sorting, or normalization functions.
  - Verify JSON key names and nested paths are case-sensitive and match incoming multilingual payloads exactly.
  - Distinguish missing JSON keys from empty string ('') values prior to locale-sensitive ordering.
- **Search, Comparison & Display Impact**: Sorting raw jsonb objects instead of extracted ->> text ignores intended ICU collations, while missing keys sort via SQL NULL rules.
- **Pre-Change Verification**: Execute staging ORDER BY and lookup queries on multilingual JSON/JSONB attributes covering missing keys, JSON null, and empty strings.
- **Troubleshooting Unexpected Results**: If JSON attribute sorting looks wrong, confirm extraction uses ->>, verify explicit collation clauses, and check key-path casing.

#### JA
- **JSON・JSONB操作の確認観点**:
  - PG18 の ICU 照合・ソート・正規化を行う前に、->> で文字列値として抽出する。
  - JSON キー名およびネストパスの大文字小文字が多言語ペイロードと完全一致しているか確認する。
  - ロケール依存の並び替え前に、キー欠落と空文字（''）を区別して扱う。
- **検索・比較・表示への影響**: ->> 抽出を行わず生の jsonb 値を比較すると意図した ICU 照合順序が効かず、キー欠落は SQL NULL 規則で並ぶ。
- **移行・設定変更前の検証手順**: 検証環境でキー欠落・JSON null・空文字を含む多言語 JSON／JSONB 属性の ORDER BY と検索を確認する。
- **期待値が得られない場合の切り分け**: 並び順が期待と違う場合は、->> 抽出の有無、明示的照合順序指定、キーパスの大小文字を確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **JSON / JSONB Operation Checks**:
  - Verify whether remote ODBC JSON columns arrive as plain text, json, or jsonb when mapped to foreign tables.
  - Confirm path-extraction expressions run cleanly locally if the remote ODBC engine uses different JSON syntax.
  - Check how remote NULL vs empty JSON objects ('{}') vs missing keys are represented across driver fetches.
- **Search, Comparison & Display Impact**: Remote text columns containing malformed JSON or unescaped characters fail local jsonb casts during queries and breaks extraction views.
- **Pre-Change Verification**: Query representative nested, NULL, empty-object, and multibyte JSON rows through a staging foreign table and test casting/extraction safely.
- **Troubleshooting Unexpected Results**: If JSON extraction fails or returns NULL on foreign tables, inspect raw remote text strings, foreign-table column types, and pushdown behavior.

#### JA
- **JSON・JSONB操作の確認観点**:
  - リモート ODBC の JSON 列が外部テーブル経由で text・json・jsonb のどれで取得されるか確認する。
  - リモート側と JSON 構文が異なる場合、パス抽出式が PostgreSQL ローカルで安全に評価されるか確認する。
  - リモートの NULL・空オブジェクト（'{}'）・キー欠落の表現がドライバ越しに維持されるか確認する。
- **検索・比較・表示への影響**: リモート文字列列に不正 JSON や未エスケープ文字が混入すると、参照時の jsonb キャストや抽出ビューがエラーで停止しうる。
- **移行・設定変更前の検証手順**: 検証用外部テーブルからネスト・NULL・空オブジェクト・マルチバイト JSON 行を取得し、キャストと抽出動作を確認する。
- **期待値が得られない場合の切り分け**: 外部テーブルの JSON 抽出が失敗／NULL 化した場合は、リモート生の文字列、外部テーブル列型、プッシュダウン有無を確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Clarify how json/jsonb columns expose nested payloads as JSON scalars vs structured GraphQL fields.
  - Distinguish omitted JSON keys, explicit JSON null, and SQL NULL during GraphQL mutations and partial updates.
  - Verify jsonb containment/key updates preserve unintended sibling keys rather than overwriting whole documents.
- **Search, Comparison & Display Impact**: Whole-document replacement drops concurrent or omitted nested keys; mixing JSON null and missing keys alters client rendering and filters.
- **Pre-Change Verification**: Run staging GraphQL reads and mutations with nested jsonb objects, missing keys, null literals, and type variants, verifying exact SQL storage.
- **Troubleshooting Unexpected Results**: If nested JSON fields disappear or return unexpected types, compare the GraphQL mutation payload against underlying SQL jsonb update logic.

#### JA
- **JSON・JSONB操作の確認観点**:
  - json／jsonb 列が GraphQL 上で JSON スカラーとして公開されるか構造化フィールドとして扱われるか整理する。
  - GraphQL ミューテーション・部分更新で、キー省略・明示的 JSON null・SQL NULL を明確に区別する。
  - 更新時にドキュメント全体上書きで無関係なネストキーを消去しないよう注意する。
- **検索・比較・表示への影響**: ドキュメント全体の置換は省略された既存キーを消失させ、JSON null とキー欠落の混在はクライアント表示・抽出条件を乱す。
- **移行・設定変更前の検証手順**: 検証環境でネスト jsonb・キー欠落・null リテラル・型混在を含む GraphQL 参照／更新を実行し、SQL 実格納値を確認する。
- **期待値が得られない場合の切り分け**: ネスト項目の消失や型不一致が出た場合は、GraphQL 入力ペイロードと下位 SQL の jsonb 更新処理を比較確認する。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - When extracting numeric IDs from JSON/JSONB on PG18 before encoding, validate the JSON value is a numeric integer rather than a string or null.
  - Distinguish missing JSON ID keys from explicit null so encoding/decoding helpers do not receive malformed inputs.
  - Avoid storing duplicate conflicting raw and encoded IDs inside the same JSON blob without a clear source of truth.
- **Search, Comparison & Display Impact**: Type mismatches (string vs integer vs null) inside JSON inputs cause cast errors or skipped lookup matches when joining with hashid columns.
- **Pre-Change Verification**: Test staging extraction of integer, string-numeric, null, and missing ID fields from JSON/JSONB into encoding/decoding helper functions.
- **Troubleshooting Unexpected Results**: If hashid encoding fails on JSON inputs, inspect jsonb_typeof for the extracted field, check for missing/null keys, and verify cast safety.

#### JA
- **JSON・JSONB操作の確認観点**:
  - PG18 で JSON／JSONB から数値 ID を取り出してエンコードする前に、JSON 値が文字列や null でない整数であることを確認する。
  - キー欠落と明示的 null を区別し、エンコード／デコード関数へ不正入力が渡らないようにする。
  - 同一 JSON 内に生 ID とエンコード ID を併記する場合は正本を明確にする。
- **検索・比較・表示への影響**: JSON 内の型不一致（文字列・整数・null）はキャストエラーや hashid 列との結合漏れを引き起こす。
- **移行・設定変更前の検証手順**: 検証環境で JSON／JSONB の整数・数値文字列・null・キー欠落を抽出し、エンコード／デコード関数への入力挙動を確認する。
- **期待値が得られない場合の切り分け**: JSON 入力でのエンコードが失敗する場合は、抽出項目の jsonb_typeof、欠落／null 有無、キャストの安全性を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **JSON / JSONB Operation Checks**:
  - Extract only intended Chinese text fields (via ->> or jsonb_path_query_first) rather than indexing raw JSON punctuation and key names.
  - Handle missing or JSON null text attributes safely so tsvector expressions do not mix unintended literal 'null' tokens.
  - Verify array-of-string JSON fields are concatenated cleanly with explicit separators before tokenization.
- **Search, Comparison & Display Impact**: Tokenizing raw JSON strings pollutes indexes with key names, braces, and quotes, inflating index size and causing false-positive search matches.
- **Pre-Change Verification**: Compare generated tsvectors on staging nested JSON documents containing missing keys, arrays, and null text values before building GIN indexes.
- **Troubleshooting Unexpected Results**: If search hits match JSON field names or 'null' text unexpectedly, inspect the extraction expression feeding pg_jieba tokenization.

#### JA
- **JSON・JSONB操作の確認観点**:
  - 生の JSON 構造（キー名・括弧）を丸ごと索引化せず、->> やパス抽出で対象の中国語本文項目のみを取り出す。
  - 欠落キーや JSON null を安全に扱い、文字列 'null' が誤ってトークン化されないようにする。
  - 文字列配列の JSON 項目は明示的な区切り文字で連結してからトークナイズする。
- **検索・比較・表示への影響**: 生 JSON 文字列をそのままトークナイズするとキー名や記号が索引に混入し、インデックス肥大化や誤ヒットの原因になる。
- **移行・設定変更前の検証手順**: GIN インデックス作成前に、キー欠落・配列・null 値を含む検証 JSON 文書の生成 tsvector 内容を確認する。
- **期待値が得られない場合の切り分け**: JSON キー名や 'null' に誤ヒットする場合は、pg_jieba へ渡している抽出式を確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Clarify json vs jsonb usage: jsonb normalizes key order and deduplicates keys, whereas json preserves raw formatting and duplicate keys.
  - Verify schemas distinguish missing required keys from keys explicitly present with JSON null values.
  - Confirm strict JSON type checks (string vs number vs boolean vs object vs array) match actual application payloads.
- **Search, Comparison & Display Impact**: In jsonb, duplicate keys silently keep the last value before validation; using json preserves exact input while affecting indexing and equality performance.
- **Pre-Change Verification**: Test staging validation against duplicate-key objects, missing keys, explicit JSON null, wrong scalar types, and nested paths before enabling CHECK constraints.
- **Troubleshooting Unexpected Results**: If payloads unexpectedly pass or fail validation, inspect column type (json vs jsonb), check jsonb_typeof, and compare required/type rules in the schema.

#### JA
- **JSON・JSONB操作の確認観点**:
  - json（生書式・重複キー保持）と jsonb（キー順序正規化・重複排除）のどちらを使うか明確にする。
  - スキーマ定義で、必須キー欠落と値が JSON null のキー存在を明確に区別する。
  - 文字列・数値・真偽値・オブジェクト・配列の厳密な型チェックが実ペイロードと一致しているか確認する。
- **検索・比較・表示への影響**: jsonb では検証前に重複キーが末尾値で上書きされる一方、json は生入力を残すが検索・等価比較の挙動が異なる。
- **移行・設定変更前の検証手順**: CHECK 制約有効化前に、重複キー・キー欠落・明示 JSON null・型違い・ネストパスを含む検証ペイロードで確認する。
- **期待値が得られない場合の切り分け**: 想定外に通過／拒否された場合は、列型（json／jsonb）、jsonb_typeof、スキーマの required／type 定義を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Document whether json/jsonb columns are exported as JSON-encoded UTF-8 text or nested Parquet struct/list types on PG18.
  - Verify nested objects with varying keys or null values across rows preserve structure after export and re-import.
  - Confirm key ordering expectations when moving between jsonb (reordered) and raw JSON text.
- **Search, Comparison & Display Impact**: Schema drift across semi-structured JSON rows breaks strict struct inference in downstream Parquet readers and complicates re-import casting.
- **Pre-Change Verification**: Round-trip staging json/jsonb columns containing nested objects, arrays, missing keys, and null values through Parquet export and re-import.
- **Troubleshooting Unexpected Results**: If re-imported JSON fails casts or drops nested keys, inspect exported Parquet column logical types and check row-to-row key consistency.

#### JA
- **JSON・JSONB操作の確認観点**:
  - PG18 で json／jsonb 列を Parquet へ出力する際、JSON 文字列として扱うかネスト構造型として扱うか明記する。
  - 行ごとにキー有無や null が異なるネストオブジェクトが、往復入出力で構造を保つか確認する。
  - jsonb（順序正規化）と生 JSON 文字列の間でのキー順序変化を前提に確認する。
- **検索・比較・表示への影響**: 半構造化 JSON の行間スキーマ揺らぎは、下流 Parquet リーダーの構造推論エラーや再取り込み時のキャスト失敗を招く。
- **移行・設定変更前の検証手順**: ネスト・配列・キー欠落・null を含む検証用 json／jsonb 列で Parquet 往復入出力を確認する。
- **期待値が得られない場合の切り分け**: 再取り込み時にキャスト失敗やキー欠落が出た場合は、Parquet 論理列型および行間のキー一貫性を確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **JSON / JSONB Operation Checks**:
  - Extract target string fields cleanly using ->> before calling similarity functions on JSON/JSONB records.
  - Guard against missing keys and JSON null values so similarity scoring does not compare literal 'null' text.
  - Confirm extracted nested paths consistently resolve to strings rather than arrays or objects.
- **Search, Comparison & Display Impact**: Scoring serialized JSON blobs instead of extracted text fields dilutes similarity scores with key names and syntax punctuation.
- **Pre-Change Verification**: Evaluate similarity scores on extracted staging JSON/JSONB fields covering valid text, missing keys, JSON null, and nested values.
- **Troubleshooting Unexpected Results**: If similarity scores look strangely high or low, verify extraction uses ->> on the intended path and inspect jsonb_typeof.

#### JA
- **JSON・JSONB操作の確認観点**:
  - JSON／JSONB レコードに類似度関数を適用する前に、->> で対象文字列項目のみを抽出する。
  - キー欠落や JSON null を保護し、文字列 'null' 同士を比較しないようにする。
  - 抽出パスが配列・オブジェクトではなく常に文字列へ解決されるか確認する。
- **検索・比較・表示への影響**: JSON 文字列全体をそのまま比較するとキー名や記号が混入し、類似度スコアが歪む。
- **移行・設定変更前の検証手順**: 検証環境で正常文字列・キー欠落・JSON null・ネスト値を含む JSON／JSONB 抽出結果の類似度を確認する。
- **期待値が得られない場合の切り分け**: スコアが極端に高い／低い場合は、意図したパスで ->> 抽出しているかと jsonb_typeof を確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **JSON / JSONB Operation Checks**:
  - When serializing kcache query statistics into JSON logs or exports, preserve exact numeric types rather than stringifying counters.
  - Keep JSON export field names stable so downstream dashboards and alerts do not break on renamed keys.
  - Avoid placing unredacted query literals inside exported JSON monitoring payloads.
- **Search, Comparison & Display Impact**: Stringifying numeric metrics inside JSON breaks threshold comparisons and trend aggregations in log analytics tools.
- **Pre-Change Verification**: Inspect sample staging JSON exports of kcache metrics to confirm numeric types, consistent keys, and clean null handling.
- **Troubleshooting Unexpected Results**: If dashboard alerts fail to parse exported metrics, check JSON field names, numeric vs string types, and null representations.

#### JA
- **JSON・JSONB操作の確認観点**:
  - kcache 統計を JSON ログ／エクスポート化する際、カウンタ値を文字列化せず数値型のまま保持する。
  - 下流ダッシュボードやアラートが壊れないよう JSON キー名を安定維持する。
  - 出力 JSON に未マスクのクエリリテラルを含めない。
- **検索・比較・表示への影響**: 数値を文字列として JSON 出力すると、ログ分析基盤でのしきい値比較や傾向集計が破綻しうる。
- **移行・設定変更前の検証手順**: 検証環境で kcache 指標のサンプル JSON 出力を確認し、数値型・キー名一貫性・null 表現を検証する。
- **期待値が得られない場合の切り分け**: 監視側でメトリクス解析に失敗した場合は、JSON キー名、数値／文字列型、null 表現を確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - When formatting PG18 diagnostic summaries as JSON for external tools, distinguish missing event metrics from explicit zero values.
  - Keep timestamp strings and numeric counters consistently typed inside JSON report payloads.
  - Ensure JSON serialization escapes multi-line log snippets cleanly without breaking document validity.
- **Search, Comparison & Display Impact**: Unescaped newlines or inconsistent JSON types break automated diagnostic ingestion pipelines.
- **Pre-Change Verification**: Validate generated staging JSON diagnostic exports with a strict parser covering empty intervals, multi-line logs, and null fields.
- **Troubleshooting Unexpected Results**: If downstream tools reject diagnostic JSON exports, validate raw JSON syntax, check key casing, and inspect escaping of log snippets.

#### JA
- **JSON・JSONB操作の確認観点**:
  - PG18 診断サマリを外部向け JSON 化する際、未発生指標（null／欠落）と実値 0 を明確に区別する。
  - JSON レポート内の日時文字列および数値カウンタの型を一貫させる。
  - 複数行ログ抜粋が JSON 構文を壊さないよう確実にエスケープする。
- **検索・比較・表示への影響**: 未エスケープ改行や JSON 型の揺れは、診断データ自動取り込みパイプラインの失敗を招く。
- **移行・設定変更前の検証手順**: 空期間・複数行ログ・null 項目を含む検証用 JSON 診断出力を厳格なパーサーで検証する。
- **期待値が得られない場合の切り分け**: 下流ツールが診断 JSON を拒否した場合は、生 JSON 構文、キー名大小文字、ログ抜粋のエスケープを確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Extract intended text fields via ->> or typed path queries before invoking tokenization on JSON/JSONB columns.
  - Keep JSON null and missing keys distinct from empty strings so tokenizer pipelines handle absent text intentionally.
  - Confirm nested arrays of strings are flattened consistently before tokenization.
- **Search, Comparison & Display Impact**: Tokenizing raw JSON objects injects structural keys and quotes into token arrays, degrading search precision.
- **Pre-Change Verification**: Test staging extraction and tokenization on JSON/JSONB records containing nested objects, string arrays, missing keys, and JSON null.
- **Troubleshooting Unexpected Results**: If unexpected tokens appear (such as JSON keys or quotes), inspect the path-extraction expression upstream of tokenization.

#### JA
- **JSON・JSONB操作の確認観点**:
  - JSON／JSONB 列をトークナイズする前に、->> やパス抽出で対象文字列項目のみを取り出す。
  - 欠落テキストを意図どおり扱うため、JSON null・キー欠落・空文字を区別する。
  - 文字列配列のネスト項目は一貫したルールでフラット化してからトークナイズする。
- **検索・比較・表示への影響**: 生 JSON オブジェクトをトークナイズすると構造キーや引用符が混入し、検索精度が低下する。
- **移行・設定変更前の検証手順**: ネスト・文字列配列・キー欠落・JSON null を含む検証用 JSON／JSONB で抽出とトークナイズを確認する。
- **期待値が得られない場合の切り分け**: JSON キーや引用符がトークンに混入した場合は、トークナイズ手前のパス抽出式を確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **JSON / JSONB Operation Checks**:
  - Serialize UUIDv7 values cleanly as canonical lowercase JSON strings when exposing them inside JSON/JSONB objects.
  - Extract UUID fields with ->> before casting to PostgreSQL native uuid for joins or lookups.
  - Distinguish missing JSON ID keys from explicit JSON null prior to casting or constraint validation.
- **Search, Comparison & Display Impact**: Attempting to cast -> output directly to uuid fails due to JSON quoting; inconsistent casing breaks raw text comparisons inside JSON payloads.
- **Pre-Change Verification**: Run staging extraction and native uuid casting tests on JSON/JSONB objects containing valid UUIDv7 strings, null, and missing keys.
- **Troubleshooting Unexpected Results**: If uuid casting fails from JSON payloads, confirm extraction uses ->>, inspect for JSON quotes or extra spaces, and check null handling.

#### JA
- **JSON・JSONB操作の確認観点**:
  - UUIDv7 を JSON／JSONB 内に格納・公開する際は、小文字の標準 JSON 文字列形式で統一する。
  - 結合や検索でネイティブ uuid 型へキャストする際は、事前に ->> で文字列抽出する。
  - キャストや制約検証の前に、キー欠落と明示的 JSON null を区別する。
- **検索・比較・表示への影響**: -> 抽出をそのまま uuid へキャストすると JSON 引用符で失敗し、大小文字不統一は JSON 内文字列比較の不一致を生む。
- **移行・設定変更前の検証手順**: 検証環境で正常 UUIDv7 文字列・null・キー欠落を含む JSON／JSONB からの抽出と uuid キャストを確認する。
- **期待値が得られない場合の切り分け**: JSON からの uuid キャスト失敗時は、->> 抽出の有無、引用符・余分空白、null 扱いを確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Confirm SQLite JSON columns (typically stored as TEXT) cast cleanly to json/jsonb in PG18 queries.
  - Keep path extraction and containment checks local to PostgreSQL where SQLite JSON dialect differs.
  - Verify missing keys, JSON null, and SQL NULL values behave distinctly across foreign-table reads.
- **Search, Comparison & Display Impact**: Malformed JSON text rows in SQLite break PostgreSQL jsonb casting across the whole query result unless guarded.
- **Pre-Change Verification**: Read staging SQLite JSON text rows containing nested objects, arrays, null, and boundary strings via the foreign table and test casting.
- **Troubleshooting Unexpected Results**: If foreign-table JSON queries error out, inspect raw SQLite TEXT values for invalid JSON syntax and verify extraction/pushdown behavior.

#### JA
- **JSON・JSONB操作の確認観点**:
  - SQLite 側で通常 TEXT 格納される JSON 列が、PG18 クエリで json／jsonb へ安全にキャストできるか確認する。
  - JSON 構文方言が異なる場合は、パス抽出や包含判定を PostgreSQL ローカル側で行う。
  - 外部テーブル参照でキー欠落・JSON null・SQL NULL の区別が保たれるか確認する。
- **検索・比較・表示への影響**: SQLite 側の不正 JSON テキスト行が1件でもあると、保護なしの jsonb キャストでクエリ全体がエラーになりうる。
- **移行・設定変更前の検証手順**: ネスト・配列・null・境界文字列を含む検証用 SQLite JSON 行を外部テーブル経由で取得しキャストを確認する。
- **期待値が得られない場合の切り分け**: 外部テーブルの JSON クエリがエラーになった場合は、SQLite の生 TEXT 構文妥当性と抽出・プッシュダウン挙動を確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **JSON / JSONB Operation Checks**:
  - Use consistent jsonb metadata schemas and extraction operators (->> vs ->) in hybrid filtered vector queries.
  - Distinguish missing metadata keys from JSON null or false values when writing pre/post-filter predicates.
  - Ensure GIN or functional indexes match the exact JSONB expression used inside filtered top-k queries.
- **Search, Comparison & Display Impact**: Mismatched JSONB filter expressions bypass supporting indexes or silently exclude relevant candidate vectors.
- **Pre-Change Verification**: Execute staging hybrid vector searches with jsonb metadata filters covering missing keys, null values, nested paths, and type variants.
- **Troubleshooting Unexpected Results**: If hybrid top-k searches omit expected vectors, isolate the JSONB filter predicate, check jsonb_typeof, and verify key-path casing.

#### JA
- **JSON・JSONB操作の確認観点**:
  - ハイブリッド・フィルタ付きベクトル検索では、jsonb メタデータスキーマと抽出演算子（->>／->）を統一する。
  - フィルタ条件でメタデータキー欠落・JSON null・false 値を明確に区別する。
  - GIN／関数インデックス定義が検索クエリ内の JSONB 式と完全一致するか確認する。
- **検索・比較・表示への影響**: JSONB フィルタ式の不一致はインデックス未活用や対象候補ベクトルの黙殺除外を招く。
- **移行・設定変更前の検証手順**: 検証環境でキー欠落・null・ネストパス・型混在を含む jsonb メタデータ条件付きベクトル検索を確認する。
- **期待値が得られない場合の切り分け**: 期待ベクトルがハイブリッド top-k から外れた場合は、JSONB 条件単体を切り出し、jsonb_typeof とキーパス大小文字を確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **JSON / JSONB Operation Checks**:
  - Extract only intended Chinese text attributes (->> or path query) rather than feeding raw JSON syntax into zhparser.
  - Handle missing keys and JSON null safely so literal 'null' text is not indexed as searchable terms.
  - Concatenate JSON string arrays with explicit delimiters before parsing into tsvector.
- **Search, Comparison & Display Impact**: Parsing raw JSON text introduces structural keys and punctuation into Chinese search indexes, degrading precision.
- **Pre-Change Verification**: Inspect parsed tokens and search results on staging JSON documents with nested text, arrays, missing keys, and JSON null.
- **Troubleshooting Unexpected Results**: If full-text queries hit JSON metadata keys or miss content, verify the extraction path feeding zhparser.

#### JA
- **JSON・JSONB操作の確認観点**:
  - 生の JSON 構文をそのまま zhparser へ渡さず、->> やパス抽出で対象の中国語本文項目のみを取り出す。
  - 欠落キーや JSON null を保護し、文字列 'null' が検索語として索引化されないようにする。
  - JSON 文字列配列は明示的な区切り文字で連結してから tsvector 化する。
- **検索・比較・表示への影響**: 生 JSON の解析は構造キーや記号を中国語検索索引へ混入させ、検索精度を低下させる。
- **移行・設定変更前の検証手順**: ネスト本文・配列・キー欠落・JSON null を含む検証 JSON 文書で解析トークンと検索結果を確認する。
- **期待値が得られない場合の切り分け**: JSON キー名に誤ヒットする／本文が抜ける場合は、zhparser へ渡している抽出パスを確認する。

