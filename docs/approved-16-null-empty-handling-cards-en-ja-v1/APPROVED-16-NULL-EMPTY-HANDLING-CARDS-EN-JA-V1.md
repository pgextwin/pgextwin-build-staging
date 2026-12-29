# Approved 16 NULL & Empty Value Handling Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: NULL & Empty Value Handling Confirmation Cards / NULL・空値の扱い確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2034`): `0` overlapping PRs (direct implementation)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish NULL sketch values (no sketch recorded) from empty initialized HLL sketches.
  - Define whether NULL input keys should be excluded from hashing or coalesced to a sentinel before aggregation.
  - Ensure empty strings ('') are treated deliberately rather than silently equating to NULL.
- **Comparison, Aggregation & Display Impact**: NULL inputs are typically skipped during HLL union/aggregation, whereas an empty string is hashed as a real distinct value and increments the estimated cardinality.
- **Pre-Change Verification**: Run staging aggregation checks with NULL keys, empty strings, whitespace-only values, and empty sketches to verify cardinality matches reporting intent.
- **Troubleshooting Missing Values**: If distinct counts appear unexpectedly high or low, check for un-filtered empty strings, NULLs dropped during union, or uninitialized sketch defaults.

#### JA
- **NULL・空文字・未設定の区別**:
  - 未記録の NULL スケッチ値と、初期化済みで要素0件の空 HLL スケッチを明確に区別する。
  - 入力キーが NULL の場合にハッシュ対象から除外するか、センチネル値へ寄せるか方針を定める。
  - 空文字（''）が意図せず NULL と同一視されないよう扱いを明文化する。
- **比較・集計・表示への影響**: HLL 集計・union では NULL が無視されやすい一方、空文字は実在する1つの値としてハッシュ化され推定カーディナリティを押し上げる。
- **移行・設定変更前の検証手順**: 検証環境で NULL キー・空文字・空白のみ・空スケッチを混在させて集計し、推定値がレポート要件と整合するか確認する。
- **値欠落時の切り分け**: 推定件数が想定より多い・少ない場合は、除外漏れの空文字、union 時に無視された NULL、未初期化スケッチの混入を切り分ける。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Keep NULL (missing text), empty string (''), and whitespace-only values distinct across text columns on PG18.
  - Verify how NULL inputs behave in custom ICU normalization, case-folding, and sorting calls.
  - Confirm whether unset locale preferences fall back to explicit database defaults or error.
- **Comparison, Aggregation & Display Impact**: NULL sorts first or last according to NULLS FIRST/LAST rules independent of ICU collation, while empty strings participate directly in collation ordering and equality.
- **Pre-Change Verification**: Execute staging ORDER BY, DISTINCT, and normalization queries with NULL, empty string, and whitespace-only rows under the target ICU collation.
- **Troubleshooting Missing Values**: If blank rows appear in unexpected sort positions or disappear from equality joins, check NULL vs empty-string storage, NULLS FIRST/LAST clauses, and whitespace trimming.

#### JA
- **NULL・空文字・未設定の区別**:
  - PG18 上の文字列列で NULL（欠損）・空文字（''）・空白のみを明確に区別して扱う。
  - ICU 正規化・大小文字変換・ソート処理に NULL が渡った際の挙動を確認する。
  - ロケール指定が未設定の場合に既定 DB 設定へフォールバックするかエラーになるか確認する。
- **比較・集計・表示への影響**: NULL の並び順は ICU 照合順序とは独立に NULLS FIRST／LAST で決まる一方、空文字は照合順序の比較・同値判定に直接参加する。
- **移行・設定変更前の検証手順**: 検証環境で NULL・空文字・空白のみを含む行に対し、対象 ICU 照合順序での ORDER BY・DISTINCT・正規化クエリを確認する。
- **値欠落時の切り分け**: 空行が想定外の位置に出る／結合から消える場合は、NULL と空文字の混在、NULLS FIRST／LAST 指定、前後空白の有無を確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Verify how the remote ODBC source distinguishes NULL from empty strings (some remote engines treat '' as NULL).
  - Check behavior when optional foreign-table columns or remote attributes are unset or missing.
  - Confirm NOT NULL constraints on local expectations match what the remote source actually emits.
