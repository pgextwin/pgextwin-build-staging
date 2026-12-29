# Approved 16 Character Encoding & Collation Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: Character Encoding & Collation Confirmation Cards / 文字コード・照合順序確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2032`): `0` overlapping PRs (direct implementation)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm the database encoding and client_encoding match consistently when hashing text keys into HLL sketches.
  - Verify whether input keys are normalized (for example case-folding or Unicode normalization) before hashing.
  - Check that distinct environments migrating sketch tables use identical text representation rules.
- **Comparison, Sorting & Search Impact**: HLL hashes raw byte/character sequences rather than collation equality; two strings that compare equal under a case-insensitive collation can hash as distinct values unless normalized beforehand.
- **Pre-Change Verification**: Hash representative ASCII, accented, and multibyte test keys in staging and compare distinct-count estimates before and after any encoding or client_encoding change.
- **Troubleshooting Steps**: If estimated cardinality shifts unexpectedly after migration, inspect client_encoding settings, check for trailing whitespace or mixed Unicode normalization forms, and verify upstream key generation parity.

#### JA
- **文字コード・照合順序の確認観点**:
  - テキストキーを HLL スケッチへ投入する際、DB 文字コードと client_encoding が一貫しているか確認する。
  - ハッシュ化前に入力キーの正規化（大小文字統一や Unicode 正規化など）が行われているか確認する。
  - スケッチテーブルを移行する環境間で文字列の表現規則が同一であることを確認する。
- **文字列比較・並び順・検索への影響**: HLL は照合順序上の同値性ではなく元のバイト／文字シーケンスをハッシュ化するため、大文字小文字を区別しない照合順序で等しい文字列でも事前正規化がなければ別値として計上されうる。
- **移行・設定変更前の検証手順**: 文字コードや client_encoding の変更前に、ASCII・アクセント付き文字・マルチバイト文字を含む代表キーを検証環境でハッシュ化し推定件数を比較する。
- **文字化け・差異発生時の切り分け**: 移行後に推定カーディナリティが変動した場合は、client_encoding の差異、末尾空白や Unicode 正規化形式の混在、上流キー生成規則の相違を切り分ける。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm the target database uses UTF-8 encoding compatible with the planned ICU locales and rules.
  - Verify explicit collation definitions on text columns and indexes rather than relying on implicit host defaults.
  - Check client_encoding consistency across Windows clients and application drivers.
- **Comparison, Sorting & Search Impact**: Collation choices directly control ORDER BY sorting, range comparisons, unique constraints, and B-tree index ordering across multilingual text.
- **Pre-Change Verification**: Run sorting, equality, and index-lookup checks on mixed-script sample datasets (Latin, CJK, accented characters, punctuation) before changing locale or collation settings.
- **Troubleshooting Steps**: If sort order or uniqueness changes unexpectedly, compare active collation metadata, inspect for locale fallback warnings, check Unicode normalization differences, and verify client_encoding.

#### JA
- **文字コード・照合順序の確認観点**:
  - 対象データベースが、利用予定の ICU ロケール・ルールと整合する UTF-8 エンコーディングであることを確認する。
  - 暗黙の OS 既定値に頼らず、文字列列とインデックスで照合順序定義を明示指定しているか確認する。
  - Windows クライアントおよびアプリドライバ間で client_encoding が一貫しているか確認する。
- **文字列比較・並び順・検索への影響**: 照合順序の選択は、多言語テキストに対する ORDER BY 並び順・範囲比較・一意制約・B-tree インデックス順序に直接影響する。
- **移行・設定変更前の検証手順**: ロケールや照合順序設定を変更する前に、ラテン文字・CJK・アクセント記号・記号が混在するサンプルでソート・同値比較・インデックス検索を検証する。
- **文字化け・差異発生時の切り分け**: 並び順や一意判定が変化した場合は、適用中の照合順序メタデータ比較、ロケールフォールバック警告の確認、Unicode 正規化差異、client_encoding の不一致を順に切り分ける。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Encoding & Collation Checks**:
  - Confirm character encoding alignment between PostgreSQL, the Windows ODBC driver, and the remote data source.
  - Verify wide-character/UTF-8 handling for non-ASCII columns exposed through foreign tables.
  - Check collation assumptions when pushdown filters compare strings on the remote ODBC source.
