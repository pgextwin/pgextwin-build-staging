# Approved 16 Time Zone & Datetime Display Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: Time Zone & Datetime Display Confirmation Cards / タイムゾーン・日時表示確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2033`): `0` overlapping PRs (direct implementation)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Storage, Display & Comparison**:
  - Use timestamptz (UTC-normalized storage) rather than naive timestamp for bucket columns grouping HLL sketches over time.
  - Define explicit UTC or target reporting time zones when aggregating daily or hourly HLL sketches for display.
  - Ensure batch rollup jobs and interactive dashboards apply the same date_trunc time zone parameter.
- **DST & Boundary Checks**: On daylight saving time (DST) transitions, hourly or daily bucket boundaries can produce 23-hour or 25-hour local days; verify whether sketch rollups expect UTC fixed buckets or local calendar days.
- **Pre-Change Verification**: Run rollup union queries in staging across midnight, month-end, and DST spring-forward/fall-back timestamps before changing session or server TimeZone settings.
- **Troubleshooting Steps**: If daily HLL counts shift after a configuration change, compare active TimeZone GUC values, verify bucket column types (timestamp vs timestamptz), and check client date formatting.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - HLL スケッチを時系列バケットで集計する列には、タイムゾーンなし timestamp ではなく timestamptz（UTC 基準格納）を採用する。
  - 日次・時間次スケッチの表示・集計時は、UTC または対象レポート用タイムゾーンを明示的に指定する。
  - バッチ集計ジョブと対話型ダッシュボードで date_trunc のタイムゾーン引数を統一する。
- **夏時間・境界時刻での確認観点**: 夏時間（DST）切替日にはローカル時間の1日が23時間または25時間になりうるため、固定長の UTC バケットかローカル暦日のどちらで集計するか明確にする。
- **移行・設定変更前の検証手順**: サーバーまたはセッションの TimeZone 設定変更前に、検証環境で日付境界・月末・夏時間切替時刻をまたぐ union 集計を確認する。
- **表示時刻のずれ発生時の切り分け**: 設定変更後に日次 HLL 件数がずれた場合は、有効な TimeZone GUC 値、バケット列型（timestamp／timestamptz）、クライアント側の日付変換を確認する。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Storage, Display & Comparison**:
  - Keep timestamp storage in timestamptz (UTC) separately from ICU locale formatting rules used only for display.
  - Verify explicit time zone parameters when converting timestamps into locale-formatted text strings.
  - Avoid storing localized formatted date strings as canonical comparison or sorting keys.
- **DST & Boundary Checks**: Check locale-aware date/time formatting and parsing across DST spring-forward gaps and fall-back ambiguous hours to ensure consistent display labels.
- **Pre-Change Verification**: Format representative UTC, local, midnight, and DST-transition timestamps in staging under each application locale before changing ICU or TimeZone settings.
- **Troubleshooting Steps**: If displayed dates or ordering look off, separate whether the discrepancy comes from the session TimeZone, column type, or ICU locale formatting conventions.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - 日時データの格納は timestamptz（UTC）で行い、表示用の ICU ロケール整形ルールとは分離して扱う。
  - 日時をロケール形式の文字列へ変換する際はタイムゾーン指定を明示する。
  - ロケール整形済みの日付文字列を比較・ソート用の正本キーとして保存しない。
- **夏時間・境界時刻での確認観点**: 夏時間のスキップ時刻・重複時刻をまたぐ日時で、ロケール別の表示ラベルおよびパース結果が一貫しているか確認する。
- **移行・設定変更前の検証手順**: ICU や TimeZone 設定の変更前に、検証環境で UTC・ローカル・日付境界・夏時間切替時刻を各アプリロケールで整形確認する。
- **表示時刻のずれ発生時の切り分け**: 表示時刻や並び順に差異が出た場合は、セッション TimeZone、列型（timestamp／timestamptz）、ICU ロケール書式のどこが原因かを切り分ける。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Storage, Display & Comparison**:
  - Verify how the remote ODBC source represents timestamps (UTC, local time with offset, or naive local time) before mapping foreign table columns.
  - Confirm driver-side and PostgreSQL session TimeZone settings align when reading or filtering datetime columns.
  - Document whether datetime WHERE predicates execute remotely or locally after fetch.