- **Comparison, Aggregation & Display Impact**: Remote NULL/empty-string coercion alters WHERE IS NULL results, COUNT(col) totals, JOIN matches, and UI blank rendering across foreign tables.
- **Pre-Change Verification**: Query known NULL, empty-string, and whitespace-padded rows through a staging foreign table and compare directly against the remote ODBC source.
- **Troubleshooting Missing Values**: If expected values vanish or convert to NULL, inspect remote-source semantics, ODBC driver NULL-mapping options, and WHERE pushdown predicates.

#### JA
- **NULL・空文字・未設定の区別**:
  - リモート ODBC 接続先が NULL と空文字を区別するか（一部エンジンでは '' を NULL 扱いする）確認する。
  - 外部テーブルの任意列やリモート側属性が未設定・欠落している場合の挙動を確認する。
  - ローカル側の NOT NULL 前提と、リモートが実際に返す値が矛盾しないか確認する。
- **比較・集計・表示への影響**: リモート側での NULL／空文字の暗黙変換は、WHERE IS NULL 抽出・COUNT(列)・結合一致・UI 空欄表示の結果を変化させる。
- **移行・設定変更前の検証手順**: 検証用外部テーブルから既知の NULL・空文字・空白入り行を参照し、リモート接続元直接参照の値と比較する。
- **値欠落時の切り分け**: 値が欠落または NULL 化した場合は、接続先エンジンの仕様、ODBC ドライバの NULL マッピング設定、WHERE プッシュダウン条件を確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish omitted input fields (unset), explicit JSON null, and empty strings ('') during GraphQL mutations.
  - Ensure nullable GraphQL output fields match underlying table nullability rules.
  - Confirm default column values trigger only for omitted fields rather than explicit null inputs.
- **Comparison, Aggregation & Display Impact**: Treating explicit null identically to omitted fields can accidentally wipe existing values on updates; empty strings persist as non-null text affecting filters and counts.
- **Pre-Change Verification**: Execute staging GraphQL inserts and updates with omitted keys, explicit null, and empty strings, then inspect stored SQL values directly.
- **Troubleshooting Missing Values**: If records unexpectedly lose values or fail nullability errors, compare the raw GraphQL mutation payload against SQL column DEFAULT and NOT NULL definitions.

#### JA
- **NULL・空文字・未設定の区別**:
  - GraphQL ミューテーションで、項目省略（未設定）・明示的な null・空文字（''）を明確に区別する。
  - GraphQL 出力の nullable 定義が下位テーブル列の NULL 許容性と一致しているか確認する。
  - 列の DEFAULT 値が明示的 null ではなく項目省略時のみ適用されることを確認する。
- **比較・集計・表示への影響**: 明示的 null と項目省略を混同すると更新時に既存値を誤って消去しうる。空文字は非 NULL 文字列として保存され、検索や件数集計に影響する。
- **移行・設定変更前の検証手順**: 検証環境で項目省略・明示 null・空文字それぞれの GraphQL 登録／更新を実行し、下位 SQL に格納された実値を確認する。
- **値欠落時の切り分け**: 値の意図しない消去や nullability エラーが起きた場合は、GraphQL 入力ペイロードと列の DEFAULT／NOT NULL 定義を突き合わせる。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish NULL numeric IDs from zero or negative boundary integers when calling encoding functions on PG18.
  - Verify how decoding behaves on NULL, empty strings (''), and invalid/whitespace-only token inputs.
  - Confirm salt/alphabet arguments are explicitly set rather than left unset or empty.