- **Comparison, Sorting & Search Impact**: Mismatched driver or source encodings cause mojibake, failed conversions, or silent truncation; differing remote vs local collations can yield inconsistent WHERE filtering and ORDER BY results.
- **Pre-Change Verification**: Query representative multibyte, punctuation, and NULL-padded text values through a staging foreign table and compare byte/character fidelity against the source system directly.
- **Troubleshooting Steps**: If garbled text or missing matches appear, inspect ODBC DSN encoding settings, client_encoding, whether filters were pushed down to the remote source, and column character lengths.

#### JA
- **文字コード・照合順序の確認観点**:
  - PostgreSQL、Windows ODBC ドライバ、およびリモート接続先の間で文字コードが整合しているか確認する。
  - 外部テーブル経由で公開される非 ASCII 列のワイド文字／UTF-8 の扱いを確認する。
  - リモート ODBC 側へプッシュダウンされる文字列比較条件で照合順序の前提差がないか確認する。
- **文字列比較・並び順・検索への影響**: ドライバや接続先の文字コード不一致は文字化け・変換エラー・切り詰めを引き起こし、リモートとローカルの照合順序差は WHERE 抽出や ORDER BY 結果の不整合を生む。
- **移行・設定変更前の検証手順**: 検証用外部テーブルからマルチバイト文字・記号・末尾空白を含む代表値を取得し、接続元システム直接参照時の結果と一致するか確認する。
- **文字化け・差異発生時の切り分け**: 文字化けや検索漏れが出た場合は、ODBC DSN の文字コード設定、client_encoding、条件のプッシュダウン有無、列定義の文字長を順に確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm UTF-8 encoding across PostgreSQL, API gateway layers, and GraphQL clients sending JSON payloads.
  - Verify table/column identifier naming and non-ASCII string filter behavior under the database collation.
  - Check how GraphQL string filters map to underlying SQL equality and ordering operators.
- **Comparison, Sorting & Search Impact**: GraphQL filter comparisons and cursor ordering reflect underlying column collations; mismatched JSON/HTTP encoding corrupts non-ASCII arguments and returned values.
- **Pre-Change Verification**: Execute staging GraphQL queries and mutations containing non-ASCII text, emojis, and special symbols, confirming round-trip integrity against raw SQL.
- **Troubleshooting Steps**: If GraphQL returns unexpected ordering or garbled text, isolate whether corruption occurs in the HTTP/JSON client encoding, client_encoding, or column collation behavior.

#### JA
- **文字コード・照合順序の確認観点**:
  - PostgreSQL、API ゲートウェイ層、GraphQL クライアント間で JSON ペイロードの UTF-8 表現が一貫しているか確認する。
  - DB 照合順序下でのテーブル／列識別子および非 ASCII 文字列フィルタの挙動を確認する。
  - GraphQL 文字列フィルタが下位 SQL のどの比較・並び替え演算子へ対応付くか確認する。
- **文字列比較・並び順・検索への影響**: GraphQL のフィルタ比較やカーソル順序は下位列の照合順序に依存し、JSON／HTTP 層の文字コード不一致は非 ASCII 引数や応答の破損を引き起こす。
- **移行・設定変更前の検証手順**: 検証環境で非 ASCII 文字・絵文字・特殊記号を含む GraphQL 参照・更新を実行し、下位 SQL の直接結果と往復一致するか確認する。
- **文字化け・差異発生時の切り分け**: 並び順のズレや文字化けが出た場合は、HTTP／JSON クライアントの文字コード、client_encoding、列の照合順序設定のどこで差異が生じたか切り分ける。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm configured salt and custom alphabet strings use consistent character sets between PG18 and application clients.
  - Verify encoded hashid tokens remain ASCII-safe (or explicitly agreed) for URLs and downstream systems.
  - Check case-sensitivity rules on columns storing hashid tokens so uppercase and lowercase characters stay distinct.
- **Comparison, Sorting & Search Impact**: Hashids are typically case-sensitive; using a case-insensitive collation on lookup columns or unique indexes can cause distinct encoded tokens to collide during comparisons or lookups.
- **Pre-Change Verification**: Encode and decode representative IDs in staging using both database and client libraries, verifying exact case-sensitive lookup behavior on indexed columns.
- **Troubleshooting Steps**: If valid tokens fail to decode or collide in lookups, compare salt/alphabet bytes, check column collation case-sensitivity, and inspect client_encoding conversion.