- **DST & Boundary Checks**: Ambiguous fall-back or non-existent spring-forward local times from naive ODBC sources can shift offsets unexpectedly during driver conversion.
- **Pre-Change Verification**: Query known UTC, midnight, and DST-boundary rows through a staging foreign table and compare exact values against the remote ODBC source directly.
- **Troubleshooting Steps**: If remote timestamps shift by fixed hours, compare the remote source clock/time zone, ODBC driver options, PostgreSQL session TimeZone, and column type mapping (timestamp vs timestamptz).

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - 外部テーブル列を定義する前に、リモート ODBC 側が日時を UTC・オフセット付き・タイムゾーンなしのどれで保持するか確認する。
  - 日時列の参照・絞り込み時に、ドライバ側と PostgreSQL セッションの TimeZone 設定が整合しているか確認する。
  - 日時の WHERE 条件がリモート側で評価されるか、取得後ローカルで評価されるかを明確化する。
- **夏時間・境界時刻での確認観点**: タイムゾーンなし日時を返す ODBC 接続先では、夏時間の重複時刻や存在しない時刻の変換時にオフセットがずれる恐れがある。
- **移行・設定変更前の検証手順**: 検証用外部テーブル経由で UTC・日付境界・夏時間境界の既知レコードを参照し、リモート接続元直接参照の値と比較する。
- **表示時刻のずれ発生時の切り分け**: 時刻が一定時間ずれる場合は、リモート側の時刻・タイムゾーン、ODBC ドライバ設定、PostgreSQL セッション TimeZone、列型マッピングを順に確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Storage, Display & Comparison**:
  - Store event timestamps as timestamptz so GraphQL responses serialize unambiguous ISO-8601 values with offsets or UTC markers.
  - Confirm GraphQL input filters include explicit time zone offsets when comparing against timestamptz columns.
  - Ensure API gateway and frontend clients agree on UTC vs local-display conversion responsibility.
- **DST & Boundary Checks**: Verify GraphQL cursor pagination and range filters around DST transition hours and midnight boundaries so rows are neither duplicated nor skipped.
- **Pre-Change Verification**: Run staging GraphQL queries and mutations with explicit UTC, offset, and DST-boundary timestamps, verifying exact round-trip parity with SQL.
- **Troubleshooting Steps**: If displayed timestamps diverge in the UI, isolate whether the offset shifted in the GraphQL client serializer, HTTP payload, session TimeZone, or column type.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - GraphQL 応答でオフセット付き／UTC の曖昧さのない ISO-8601 形式を返すよう、イベント日時は timestamptz で格納する。
  - timestamptz 列に対する GraphQL 入力フィルタでは明示的なタイムゾーンオフセットを付与する。
  - UTC とローカル表示変換の責務を API 層・フロントエンド間で明確に分担する。
- **夏時間・境界時刻での確認観点**: 夏時間切替時刻や日付境界をまたぐ範囲フィルタおよびカーソルページングで、行の重複や欠落が起きないか確認する。
- **移行・設定変更前の検証手順**: 検証環境で UTC・オフセット付き・夏時間境界の日時を使った GraphQL 参照・更新を実行し、SQL 値と往復一致するか確認する。
- **表示時刻のずれ発生時の切り分け**: UI 上の表示時刻がずれた場合は、GraphQL クライアントのシリアライズ、HTTP ペイロード、セッション TimeZone、列型のどこでオフセットが変化したか切り分ける。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Storage, Display & Comparison**:
  - Hashids encode numeric identifiers independent of time zones; apply timestamptz rules to accompanying audit or creation-time columns.
  - Ensure systems correlating hashid tokens with log timestamps share a common UTC reference.
  - Avoid embedding raw local-time integer strings into IDs if cross-timezone ordering is expected.