- **Comparison, Aggregation & Display Impact**: Unchecked empty or invalid tokens can either return NULL, empty results, or runtime errors depending on wrapper logic, affecting joins and API lookups.
- **Pre-Change Verification**: Call encode/decode helper functions in staging with NULL, empty string, whitespace, and valid boundary IDs to document exact outputs before rollout.
- **Troubleshooting Missing Values**: If encoded/decoded values unexpectedly turn NULL or blank, check input NULL propagation, empty/unset salt configuration, and token trimming.

#### JA
- **NULL・空文字・未設定の区別**:
  - PG18 上のエンコード呼び出しで、NULL 数値 ID と 0／負数境界値を明確に区別する。
  - デコード呼び出しに NULL・空文字（''）・空白のみ／不正トークンを渡した際の挙動を確認する。
  - ソルトや文字集合が未設定や空文字のままにならないよう明示設定を確認する。
- **比較・集計・表示への影響**: 未検証の空文字・不正トークンはラッパー実装次第で NULL 返却・空結果・実行時エラーとなり、結合や API 参照に影響する。
- **移行・設定変更前の検証手順**: 展開前に検証環境で NULL・空文字・空白・有効境界 ID をエンコード／デコードし、返却挙動を確定する。
- **値欠落時の切り分け**: 変換結果が意図せず NULL や空になった場合は、入力の NULL 伝播、ソルト未設定／空設定、トークンの前後空白を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish NULL document text (no content) from empty strings ('') and punctuation/whitespace-only strings.
  - Verify tsvector generation produces NULL for NULL input vs an empty tsvector for blank/stopword-only text.
  - Ensure missing custom dictionary paths or unset configs fail visibly rather than silently skipping terms.
- **Comparison, Aggregation & Display Impact**: Blank or stopword-only documents yield empty tsvectors that never match keyword queries; confusing NULL with empty text distorts coverage counts and index audits.
- **Pre-Change Verification**: Run staging tokenization and full-text index tests on NULL, empty string, punctuation-only, and stopword-only sample documents.
- **Troubleshooting Missing Values**: If indexed documents unexpectedly return no search hits, check whether source text is NULL/empty, inspect resulting tsvector contents, and verify dictionary config.

#### JA
- **NULL・空文字・未設定の区別**:
  - 本文 NULL（未登録）、空文字（''）、記号・空白のみの文書を明確に区別する。
  - NULL 入力時は NULL tsvector、空白／ストップワードのみ時は空 tsvector となる挙動を確認する。
  - カスタム辞書パス欠落や設定未指定時にサイレントに無視されず検知できるか確認する。
- **比較・集計・表示への影響**: 空白やストップワードのみの文書は空 tsvector となり検索にヒットしない。NULL と空文字を混同すると網羅率集計やインデックス監査がずれる。
- **移行・設定変更前の検証手順**: 検証環境で NULL・空文字・記号のみ・ストップワードのみのサンプル文書をトークナイズおよび全文検索確認する。
- **値欠落時の切り分け**: 登録済み文書が検索に出ない場合は、元本文が NULL／空か、生成された tsvector の中身、辞書設定を確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish SQL NULL in a JSON column, JSON null literal ('null'), empty JSON object ('{}'), and missing object keys.
  - Verify CHECK constraints handle SQL NULL per PostgreSQL rules (CHECK passes on SQL NULL unless NOT NULL is also declared).
  - Define explicitly in schemas whether empty strings ('') satisfy required string properties.
- **Comparison, Aggregation & Display Impact**: A JSON column allowing SQL NULL bypasses CHECK constraints silently; missing keys differ from explicit JSON null during validation and downstream extraction.
- **Pre-Change Verification**: Test staging payloads covering SQL NULL, JSON 'null', '{}', missing required keys, and empty strings against agreed schemas and NOT NULL constraints.
- **Troubleshooting Missing Values**: If invalid or empty records slip past validation, inspect column NOT NULL settings, distinguish SQL NULL from JSON null, and check schema minLength/required rules.