#### JA
- **文字コード・照合順序の確認観点**:
  - ソルトおよびカスタム文字集合が PG18 とアプリ側クライアントライブラリ間で同一文字セットであることを確認する。
  - 生成された hashid トークンが URL や下流システム向けに ASCII 安全（または合意済み形式）であることを確認する。
  - hashid 格納列で英大文字・小文字が区別される照合順序になっているか確認する。
- **文字列比較・並び順・検索への影響**: hashids は一般に大文字・小文字を区別するため、検索列や一意インデックスに大文字小文字非区別の照合順序を使うと別トークン同士が衝突しうる。
- **移行・設定変更前の検証手順**: 検証環境で DB とクライアント双方のライブラリで代表 ID を往復変換し、インデックス列上で大文字・小文字を区別した検索が成り立つか確認する。
- **文字化け・差異発生時の切り分け**: デコード失敗や検索衝突が起きた場合は、ソルト／文字集合のバイト一致、列の照合順序（大小文字区別）、client_encoding 変換を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Encoding & Collation Checks**:
  - Confirm the database encoding is UTF-8 and custom dictionary files are saved cleanly in UTF-8 without unexpected BOM or corruption.
  - Verify client_encoding consistency when inserting Chinese documents and executing search queries.
  - Check line-ending and whitespace handling when editing custom dictionaries on Windows.
- **Comparison, Sorting & Search Impact**: Tokenization depends directly on valid UTF-8 sequences; invalid encoding or dictionary corruption splits words inaccurately, breaking full-text matches and ranking.
- **Pre-Change Verification**: Tokenize representative Chinese phrases, traditional/simplified samples, and mixed CJK/ASCII text in staging before updating dictionaries or migrating environments.
- **Troubleshooting Steps**: If garbled tokens or missing search hits occur, validate dictionary file encoding (UTF-8), confirm client_encoding, check for Windows encoding conversion (for example legacy code pages), and re-test raw tokenization.

#### JA
- **文字コード・照合順序の確認観点**:
  - データベース文字コードが UTF-8 であり、カスタム辞書ファイルも意図しない BOM や破損のない UTF-8 で保存されているか確認する。
  - 中国語文書の投入時および検索クエリ実行時に client_encoding が一貫しているか確認する。
  - Windows 上でカスタム辞書を編集する際の改行コード・空白の扱いを確認する。
- **文字列比較・並び順・検索への影響**: トークナイズ処理は正しい UTF-8 バイト列を前提とするため、文字コード不整合や辞書破損があると誤分割が生じ、全文検索のヒット率やランキングが崩れる。
- **移行・設定変更前の検証手順**: 辞書更新や環境移行の前に、検証環境で代表的な中国語フレーズ・簡体字／繁体字・CJK／ASCII 混在文のトークナイズを確認する。
- **文字化け・差異発生時の切り分け**: トークンの文字化けや検索漏れが出た場合は、辞書ファイルの UTF-8 妥当性、client_encoding、Windows 側のレガシーコードページ変換混入の有無を確認し、単体トークナイズを再検証する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm PostgreSQL and all writing clients exchange JSON payloads consistently in UTF-8.
  - Verify Unicode escape sequences and non-ASCII property values behave consistently across json vs jsonb inputs.
  - Check string pattern/length constraints with multibyte characters so character counts match schema expectations.
- **Comparison, Sorting & Search Impact**: Encoding mismatches cause JSON parse failures or rejected valid payloads; byte-vs-character assumptions can trigger unexpected schema validation failures on multibyte text.
- **Pre-Change Verification**: Validate staging JSON payloads containing multibyte characters, accented letters, and escaped sequences against representative schemas before rolling out CHECK constraints.
- **Troubleshooting Steps**: If valid non-ASCII payloads are rejected, inspect client_encoding, verify raw bytes before JSON parsing, check normalization differences, and confirm schema pattern behavior.

#### JA
- **文字コード・照合順序の確認観点**:
  - PostgreSQL と全書き込みクライアント間で JSON ペイロードが UTF-8 で一貫して送受信されているか確認する。
  - json／jsonb 入力間で Unicode エスケープや非 ASCII 値の扱いに差異がないか確認する。
  - マルチバイト文字を含む文字列の長さ・パターン制約がスキーマ期待と一致するか確認する。