- **DST & Boundary Checks**: If batch jobs derive numeric IDs or lookup windows from local timestamps, verify DST fall-back/spring-forward transitions do not create overlapping or missing ranges.
- **Pre-Change Verification**: Check staging queries joining hashid-mapped records with time-range filters across midnight and DST boundary timestamps before TimeZone changes.
- **Troubleshooting Steps**: If log correlation around a hashid event appears offset, check whether accompanying timestamps are timestamp vs timestamptz and verify viewer/session TimeZone settings.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - hashids の数値エンコード自体はタイムゾーン非依存だが、付随する作成日時・監査日時列には timestamptz 基準を適用する。
  - hashid トークンとログ時刻を突き合わせるシステム間で共通の UTC 基準を用いる。
  - タイムゾーンをまたぐ順序性を期待する場合、ローカル時刻ベースの数値文字列を ID に埋め込まない。
- **夏時間・境界時刻での確認観点**: バッチ処理がローカル時刻から抽出範囲や数値を算出している場合は、夏時間切替で重複・欠落範囲が生じないか確認する。
- **移行・設定変更前の検証手順**: TimeZone 変更前に、検証環境で hashid 参照テーブルと日付境界・夏時間境界の時間範囲結合クエリを確認する。
- **表示時刻のずれ発生時の切り分け**: hashid 関連ログの突き合わせ時刻がずれた場合は、付随列の型（timestamp／timestamptz）および参照ツール・セッションの TimeZone 設定を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Storage, Display & Comparison**:
  - Store document publish/index timestamps as timestamptz separately from tokenized Chinese text content.
  - Use explicit time zone bounds when combining full-text search filters with date ranges.
  - Verify scheduled dictionary-refresh logs record timestamps with unambiguous UTC or offset notation.
- **DST & Boundary Checks**: Confirm date-filtered document searches and reindexing windows handle midnight and DST boundary transitions cleanly without missing newly ingested documents.
- **Pre-Change Verification**: Run staging full-text searches combined with UTC and local date-range filters across boundary timestamps before altering TimeZone settings.
- **Troubleshooting Steps**: If recently added documents appear missing from time-bounded search results, verify session TimeZone, document timestamp column type, and ingestion clock alignment.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - 文書の公開日時・インデックス日時列は中国語トークン本体と切り離し、timestamptz で格納する。
  - 全文検索フィルタと日付範囲条件を組み合わせる際は、タイムゾーン境界を明示する。
  - 定期的な辞書更新ログの時刻は UTC またはオフセット付きで曖昧さなく記録する。
- **夏時間・境界時刻での確認観点**: 日付境界や夏時間切替をまたぐ期間指定検索および再インデックス対象抽出で、新規投入文書が漏れないか確認する。
- **移行・設定変更前の検証手順**: TimeZone 設定変更前に、検証環境で境界時刻をまたぐ全文検索＋期間指定クエリの抽出件数を確認する。
- **表示時刻のずれ発生時の切り分け**: 直近投入した文書が期間指定検索に出ない場合は、セッション TimeZone、日時列の型、投入元の時刻同期を確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Storage, Display & Comparison**:
  - Require explicit offsets (Z or +/-HH:MM) for date-time string fields validated in JSON payloads whenever cross-timezone interoperability matters.
  - Do not conflate string-format validation inside JSON with PostgreSQL timestamptz normalization when indexing or comparing.
  - Keep accompanying metadata timestamp columns stored as timestamptz.
- **DST & Boundary Checks**: Validate staging JSON payloads with leap/boundary dates, midnight transitions, and DST offset changes (for example winter vs summer offsets) to ensure schemas accept valid offsets.
- **Pre-Change Verification**: Test known-valid UTC (Z), explicit-offset, and malformed date-time JSON payloads against agreed schemas before deploying CHECK constraints.
- **Troubleshooting Steps**: If valid timestamps fail JSON Schema validation or sort unexpectedly, check whether the payload omitted offsets, used non-standard formatting, or relied on local session TimeZone.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - タイムゾーンをまたぐ相互運用が必要な JSON の date-time 文字列項目では、オフセット（Z または +/-HH:MM）の明示を必須とする。
  - JSON 内の形式検証と、PostgreSQL 側の timestamptz 正規化・比較処理を混同しない。
  - 付随するメタデータ日時列は timestamptz で格納する。