#### JA
- **NULL・空文字・未設定の区別**:
  - 列の SQL NULL、JSON の null リテラル（'null'）、空オブジェクト（'{}'）、必須キー欠落を明確に区別する。
  - PostgreSQL の CHECK 制約は SQL NULL を通過させるため、必要なら NOT NULL 制約を併用する。
  - 必須文字列プロパティに対して空文字（''）を許容するかスキーマ上で明示する。
- **比較・集計・表示への影響**: SQL NULL を許容した列では CHECK 制約が素通りしうる。キー欠落と明示的 JSON null では検証結果や後段抽出の挙動が異なる。
- **移行・設定変更前の検証手順**: 検証環境で SQL NULL・JSON 'null'・'{}'・必須キー欠落・空文字の各パターンを制約と NOT NULL 込みでテストする。
- **値欠落時の切り分け**: 空データや不正レコードが通過した場合は、列の NOT NULL 有無、SQL NULL と JSON null の違い、スキーマの required／minLength 定義を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Verify NULL values and empty strings ('') remain distinct after Parquet export and re-import on PG18.
  - Check how nullable vs non-nullable column definitions behave when exporting zero-row or all-NULL batches.
  - Confirm missing optional columns in external Parquet files are handled explicitly rather than silently zeroed.
- **Comparison, Aggregation & Display Impact**: Loss of distinction between NULL and empty string corrupts COUNT(col), IS NULL checks, and downstream analytics aggregations.
- **Pre-Change Verification**: Round-trip a staging table containing NULLs, empty strings, whitespace-only text, and an empty table export to confirm exact fidelity.
- **Troubleshooting Missing Values**: If values turn NULL or empty after transfer, inspect source/target table nullability, Parquet logical schema metadata, and downstream reader options.

#### JA
- **NULL・空文字・未設定の区別**:
  - PG18 での Parquet エクスポート・再インポート往復後も、NULL と空文字（''）が区別されて維持されるか確認する。
  - 0件バッチや全行 NULL バッチを出力した際の nullable／non-nullable 定義の挙動を確認する。
  - 外部 Parquet ファイルの任意列欠落時に、暗黙のゼロ／空埋めではなく明示的に扱われるか確認する。
- **比較・集計・表示への影響**: NULL と空文字の区別が失われると、COUNT(列)・IS NULL 抽出・下流分析集計の整合が崩れる。
- **移行・設定変更前の検証手順**: NULL・空文字・空白のみを含む検証テーブルおよび 0件テーブルで往復入出力を行い、値の一致を確認する。
- **値欠落時の切り分け**: 転送後に値が NULL 化／空化した場合は、入出力テーブルの NULL 許容性、Parquet スキーマメタデータ、下流リーダー設定を確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish NULL input strings (missing) from empty strings ('') and whitespace-only values before scoring.
  - Verify whether chosen similarity functions return NULL or zero/minimum scores for empty-string pairs.
  - Confirm unset similarity threshold GUCs default predictably without throwing errors.
- **Comparison, Aggregation & Display Impact**: NULL comparisons yield NULL (excluded from WHERE matches), while empty-string pairs may produce extreme or misleading similarity scores depending on the metric.
- **Pre-Change Verification**: Run chosen similarity functions in staging on NULL/text, NULL/NULL, empty/empty, and empty/text pairs before enabling matching logic.
- **Troubleshooting Missing Values**: If unexpected blank rows appear in top matches or expected rows drop out, check NULL filtering, empty-string guards, and active threshold GUC defaults.

#### JA
- **NULL・空文字・未設定の区別**:
  - スコア計算前に、NULL（欠損）・空文字（''）・空白のみを明確に区別する。
  - 採用する類似度関数が空文字ペアに対して NULL を返すか最小値／0 を返すか確認する。
  - 類似度しきい値 GUC が未設定の場合に、エラーなく予測可能な既定動作となるか確認する。