- **文字列比較・並び順・検索への影響**: 文字コード不一致は JSON パースエラーや正常ペイロードの誤拒否を引き起こし、バイト長と文字数の前提差もマルチバイト検証失敗の原因となる。
- **移行・設定変更前の検証手順**: CHECK 制約展開前に、マルチバイト文字・アクセント記号・エスケープシーケンスを含む検証用 JSON で合否挙動を確認する。
- **文字化け・差異発生時の切り分け**: 妥当な非 ASCII ペイロードが拒否された場合は、client_encoding、パース前の生バイト列、Unicode 正規化差異、スキーマ内のパターン定義を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm exported string columns preserve UTF-8 encoding cleanly inside Parquet files on PG18.
  - Verify non-ASCII file paths on Windows behave predictably under service account locale settings.
  - Check collation expectations when re-imported Parquet text columns are compared or indexed in PostgreSQL.
- **Comparison, Sorting & Search Impact**: Parquet stores UTF-8 strings without PostgreSQL collation metadata; re-imported columns inherit target table collations, which can shift sorting or equality behavior across databases.
- **Pre-Change Verification**: Run an export/re-import round-trip on staging rows containing multibyte text, symbols, and special whitespace, verifying exact character fidelity.
- **Troubleshooting Steps**: If imported text appears garbled or fails equality checks, verify source/target DB encoding, check Windows file-path encoding, and compare target column collation definitions.

#### JA
- **文字コード・照合順序の確認観点**:
  - PG18 から出力した Parquet ファイル内で文字列列の UTF-8 エンコーディングが維持されているか確認する。
  - Windows 環境で非 ASCII 文字を含むファイルパスがサービスアカウントのロケール下で安定動作するか確認する。
  - 再取り込み後の Parquet 文字列列に対する比較・インデックス作成時の照合順序前提を確認する。
- **文字列比較・並び順・検索への影響**: Parquet は PostgreSQL の照合順序メタデータを保持しないため、再取り込み先の列照合順序が異なるとソート順や同値比較結果が変化しうる。
- **移行・設定変更前の検証手順**: マルチバイト文字・記号・特殊空白を含む検証データでエクスポート／再インポート往復を行い、文字の完全一致を確認する。
- **文字化け・差異発生時の切り分け**: 取り込み後に文字化けや比較不一致が出た場合は、出力元／取り込み先の DB 文字コード、Windows パスの文字扱い、取り込み先列の照合順序設定を確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Encoding & Collation Checks**:
  - Confirm database encoding and client_encoding match consistently across strings passed to similarity functions.
  - Verify whether chosen similarity metrics operate on characters vs bytes for multibyte scripts.
  - Check case-folding and Unicode normalization assumptions before comparing user-entered strings.
- **Comparison, Sorting & Search Impact**: Byte-level vs character-level handling and case/normalization differences can substantially alter similarity scores and candidate rankings on non-ASCII text.
- **Pre-Change Verification**: Score curated ASCII, accented, and multibyte comparison pairs in staging before changing encodings, locales, or normalization pipelines.
- **Troubleshooting Steps**: If similarity rankings drift after a change, inspect client_encoding, compare raw character normalization forms, and verify whether inputs contain unexpected full-width/half-width variants.

#### JA
- **文字コード・照合順序の確認観点**:
  - 類似度関数へ渡す文字列について DB 文字コードと client_encoding が一貫しているか確認する。
  - 採用する類似度関数がマルチバイト文字を文字単位・バイト単位のどちらで扱うか確認する。
  - ユーザー入力比較前の大小文字変換および Unicode 正規化の前提を確認する。
- **文字列比較・並び順・検索への影響**: バイト単位と文字単位の差、および大小文字・正規化の違いは、非 ASCII テキストの類似度スコアや候補順位を大きく変える要因になる。
- **移行・設定変更前の検証手順**: 文字コード・ロケール・正規化手順の変更前に、ASCII・アクセント付き・マルチバイト比較ペアでスコアと順位を検証する。
- **文字化け・差異発生時の切り分け**: 変更後に類似度順位が揺らいだ場合は、client_encoding、正規化形式の差異、全角／半角バリアント混入の有無を切り分ける。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Encoding & Collation Checks**:
  - Confirm monitoring clients connect with UTF-8 client_encoding when reading query statistics views containing non-ASCII SQL.
  - Verify log exporters and dashboards handle multibyte characters in database or role names cleanly.
  - Check that collation settings do not affect numeric resource metric comparisons.