- **夏時間・境界時刻での確認観点**: 日付境界・月末・夏時間によるオフセット切替を含む検証 JSON ペイロードで、正当なオフセットが誤拒否されないか確認する。
- **移行・設定変更前の検証手順**: CHECK 制約展開前に、UTC（Z）・オフセット付き・不正形式の各サンプル JSON で合否挙動を確認する。
- **表示時刻のずれ発生時の切り分け**: 妥当な日時が JSON Schema 検証で落ちる／順序がずれる場合は、オフセット欠落、非標準書式、セッション TimeZone 依存の有無を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Storage, Display & Comparison**:
  - Standardize on UTC-normalized timestamps when exporting PostgreSQL timestamptz columns to Parquet on PG18.
  - Document whether naive timestamp columns represent local wall-clock time or UTC before sharing Parquet files downstream.
  - Confirm downstream analytics tools interpret Parquet timestamp logical types consistently with PostgreSQL.
- **DST & Boundary Checks**: Round-trip timestamps around midnight, year-end, and DST spring-forward/fall-back boundaries to verify offsets are preserved accurately.
- **Pre-Change Verification**: Export and re-import a staging sample containing timestamptz and naive timestamp columns under differing session TimeZone settings to confirm predictable behavior.
- **Troubleshooting Steps**: If exported or re-imported times shift by hours, compare source/target session TimeZone, column types (timestamp vs timestamptz), and downstream reader UTC conversion flags.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - PG18 から Parquet へ timestamptz 列を出力する際は、UTC 基準の日時表現へ統一する。
  - タイムゾーンなし timestamp 列を下流へ共有する場合は、ローカル壁時計時刻か UTC かを明記する。
  - 下流の分析ツールが Parquet の timestamp 論理型を PostgreSQL と一貫して解釈するか確認する。
- **夏時間・境界時刻での確認観点**: 日付境界・年末・夏時間切替前後の日時で往復入出力を行い、オフセットや瞬間時刻が維持されるか確認する。
- **移行・設定変更前の検証手順**: 異なるセッション TimeZone 設定下で timestamptz／timestamp 両列を含む検証データの出力・再取り込みを比較確認する。
- **表示時刻のずれ発生時の切り分け**: 入出力後に時刻が数時間ずれた場合は、出力元・取込先のセッション TimeZone、列型、下流リーダーの UTC 変換設定を比較確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Storage, Display & Comparison**:
  - Similarity scoring is independent of time zones; store accompanying event/record timestamps as timestamptz for consistent windowing.
  - Avoid converting timestamps into locale-dependent strings before applying string similarity checks unless explicitly intended.
  - Use explicit UTC or target time zone bounds when restricting similarity searches to recent records.
- **DST & Boundary Checks**: Verify time-windowed deduplication or matching jobs handle midnight and DST transitions without dropping or double-processing boundary records.
- **Pre-Change Verification**: Run staging similarity queries combined with boundary date-range filters before modifying session or server TimeZone settings.
- **Troubleshooting Steps**: If matching candidate sets shift across a time-range boundary, check column types (timestamp vs timestamptz) and active session TimeZone settings.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - 類似度スコア計算自体はタイムゾーン非依存だが、付随するイベント／更新日時列は一貫した期間抽出のため timestamptz で格納する。
  - 明示的な意図がない限り、文字列類似度比較の前に日時をロケール依存文字列へ変換しない。
  - 直近レコードへの絞り込み時には UTC または対象タイムゾーンの境界を明示する。
- **夏時間・境界時刻での確認観点**: 期間指定の名寄せ・照合ジョブで、日付境界や夏時間切替をまたぐレコードの漏れや二重処理が起きないか確認する。
- **移行・設定変更前の検証手順**: TimeZone 設定変更前に、検証環境で境界時刻を含む期間フィルタ付き類似度クエリを確認する。
- **表示時刻のずれ発生時の切り分け**: 時間範囲境界で照合候補が変わった場合は、列型（timestamp／timestamptz）と有効なセッション TimeZone を確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Storage, Display & Comparison**:
  - Record snapshots of kcache cumulative counters in external monitoring stores using UTC timestamptz.
  - Confirm dashboards display query-metric trend lines in the operator's agreed reference time zone.
  - Keep PostgreSQL host clock synchronization healthy so scraped metric deltas stay monotonic.