- **比較・集計・表示への影響**: NULL 比較は NULL となり WHERE 条件から除外されやすい一方、空文字ペアは指標によっては極端なスコアを返し誤マッチを招きうる。
- **移行・設定変更前の検証手順**: 照合ロジック有効化前に、検証環境で NULL×文字列・NULL×NULL・空文字×空文字・空文字×文字列を実行し挙動を確認する。
- **値欠落時の切り分け**: 空行が上位に混入する／期待行が消える場合は、NULL 除外条件、空文字ガード、しきい値 GUC の既定値を確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish empty statistics views (fresh start or after reset) from missing/unloaded extension views.
  - Verify how monitoring dashboards render NULL or unavailable OS metric fields without treating them as zero.
  - Confirm unset/missing role permissions surface as permission errors rather than silent blank panels.
- **Comparison, Aggregation & Display Impact**: Conflating unavailable metrics (NULL) with genuine zero usage masks monitoring gaps and skews average or baseline calculations.
- **Pre-Change Verification**: Check staging monitoring views both immediately after a clean reset and during light workload to confirm zero vs NULL/empty rendering.
- **Troubleshooting Missing Values**: If dashboards appear blank, verify extension preload/install status, monitoring role privileges, and whether stats were recently reset.

#### JA
- **NULL・空文字・未設定の区別**:
  - 起動直後・リセット直後の空の統計ビューと、拡張機能未ロード／ビュー欠落状態を区別する。
  - 取得不可の OS メトリクス項目（NULL）をダッシュボードが 0 扱いして誤表示しないか確認する。
  - 監視ロールの権限未設定時に、空パネルとして黙殺せず権限エラーとして検知できるか確認する。
- **比較・集計・表示への影響**: 取得不能（NULL）を実値 0 と混同すると、監視欠損を見逃すだけでなく平均値やベースライン計算が歪む。
- **移行・設定変更前の検証手順**: 検証環境でリセット直後と軽量負荷時の双方を確認し、0 表示と NULL／空状態の表現が適切か検証する。
- **値欠落時の切り分け**: ダッシュボードが空表示になった場合は、拡張機能のプリロード・導入状態、監視ロール権限、直近の統計リセット有無を確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish empty snapshot intervals (quiet period) from missing snapshots caused by collector failure on PG18.
  - Verify how NULL fields appear in diagnostic views when an optional event or metric did not occur.
  - Ensure unset retention or alert settings fail safely or use documented defaults.
- **Comparison, Aggregation & Display Impact**: Empty reports caused by collector gaps look similar to calm operations unless snapshot existence is checked explicitly.
- **Pre-Change Verification**: Verify staging snapshot listings and sample reports with both idle and active workloads to confirm expected NULL vs zero entries.
- **Troubleshooting Missing Values**: If expected diagnostic rows are missing, inspect collector status, verify snapshot ID continuity, and check repository query permissions.

#### JA
- **NULL・空文字・未設定の区別**:
  - PG18 上で、静穏時間帯による空のスナップショット差分と、収集失敗によるスナップショット欠落を区別する。
  - 任意イベント未発生時の診断ビューにおける NULL 項目の見え方を確認する。
  - 保持方針やアラート設定が未設定の場合の既定動作が安全か確認する。
- **比較・集計・表示への影響**: スナップショット自体の存在確認を省くと、収集停止による空レポートを正常な低負荷と誤認しうる。
- **移行・設定変更前の検証手順**: 検証環境で待機時・負荷時の双方でスナップショット一覧とレポートを確認し、NULL と 0 の出力を把握する。
- **値欠落時の切り分け**: 想定する診断行が欠落している場合は、収集プロセスの稼働状態、スナップショット ID の連続性、リポジトリ参照権限を確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish NULL input text (missing document) from empty strings ('') and strings that tokenize to an empty array.
  - Verify whether unset tokenizer configuration references fail explicitly rather than producing empty outputs silently.
  - Keep downstream retrieval queries aware of empty token arrays vs NULL rows.
- **Comparison, Aggregation & Display Impact**: Treating empty token arrays identically to NULL obscures pipeline failures and distorts document-processing completion metrics.
- **Pre-Change Verification**: Run staging tokenization against NULL, empty string, punctuation-only, and valid sample sentences to verify output types and counts.
- **Troubleshooting Missing Values**: If rows produce empty tokens unexpectedly, inspect source text for NULL/blank content, verify active tokenizer config, and check punctuation stripping rules.