- **Comparison, Sorting & Search Impact**: Encoding mismatches in monitoring consumers only distort displayed query text or labels, while underlying numeric resource counters remain unaffected.
- **Pre-Change Verification**: Query kcache views from the staging monitoring tool using sample queries that include non-ASCII comments or identifiers to verify clean rendering.
- **Troubleshooting Steps**: If query text appears garbled in dashboards, verify client_encoding on the monitoring connector and confirm downstream log/UI UTF-8 decoding.

#### JA
- **文字コード・照合順序の確認観点**:
  - 非 ASCII 文字を含む SQL 統計ビューを参照する監視クライアントが UTF-8 の client_encoding で接続しているか確認する。
  - ログ出力先やダッシュボードが DB 名・ロール名のマルチバイト文字を破損なく扱えるか確認する。
  - 照合順序設定が数値リソースメトリクス比較へ影響しないことを確認する。
- **文字列比較・並び順・検索への影響**: 監視側の文字コード不一致はクエリ文面やラベル表示の文字化けに留まり、下位の数値リソースカウンタ自体には影響しない。
- **移行・設定変更前の検証手順**: 検証環境の監視ツールから、非 ASCII コメントや識別子を含むサンプルクエリを実行した状態でビュー表示が正常か確認する。
- **文字化け・差異発生時の切り分け**: ダッシュボード上のクエリ文が文字化けする場合は、監視接続の client_encoding と下流ログ／UI 側の UTF-8 デコード設定を確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm PG18 repository database encoding aligns with PostgreSQL server log encoding.
  - Verify Windows console/file viewers read exported diagnostic reports as UTF-8 when non-ASCII entries exist.
  - Check client_encoding used by scheduled snapshot reporting tools.
- **Comparison, Sorting & Search Impact**: Mismatched log and repository encodings can produce garbled diagnostic messages or search mismatches when filtering snapshot logs by text.
- **Pre-Change Verification**: Emit a harmless staging test log entry with non-ASCII characters, trigger a snapshot, and confirm readable storage and retrieval from repository views.
- **Troubleshooting Steps**: If alert or diagnostic messages appear garbled, compare PostgreSQL log encoding, repository database encoding, and viewer/client_encoding settings.

#### JA
- **文字コード・照合順序の確認観点**:
  - PG18 上のリポジトリ DB 文字コードと PostgreSQL サーバーログ文字コードが整合しているか確認する。
  - 非 ASCII エントリを含む診断レポートを Windows のコンソール／エディタで UTF-8 として正しく閲覧できるか確認する。
  - 定期スナップショット参照ツールが使用する client_encoding を確認する。
- **文字列比較・並び順・検索への影響**: ログ文字コードとリポジトリ文字コードが不一致だと、診断メッセージの文字化けやテキスト検索フィルタの取りこぼしが生じうる。
- **移行・設定変更前の検証手順**: 検証環境で非 ASCII 文字を含む無害なテストログを出力してスナップショットを取得し、リポジトリビューで正しく参照できるか確認する。
- **文字化け・差異発生時の切り分け**: アラート・診断メッセージが文字化けする場合は、PostgreSQL ログ文字コード、リポジトリ DB 文字コード、閲覧ツール／client_encoding を比較確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm input corpora, database encoding, and tokenizer dictionary/model files align consistently on UTF-8.
  - Verify client_encoding parity across batch ingestion pipelines and interactive search clients.
  - Check whether case-folding or Unicode normalization occurs inside the tokenizer or upstream application.
- **Comparison, Sorting & Search Impact**: Invalid UTF-8 sequences or inconsistent normalization alter token IDs and boundaries, directly impacting downstream search recall and ranking.
- **Pre-Change Verification**: Tokenize representative multilingual and punctuation-heavy sample sentences in staging and inspect output determinism before changing encoding or config.
- **Troubleshooting Steps**: If token outputs change unexpectedly or show garbled segments, check raw input encoding, dictionary file UTF-8 validity, normalization rules, and client_encoding.