- **DST & Boundary Checks**: Check monitoring graphs and daily aggregation charts around DST fall-back/spring-forward hours to avoid misreading duplicate or skipped local hour labels.
- **Pre-Change Verification**: Validate staging metric ingestion timestamps across midnight and DST transition boundaries before changing server or dashboard TimeZone settings.
- **Troubleshooting Steps**: If performance spikes appear shifted relative to application logs, compare host clock sync, metric scraper UTC conversion, and dashboard display time zone.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - kcache の累積カウンタ取得スナップショットは、外部監視基盤へ UTC の timestamptz で記録する。
  - ダッシュボード上の時系列表示は運用チーム合意の参照タイムゾーンへ統一する。
  - 取得差分の単調性を保つため、PostgreSQL ホストの時刻同期を維持する。
- **夏時間・境界時刻での確認観点**: 夏時間切替時刻周辺の監視グラフや日次集計で、ローカル時間の重複／欠落ラベルを誤読しないか確認する。
- **移行・設定変更前の検証手順**: サーバーやダッシュボードの TimeZone 変更前に、検証環境で日付境界・夏時間境界のメトリクス取り込み時刻を確認する。
- **表示時刻のずれ発生時の切り分け**: 性能スパイク時刻がアプリログとずれて見える場合は、ホスト時刻同期、コレクターの UTC 変換、ダッシュボード表示タイムゾーンを比較確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Storage, Display & Comparison**:
  - Confirm PG18 repository snapshot timestamps align consistently with PostgreSQL log_timezone settings.
  - Standardize diagnostic report generation and alert timelines on UTC or one documented operations time zone.
  - Ensure Windows host time zone settings do not unexpectedly diverge from PostgreSQL log_timezone.
- **DST & Boundary Checks**: Verify scheduled snapshots and retention cleanups behave predictably across midnight and DST transitions without skipped or duplicated local-hour windows.
- **Pre-Change Verification**: Generate a staging snapshot around simulated boundary/UTC conversions before changing Windows OS time zone or PostgreSQL TimeZone/log_timezone.
- **Troubleshooting Steps**: If snapshot times disagree with server logs or alerts, compare Windows OS time zone, PostgreSQL log_timezone, session TimeZone, and report viewer conversion.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - PG18 上の pg_statsinfo リポジトリのスナップショット時刻と PostgreSQL の log_timezone 設定が整合しているか確認する。
  - 診断レポートおよびアラート時系列は UTC または文書化された単一の運用タイムゾーンに統一する。
  - Windows ホスト側のタイムゾーン設定が log_timezone と意図せず乖離しないよう確認する。
- **夏時間・境界時刻での確認観点**: 日付境界や夏時間切替をまたぐ際も、定期スナップショットや保持クリーンアップが欠落・重複なく動作するか確認する。
- **移行・設定変更前の検証手順**: Windows OS タイムゾーンや PostgreSQL の TimeZone／log_timezone 変更前に、検証環境でスナップショット取得時刻の整合を確認する。
- **表示時刻のずれ発生時の切り分け**: スナップショット時刻がサーバーログやアラートと合わない場合は、Windows OS タイムゾーン、log_timezone、セッション TimeZone、閲覧ツール変換を比較する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Storage, Display & Comparison**:
  - Tokenization outputs themselves are unaffected by time zones; store ingestion and re-tokenization timestamps as timestamptz.
  - Use explicit UTC boundaries when scheduling incremental batch tokenization jobs.
  - Avoid mixing naive local timestamps and UTC values in job-watermark tables.