#### JA
- **NULL・空文字・未設定の区別**:
  - NULL 入力（文書欠損）、空文字（''）、トークナイズ結果が空配列になる文字列を明確に区別する。
  - トークナイザ設定参照が未設定の場合、黙って空出力するのではなく明示エラーとなるか確認する。
  - 後段検索クエリで空トークン配列と NULL 行を適切に識別する。
- **比較・集計・表示への影響**: 空トークン配列と NULL を同一視するとパイプライン不具合が隠蔽され、処理完了率の集計が歪む。
- **移行・設定変更前の検証手順**: 検証環境で NULL・空文字・記号のみ・通常文をトークナイズし、返却型と要素数を確認する。
- **値欠落時の切り分け**: 想定外に空トークンが増えた場合は、元本文の NULL／空欄有無、適用中のトークナイザ設定、記号除去ルールを確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Use NOT NULL with explicit DEFAULT uuid generation on primary keys so omitted values never become NULL.
  - Distinguish missing UUIDs (SQL NULL) from empty strings ('') when parsing external string inputs.
  - Confirm nil UUID values (all zeros) are not accidentally treated as generated UUIDv7 identifiers.
- **Comparison, Aggregation & Display Impact**: Passing an empty string directly into a uuid column triggers a cast error, whereas SQL NULL bypasses optional lookups and breaks joins if unintended.
- **Pre-Change Verification**: Test staging inserts omitting the ID column (DEFAULT trigger), explicit NULL, empty string, and valid UUIDv7 inputs.
- **Troubleshooting Missing Values**: If inserts fail with invalid-input errors or NULL keys appear, inspect NOT NULL/DEFAULT definitions and client-side empty-string-to-NULL mapping.

#### JA
- **NULL・空文字・未設定の区別**:
  - 主キー列には NOT NULL と明示的な DEFAULT 生成を設定し、省略時に NULL が入らないようにする。
  - 外部文字列入力のパース時に、UUID 欠損（SQL NULL）と空文字（''）を区別する。
  - 全ゼロの nil UUID が誤って生成済み UUIDv7 として混入しないよう確認する。
- **比較・集計・表示への影響**: 空文字を uuid 列へ直接渡すとキャストエラーになり、意図しない SQL NULL は参照・結合の欠落を招く。
- **移行・設定変更前の検証手順**: 検証環境で ID 列省略（DEFAULT 発火）・明示 NULL・空文字・正常 UUIDv7 の各 INSERT をテストする。
- **値欠落時の切り分け**: 不正入力エラーや NULL キーが出た場合は、NOT NULL／DEFAULT 定義およびクライアント側の空文字→NULL 変換有無を確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Verify SQLite NULL values and empty strings ('') stay distinct when queried through PG18 foreign tables.
  - Check behavior when optional columns or target SQLite tables are empty (zero rows).
  - Ensure missing required file-path options on foreign servers fail clearly instead of returning empty sets.
- **Comparison, Aggregation & Display Impact**: Unexpected NULL/empty coercion changes IS NULL filtering, COUNT(col), and JOIN matching between local PostgreSQL tables and SQLite sources.
- **Pre-Change Verification**: Query known NULL, empty-string, and zero-row tables from a staging SQLite file via the foreign table and compare with direct SQLite output.
- **Troubleshooting Missing Values**: If missing values appear where data exists, inspect raw SQLite cell storage classes (NULL vs TEXT ''), foreign-table column types, and WHERE filters.

#### JA
- **NULL・空文字・未設定の区別**:
  - PG18 外部テーブル経由の参照でも、SQLite の NULL と空文字（''）が区別して維持されるか確認する。
  - 任意列または対象 SQLite テーブル自体が 0件の場合の挙動を確認する。
  - 外部サーバーの必須ファイルパス設定が未設定の場合、空結果ではなく明確なエラーとなるか確認する。