#### JA
- **文字コード・照合順序の確認観点**:
  - 入力コーパス・DB 文字コード・トークナイザ辞書／モデルファイルが UTF-8 で一貫しているか確認する。
  - バッチ取り込みパイプラインと対話型検索クライアント間で client_encoding が揃っているか確認する。
  - 大小文字変換や Unicode 正規化をトークナイザ側・アプリ側のどちらで行うか整理する。
- **文字列比較・並び順・検索への影響**: 不正な UTF-8 バイト列や正規化不整合はトークン ID や境界を変化させ、後段の検索再現率・ランキングへ直接影響する。
- **移行・設定変更前の検証手順**: 文字コードや設定変更前に、多言語および記号を多く含む代表文を検証環境でトークナイズし、出力の決定論性を確認する。
- **文字化け・差異発生時の切り分け**: トークン出力が変化・文字化けした場合は、元データの文字コード、辞書ファイルの UTF-8 妥当性、正規化規則、client_encoding を順に確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Encoding & Collation Checks**:
  - Verify UUIDv7 values are stored using PostgreSQL's native uuid type rather than text where feasible.
  - If UUID strings are exported or serialized into text columns, confirm consistent lowercase/canonical formatting across clients.
  - Check collation assumptions only where text-typed columns hold stringified UUIDs.
- **Comparison, Sorting & Search Impact**: Native uuid comparisons and ordering are unaffected by text collation; text-typed UUID columns can behave differently under non-standard collations or mixed casing.
- **Pre-Change Verification**: Confirm staging tables use native uuid columns where possible, or validate canonical lowercase formatting and sorting parity on text-serialized outputs.
- **Troubleshooting Steps**: If UUID string lookups fail or sort unexpectedly, check whether the column is text instead of uuid, inspect uppercase/lowercase mismatch, and verify whitespace trimming.

#### JA
- **文字コード・照合順序の確認観点**:
  - 可能な限り UUIDv7 値を text 型ではなく PostgreSQL ネイティブの uuid 型で格納しているか確認する。
  - 外部連携や text 列へシリアライズする場合は、小文字・標準フォーマットがクライアント間で一貫しているか確認する。
  - 文字列化した UUID を保持する text 列がある場合のみ照合順序の前提を確認する。
- **文字列比較・並び順・検索への影響**: ネイティブ uuid 型の比較・順序はテキスト照合順序の影響を受けないが、text 型に格納した場合は照合順序や大小文字混在で挙動が変わる可能性がある。
- **移行・設定変更前の検証手順**: 検証テーブルでネイティブ uuid 型利用の有無、または text 出力時の小文字正規化と並び順一致を確認する。
- **文字化け・差異発生時の切り分け**: UUID 文字列検索の失敗や順序ズレが起きた場合は、列型が text になっていないか、大小文字の不一致、前後空白の混入を確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm the source SQLite database uses UTF-8 encoding matching the PG18 target database.
  - Verify non-ASCII SQLite file paths on Windows resolve cleanly under the PostgreSQL service account.
  - Check collation differences between SQLite (for example NOCASE/BINARY) and PostgreSQL column collations.
- **Comparison, Sorting & Search Impact**: Encoding mismatches cause garbled text across foreign tables, and differing SQLite vs PostgreSQL collations affect equality, LIKE, and ORDER BY results depending on pushdown.
- **Pre-Change Verification**: Read representative multibyte, accented, and mixed-case text rows through a staging foreign table and compare directly with the SQLite source.
- **Troubleshooting Steps**: If garbled characters or inconsistent filtering appear, verify SQLite text encoding, client_encoding, file-path character handling, and local-vs-remote collation rules.

#### JA
- **文字コード・照合順序の確認観点**:
  - 参照元 SQLite データベースの文字コード（UTF-8）が PG18 側と一致しているか確認する。
  - Windows 上で非 ASCII 文字を含む SQLite ファイルパスが PostgreSQL サービスアカウント下で正常に解決されるか確認する。
  - SQLite 側（NOCASE／BINARY 等）と PostgreSQL 列の照合順序差異を確認する。