- **DST & Boundary Checks**: Confirm incremental tokenization watermarks use UTC instants so DST transitions never reprocess or skip documents.
- **Pre-Change Verification**: Run staging incremental batch checks with boundary timestamps before changing TimeZone settings on workers or database sessions.
- **Troubleshooting Steps**: If incremental jobs miss or re-tokenize recent rows, inspect watermark column types (timestamp vs timestamptz) and worker/session TimeZone values.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - トークナイズ出力自体はタイムゾーン非依存だが、取り込み日時・再処理日時は timestamptz で格納する。
  - 差分トークナイズバッチの抽出境界には明示的な UTC を使用する。
  - ジョブのウォーターマーク管理テーブルでローカル日時と UTC を混在させない。
- **夏時間・境界時刻での確認観点**: 夏時間切替時に再処理や処理漏れが起きないよう、差分抽出ウォーターマークは UTC の絶対時刻で管理する。
- **移行・設定変更前の検証手順**: ワーカーや DB セッションの TimeZone 変更前に、検証環境で境界時刻をまたぐ差分バッチ抽出を確認する。
- **表示時刻のずれ発生時の切り分け**: 差分ジョブで直近行の漏れや再処理が発生した場合は、ウォーターマーク列型（timestamp／timestamptz）とワーカー／セッションの TimeZone を確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Storage, Display & Comparison**:
  - UUIDv7 embeds a UTC Unix epoch timestamp independent of PostgreSQL session TimeZone.
  - When extracting or displaying timestamps derived from UUIDv7, explicitly convert to UTC or the intended display time zone.
  - Keep accompanying created_at columns stored as timestamptz to match UUIDv7 UTC semantics.
- **DST & Boundary Checks**: Because UUIDv7 timestamps advance monotonically in UTC epoch time, DST transitions do not reverse ordering or create ambiguous duplicate hours.
- **Pre-Change Verification**: Generate UUIDv7 samples in staging under two different session TimeZone settings and verify embedded timestamps represent the same UTC instant.
- **Troubleshooting Steps**: If extracted UUIDv7 times differ from UI display, check whether the consumer formatted UTC as local time (or vice versa) and confirm host clock synchronization.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - UUIDv7 が内包するタイムスタンプはセッション TimeZone に依存しない UTC 基準の Unix エポック時刻である。
  - UUIDv7 から時刻を抽出・表示する際は、UTC または対象表示タイムゾーンへ明示変換する。
  - 併設する created_at 列も UUIDv7 の UTC 意味論に合わせて timestamptz で格納する。
- **夏時間・境界時刻での確認観点**: UUIDv7 時刻は UTC エポックで単調増加するため、夏時間切替による順序逆転や重複時刻の曖昧さは生じない。
- **移行・設定変更前の検証手順**: 検証環境で異なる2つのセッション TimeZone 下で UUIDv7 を生成し、内包時刻が同一の UTC 瞬間を表すことを確認する。
- **表示時刻のずれ発生時の切り分け**: 抽出時刻と UI 表示が異なる場合は、利用側で UTC とローカル変換を取り違えていないか、またホスト時刻同期が正常かを確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Storage, Display & Comparison**:
  - Confirm the SQLite source convention (ISO-8601 UTC text, offset strings, naive local strings, or Unix epoch numbers) before defining PG18 foreign tables.
  - Verify consistent TimeZone handling when converting SQLite datetime values into PostgreSQL timestamp or timestamptz columns.
  - Avoid mixing local-time and UTC strings inside the same SQLite column.
- **DST & Boundary Checks**: Naive local-time strings stored in SQLite can become ambiguous during DST fall-back hours or invalid during spring-forward gaps when converted into timestamptz.
- **Pre-Change Verification**: Read representative UTC, midnight, and DST-boundary rows from a staging SQLite file via the foreign table and compare against direct SQLite output.
- **Troubleshooting Steps**: If imported SQLite times appear offset, inspect raw stored strings/epochs in SQLite, foreign-table column types, and PostgreSQL session TimeZone.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - PG18 外部テーブル定義前に、SQLite 元データの日時表現規約（ISO-8601 UTC 文字列／オフセット付き／ローカル文字列／Unix エポック）を確認する。
  - SQLite 日時値を PostgreSQL の timestamp／timestamptz 列へ変換する際の TimeZone 整合を確認する。
  - 同一 SQLite 列内でローカル時刻文字列と UTC 文字列を混在させない。