- **比較・集計・表示への影響**: 意図しない NULL／空文字変換は、IS NULL 抽出・COUNT(列)・ローカルテーブルとの結合一致に影響する。
- **移行・設定変更前の検証手順**: 検証用 SQLite ファイル内の NULL・空文字・0件テーブルを外部テーブル経由で参照し、SQLite 直接出力と比較する。
- **値欠落時の切り分け**: 値が存在するはずの項目が欠落した場合は、SQLite 側の格納クラス（NULL／TEXT ''）、外部テーブル列型、WHERE 条件を確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish NULL embedding vectors (not yet embedded) from valid stored vectors; never insert zero-filled placeholder vectors unless explicitly designed.
  - Verify how NULL or empty metadata filter attributes behave in hybrid vector queries.
  - Confirm empty search inputs are rejected or short-circuited before executing distance scans.
- **Comparison, Aggregation & Display Impact**: NULL vectors are excluded from similarity distance ordering, while zero-filled placeholders distort neighbor rankings and waste index capacity.
- **Pre-Change Verification**: Run staging top-k and hybrid filtered queries with NULL vectors, missing metadata tags, and empty-result filters to verify clean behavior.
- **Troubleshooting Missing Values**: If expected documents never surface in top-k results, check whether embedding generation left NULL vectors or metadata filters excluded NULL/blank attributes.

#### JA
- **NULL・空文字・未設定の区別**:
  - 未生成の NULL 埋め込みベクトルと有効ベクトルを区別し、明示設計なしに全ゼロの仮ベクトルを入れない。
  - ハイブリッド検索のフィルタ用メタデータ列で NULL や空文字がどう扱われるか確認する。
  - 空の検索入力は距離スキャン前に弾くか早期終了させる。
- **比較・集計・表示への影響**: NULL ベクトルは類似度順序から除外される一方、全ゼロの仮ベクトルは近傍ランキングを歪めインデックス容量も圧迫する。
- **移行・設定変更前の検証手順**: 検証環境で NULL ベクトル・メタデータ欠落・0件フィルタを含む top-k／ハイブリッド検索を確認する。
- **値欠落時の切り分け**: 期待文書が top-k に出ない場合は、埋め込み未生成による NULL 残留か、メタデータフィルタによる NULL／空文字除外かを切り分ける。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **NULL, Empty & Unset Distinction Checks**:
  - Distinguish NULL document text from empty strings ('') and punctuation/stopword-only Chinese text.
  - Verify parsed tsvector results: NULL input stays NULL while blank/stopword-only text produces an empty tsvector.
  - Confirm unset or empty custom dictionary entries do not silently degrade parsing behavior.
- **Comparison, Aggregation & Display Impact**: Empty tsvectors never match keyword searches; mixing NULL and empty strings skews search coverage audits and indexing queues.
- **Pre-Change Verification**: Test staging parsing and keyword search with NULL, empty string, punctuation-only, and normal Chinese sample texts.
- **Troubleshooting Missing Values**: If documents miss expected keyword matches, check source column NULL/empty values, inspect generated tsvector output, and confirm dictionary config.

#### JA
- **NULL・空文字・未設定の区別**:
  - 本文 NULL、空文字（''）、記号・ストップワードのみの中国語テキストを明確に区別する。
  - NULL 入力は NULL tsvector、空白／ストップワードのみは空 tsvector となる挙動を確認する。
  - カスタム辞書設定の未設定や空行が解析挙動を黙って劣化させないか確認する。
- **比較・集計・表示への影響**: 空 tsvector はキーワード検索にヒットせず、NULL と空文字の混在は検索網羅率監査やインデックス再構築キューを歪める。
- **移行・設定変更前の検証手順**: 検証環境で NULL・空文字・記号のみ・通常の中国語サンプル文をパース・検索確認する。
- **値欠落時の切り分け**: 想定キーワードにヒットしない場合は、元列の NULL／空値、生成済み tsvector 内容、辞書設定を確認する。