- **文字列比較・並び順・検索への影響**: 文字コード不一致は外部テーブル越しの文字化けを招き、照合順序差はプッシュダウン有無に応じて同値比較・LIKE・ORDER BY 結果のズレを生む。
- **移行・設定変更前の検証手順**: 検証用外部テーブルからマルチバイト文字・アクセント記号・大小文字混在行を取得し、SQLite 直接参照の結果と比較する。
- **文字化け・差異発生時の切り分け**: 文字化けや抽出結果の不整合が出た場合は、SQLite 側の文字コード、client_encoding、ファイルパスの文字扱い、ローカル／リモート照合順序規則を切り分ける。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Encoding & Collation Checks**:
  - Confirm text sent to external embedding pipelines uses consistent UTF-8 encoding and normalization before vector generation.
  - Verify metadata text columns used in filtered vector queries declare the intended database encoding and collation.
  - Check client_encoding parity across ingestion workers and search APIs.
- **Comparison, Sorting & Search Impact**: Vector math itself ignores text collations, but corrupted source text degrades embeddings, and metadata-column collations govern pre/post-filtering in hybrid queries.
- **Pre-Change Verification**: Compare metadata filtering and top-k results on staging multilingual records before changing database encoding, collation, or upstream text preprocessing.
- **Troubleshooting Steps**: If filtered vector searches miss expected records or quality drops, inspect source text UTF-8 integrity, check metadata column collations, and verify client_encoding.

#### JA
- **文字コード・照合順序の確認観点**:
  - 埋め込みベクトル生成前に、外部パイプラインへ渡すテキストの UTF-8 文字コードと正規化が一貫しているか確認する。
  - フィルタ付きベクトル検索で使うメタデータ文字列列が意図する文字コード・照合順序か確認する。
  - 取り込みワーカーと検索 API 間で client_encoding が揃っているか確認する。
- **文字列比較・並び順・検索への影響**: ベクトル演算自体は照合順序の影響を受けないが、元テキスト破損は埋め込み品質を低下させ、メタデータ列の照合順序はハイブリッド検索の絞り込み結果に影響する。
- **移行・設定変更前の検証手順**: 文字コード・照合順序・前処理変更前に、多言語の検証レコードでメタデータフィルタ付き top-k 検索結果を確認する。
- **文字化け・差異発生時の切り分け**: 期待レコードの取りこぼしや品質低下が出た場合は、元テキストの UTF-8 妥当性、メタデータ列の照合順序、client_encoding を順に確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Encoding & Collation Checks**:
  - Confirm database encoding is UTF-8 and custom dictionary/stopword files are strictly UTF-8 without legacy code-page corruption.
  - Verify client_encoding consistency across ingestion jobs and search clients handling Chinese text.
  - Check Windows editor/deployment tooling does not silently re-encode dictionary files on copy.
- **Comparison, Sorting & Search Impact**: Incorrect UTF-8 handling corrupts Chinese segmentation, causing missing full-text matches, garbled tsquery tokens, and degraded search ranking.
- **Pre-Change Verification**: Test parsing and keyword search on representative Chinese, mixed-language, and punctuated sample texts in staging prior to dictionary or locale changes.
- **Troubleshooting Steps**: If garbled tokens or missing matches appear, verify dictionary file encoding, confirm UTF-8 client_encoding, check deployment copy tools, and test direct parser output.

#### JA
- **文字コード・照合順序の確認観点**:
  - DB 文字コードが UTF-8 であり、カスタム辞書・ストップワードファイルがレガシーコードページ混入のない UTF-8 であるか確認する。
  - 中国語テキストを扱う投入ジョブと検索クライアント間で client_encoding が一貫しているか確認する。
  - Windows のエディタや配布ツールによるコピー時に辞書ファイルが別文字コードへ再変換されないか確認する。
- **文字列比較・並び順・検索への影響**: UTF-8 の扱い誤りは中国語分かち書きを破損させ、全文検索漏れ・tsquery トークン文字化け・検索ランキング低下を引き起こす。
- **移行・設定変更前の検証手順**: 辞書・ロケール変更前に、検証環境で中国語・多言語混在・記号付きサンプル文のパースとキーワード検索を検証する。
- **文字化け・差異発生時の切り分け**: トークンの文字化けや検索漏れが出た場合は、辞書ファイルの文字コード、UTF-8 client_encoding、配布ツールの自動変換有無、単体パース結果を確認する。