- **夏時間・境界時刻での確認観点**: SQLite 側のタイムゾーンなしローカル文字列は、timestamptz 変換時に夏時間の重複時刻やスキップ時刻で曖昧・不正になりうる。
- **移行・設定変更前の検証手順**: 検証用 SQLite ファイルの UTC・日付境界・夏時間境界行を外部テーブル経由で参照し、SQLite 直接出力と比較する。
- **表示時刻のずれ発生時の切り分け**: 取得時刻がずれた場合は、SQLite に格納された生文字列・エポック値、外部テーブル列型、PostgreSQL セッション TimeZone を確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Storage, Display & Comparison**:
  - Vector distance calculations ignore time zones; store associated metadata timestamps (created/updated/event time) as timestamptz.
  - Pass explicit UTC or offset-aware time bounds when executing hybrid filtered vector searches.
  - Keep ingestion-worker and query-API timestamp serialization aligned on UTC.
- **DST & Boundary Checks**: Verify time-filtered similarity queries and retention cleanups handle midnight and DST transitions cleanly without omitting boundary records.
- **Pre-Change Verification**: Run staging hybrid vector searches with date-range filters spanning midnight and DST boundaries prior to altering TimeZone settings.
- **Troubleshooting Steps**: If expected recent vectors disappear from filtered top-k results, inspect metadata column types (timestamp vs timestamptz) and active session TimeZone.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - ベクトル距離計算自体はタイムゾーン非依存だが、付随メタデータの日時列（作成／更新／イベント時刻）は timestamptz で格納する。
  - ハイブリッド・フィルタ付きベクトル検索で期間条件を渡す際は、UTC またはオフセット付き境界を明示する。
  - 取り込みワーカーと検索 API 間で日時シリアライズ基準（UTC）を統一する。
- **夏時間・境界時刻での確認観点**: 期間フィルタ付き類似検索および保持削除で、日付境界や夏時間切替周辺のレコードが漏れないか確認する。
- **移行・設定変更前の検証手順**: TimeZone 設定変更前に、検証環境で日付境界・夏時間境界をまたぐ期間フィルタ付きベクトル検索を確認する。
- **表示時刻のずれ発生時の切り分け**: 直近ベクトルがフィルタ付き top-k から外れた場合は、メタデータ列型（timestamp／timestamptz）と有効なセッション TimeZone を確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Storage, Display & Comparison**:
  - Store document publish and indexing timestamps as timestamptz separately from parsed Chinese full-text columns.
  - Use explicit time zone bounds when combining zhparser keyword searches with date-range filtering.
  - Log custom dictionary updates with unambiguous UTC or offset-qualified timestamps.
- **DST & Boundary Checks**: Verify date-bounded keyword searches and scheduled reindex jobs handle midnight and DST boundaries without skipping documents.
- **Pre-Change Verification**: Execute staging keyword searches with UTC and local date filters across boundary timestamps before changing TimeZone configuration.
- **Troubleshooting Steps**: If search results differ unexpectedly across a date boundary, compare document timestamp column types, session TimeZone, and client date parsing.

#### JA
- **保存・表示・比較におけるタイムゾーンの扱い**:
  - 文書の公開日時・インデックス日時列は中国語解析列と分離し、timestamptz で格納する。
  - zhparser キーワード検索と日付範囲フィルタを組み合わせる際はタイムゾーン境界を明示する。
  - カスタム辞書更新履歴は UTC またはオフセット付き日時で曖昧さなく記録する。
- **夏時間・境界時刻での確認観点**: 期間指定キーワード検索および定期再インデックス処理で、日付境界や夏時間切替周辺の文書が漏れないか確認する。
- **移行・設定変更前の検証手順**: TimeZone 設定変更前に、検証環境で境界時刻をまたぐ UTC／ローカル期間指定検索を確認する。
- **表示時刻のずれ発生時の切り分け**: 日付境界で検索結果が変わった場合は、文書日時列の型、セッション TimeZone、クライアント側の日付解釈を確認する。

