# Approved 16 String Normalization & Whitespace Handling Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: String Normalization & Whitespace Handling Confirmation Cards / 文字列の正規化・空白処理確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2037`): `0` overlapping PRs (direct implementation)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Trim leading/trailing whitespace and standardize Unicode normalization forms before hashing string keys into HLL sketches.
  - Define whether CRLF vs LF line endings inside text keys should be normalized prior to ingestion.
  - Verify case-folding consistency across upstream producers contributing to the same HLL rollup.
- **Search, Comparison & Display Impact**: HLL treats byte-level differences (such as trailing spaces, CRLF vs LF, or NFC vs NFD) as completely distinct keys, inflating estimated cardinality.
- **Pre-Change Verification**: Hash sample keys with trailing spaces, mixed line endings, and NFC/NFD variants in staging to confirm normalization produces unified counts.
- **Troubleshooting String Mismatches**: If estimated distinct counts suddenly jump after an integration change, compare raw byte representations of incoming keys for whitespace, line endings, or normalization drift.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - 文字列キーを HLL スケッチへ投入する前に、前後空白除去および Unicode 正規化形式の統一を行う。
  - キー文字列内に改行が含まれる場合、CRLF と LF の正規化方針を定める。
  - 同一 HLL 集計へデータを送る上流システム間で大小文字統一ルールを揃える。
- **検索・比較・表示への影響**: HLL は末尾空白・CRLF／LF・NFC／NFD といったバイト単位の差をすべて別キーとして計上するため、推定カーディナリティが膨張しうる。
- **移行・設定変更前の検証手順**: 検証環境で末尾空白・改行混在・NFC／NFD 差異を含むサンプルキーを投入し、正規化後に同一キーとして計上されるか確認する。
- **文字列不一致時の切り分け**: 連携変更後に推定件数が急増した場合は、流入キーの生バイト列を比較し、空白・改行・正規化形式のドリフトを切り分ける。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Standardize Unicode normalization (such as NFC vs NFKC) explicitly for multilingual text handled on PG18.
  - Distinguish regular spaces, non-breaking spaces, and full-width spaces when normalizing user inputs.
  - Confirm consistent CRLF vs LF handling across Windows clients submitting multi-line text.
- **Search, Comparison & Display Impact**: Unnormalized Unicode variants and hidden whitespace cause missed exact matches, duplicate logical records, and unexpected sort grouping under ICU collations.
- **Pre-Change Verification**: Test staging sorting, uniqueness, and lookup queries using NFC/NFD pairs, full-width/half-width spaces, and CRLF/LF multi-line strings.
- **Troubleshooting String Mismatches**: If visually identical strings fail to match or sort separately, inspect code points, normalization forms, non-breaking/full-width spaces, and trailing newlines.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - PG18 上の多言語テキストで Unicode 正規化形式（NFC／NFKC 等）を明示的に統一する。
  - 半角スペース・ノーブレークスペース・全角スペースの扱いを区別・整理する。
  - 複数行テキストを送る Windows クライアント間で CRLF／LF の扱いを統一する。
- **検索・比較・表示への影響**: 未正規化の Unicode 異体表現や不可視空白は、完全一致検索の漏れ・論理重複・ICU 照合順序での並び分離を招く。
- **移行・設定変更前の検証手順**: 検証環境で NFC／NFD ペア・全角／半角空白・CRLF／LF 混在文字列を用い、ソート・一意性・検索結果を確認する。
- **文字列不一致時の切り分け**: 見た目が同じ文字列が一致しない／別位置に並ぶ場合は、コードポイント列、正規化形式、不可視／全角空白、末尾改行を確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Check whether fixed-width remote columns (CHAR) return trailing spaces when read through ODBC foreign tables.
  - Verify Windows CRLF vs LF line-ending preservation across multi-line remote text columns.
  - Confirm Unicode normalization expectations when comparing remote strings against local PostgreSQL tables.
- **Search, Comparison & Display Impact**: Trailing spaces from fixed-width sources or altered line endings break exact JOIN matches, equality filters, and UI diff comparisons.
- **Pre-Change Verification**: Read representative padded, multi-line, and accented/CJK strings through a staging foreign table and compare lengths and raw bytes against the remote source.
- **Troubleshooting String Mismatches**: If foreign-table joins miss expected rows, inspect trailing whitespace padding, CRLF/LF conversions by the ODBC driver, and character normalization.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - リモート側の固定長列（CHAR）が ODBC 外部テーブル経由で末尾空白付きで返るか確認する。
  - 複数行のリモート文字列列で Windows CRLF／LF 改行コードが保持されるか確認する。
  - ローカル PostgreSQL テーブルとの比較時に Unicode 正規化の前提が揃っているか確認する。
- **検索・比較・表示への影響**: 固定長由来の末尾空白や改行コード変化は、完全一致結合・WHERE 抽出・UI 差分比較の不整合を引き起こす。
- **移行・設定変更前の検証手順**: 検証用外部テーブルから空白パディング・複数行・非 ASCII 文字列を取得し、リモート元データと文字長・生バイトを比較する。
- **文字列不一致時の切り分け**: 外部テーブル結合が期待行を取りこぼす場合は、末尾空白パディング、ODBC ドライバの改行変換、文字正規化を確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Define whether input trimming and Unicode normalization happen in the API/application layer or via database constraints/triggers.
  - Ensure JSON-escaped newlines (\n vs \r\n) round-trip consistently between GraphQL clients and PostgreSQL.
  - Avoid silent whitespace mutation on identifiers or free-form text where exact formatting matters.
- **Search, Comparison & Display Impact**: Inconsistent trimming or line-ending normalization creates duplicate lookup keys, mismatched exact filters, and noisy diff updates.
- **Pre-Change Verification**: Execute staging GraphQL mutations and queries with leading/trailing spaces, escaped CRLF/LF, and NFC/NFD inputs, verifying exact SQL storage.
- **Troubleshooting String Mismatches**: If GraphQL equality filters miss existing rows, inspect stored SQL strings for hidden trailing spaces, escaped newline variants, or unnormalized characters.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - 前後空白除去や Unicode 正規化を API／アプリ層と DB 制約・トリガーのどちらで行うか責務を明確にする。
  - GraphQL クライアントと PostgreSQL 間で JSON エスケープ改行（\n と \r\n）が往復一致するか確認する。
  - 書式保持が必要な自由記述や識別子で暗黙の空白加工を行わない。
- **検索・比較・表示への影響**: トリムや改行正規化の不統一は、検索キーの重複・完全一致フィルタの不一致・不要な差分更新を生む。
- **移行・設定変更前の検証手順**: 検証環境で前後空白・CRLF／LF エスケープ・NFC／NFD を含む GraphQL 登録・参照を実行し、SQL 格納値を確認する。
- **文字列不一致時の切り分け**: GraphQL 完全一致フィルタで既存行がヒットしない場合は、格納 SQL 値の末尾空白・改行種別・未正規化文字を確認する。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Trim leading/trailing whitespace and newlines from externally supplied hashid tokens before decoding on PG18.
  - Verify salt and custom alphabet strings contain no unintended trailing newlines or stray spaces when loaded from configuration.
  - Avoid Unicode compatibility transforms that might alter characters inside custom alphabets.
- **Search, Comparison & Display Impact**: A single stray space or trailing newline in a token or salt completely changes encoding output or causes decoding to fail.
- **Pre-Change Verification**: Test staging encode/decode calls with clean tokens, whitespace-padded inputs, and verify config-loaded salt values match byte-for-byte.
- **Troubleshooting String Mismatches**: If valid-looking tokens fail to decode or mismatch client tokens, check for trailing CR/LF in config files, leading/trailing spaces in inputs, and exact salt bytes.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - PG18 で外部入力の hashid トークンをデコードする前に、前後空白・改行を除去する。
  - 設定ファイル等から読み込むソルトや文字集合に意図しない末尾改行・余分な空白が混入しないか確認する。
  - カスタム文字集合を変化させうる Unicode 互換変換を不用意に適用しない。
- **検索・比較・表示への影響**: トークンやソルトに空白・改行が1文字混入するだけで、エンコード結果の完全不一致やデコード失敗が発生する。
- **移行・設定変更前の検証手順**: 検証環境で通常トークンと空白付き入力をテストし、設定経由のソルトがバイト単位で一致していることを確認する。
- **文字列不一致時の切り分け**: 正当に見えるトークンのデコード失敗やクライアント不一致が出た場合は、設定値の末尾 CR/LF・入力前後空白・ソルトの生バイトを確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Ensure custom dictionary files use consistent line endings (LF/CRLF as expected) without stray trailing spaces on entry lines.
  - Verify full-width vs half-width whitespace and punctuation normalization for mixed Chinese/ASCII documents.
  - Check that UTF-8 files edited on Windows do not inject unexpected BOM markers at the start of the first dictionary entry.
- **Search, Comparison & Display Impact**: Stray spaces, BOM bytes, or broken line endings in dictionaries prevent custom terms from matching, degrading tokenization and search recall.
- **Pre-Change Verification**: Parse representative mixed-whitespace, multi-line, and full-width/half-width Chinese sample texts in staging after any dictionary edit.
- **Troubleshooting String Mismatches**: If custom dictionary terms stop matching, inspect raw dictionary bytes for BOM, trailing spaces, CRLF formatting, and term normalization.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - カスタム辞書ファイルの改行コードを一貫させ、各行末尾の余分な空白を防ぐ。
  - 中国語・ASCII 混在文書における全角／半角スペースおよび記号の正規化方針を確認する。
  - Windows エディタ編集時に先頭エントリへ意図しない BOM が混入しないか確認する。
- **検索・比較・表示への影響**: 辞書内の余分な空白・BOM・改行崩れはカスタム語句の認識漏れを引き起こし、分かち書き精度や検索再現率を低下させる。
- **移行・設定変更前の検証手順**: 辞書更新後に、空白混在・複数行・全角／半角混在の検証用中国語サンプルでパース結果を確認する。
- **文字列不一致時の切り分け**: カスタム語句が認識されない場合は、辞書の生バイト列における BOM・行末空白・CRLF 形式・語句の正規化差異を確認する。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Clarify in schemas whether whitespace-only strings satisfy required string properties (using pattern or minLength rules where needed).
  - Standardize newline and trimming rules for string fields before running strict JSON Schema validation.
  - Keep Unicode normalization consistent when validating strings with regex patterns or enum lists.
- **Search, Comparison & Display Impact**: Trailing spaces or unnormalized characters cause enum and pattern checks to reject visually matching payloads; whitespace-only values may slip past minLength alone.
- **Pre-Change Verification**: Test staging JSON payloads containing trailing spaces, whitespace-only strings, CRLF/LF text, and NFC/NFD variants against agreed CHECK constraints.
- **Troubleshooting String Mismatches**: If visually valid JSON strings fail validation, inspect for hidden spaces, newline characters, enum exact-match normalization, and minLength vs pattern rules.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - 空白のみの文字列を必須文字列プロパティで許容するか、スキーマの pattern／minLength 等で明確にする。
  - 厳格な JSON Schema 検証の前に、改行・トリム方針を整理する。
  - 正規表現 pattern や enum 一覧での検証時に Unicode 正規化を一貫させる。
- **検索・比較・表示への影響**: 末尾空白や未正規化文字は enum・pattern 検証の誤拒否を招き、minLength のみでは空白のみの値が通過しうる。
- **移行・設定変更前の検証手順**: CHECK 制約展開前に、末尾空白・空白のみ・CRLF／LF・NFC／NFD を含む検証用 JSON で合否挙動を確認する。
- **文字列不一致時の切り分け**: 見た目が正しい JSON 文字列が拒否された場合は、不可視空白・改行文字・enum 完全一致時の正規化・minLength／pattern 定義を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Preserve leading/trailing whitespace and exact line endings (CRLF vs LF) intentionally during Parquet export and re-import on PG18.
  - Verify Windows file paths passed to Parquet functions contain no stray trailing spaces or newline characters.
  - Confirm upstream/downstream normalization rules agree so exported text strings match analytical joins.
- **Search, Comparison & Display Impact**: Unintended whitespace trimming or newline conversion during file pipelines alters exact string equality and hash/checksum comparisons.
- **Pre-Change Verification**: Round-trip staging rows containing trailing spaces, tabs, CRLF/LF strings, and Unicode variants through Parquet export and re-import.
- **Troubleshooting String Mismatches**: If re-imported strings fail equality checks, compare byte lengths before and after transfer to spot trimming, CRLF/LF shifts, or normalization changes.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - PG18 での Parquet エクスポート・再インポート往復で、前後空白および改行（CRLF／LF）が意図どおり保持されるか確認する。
  - Parquet 関数へ渡す Windows ファイルパスに余分な末尾空白や改行が含まれないか確認する。
  - 分析結合での一致性を保つため、上流・下流で正規化規則を合わせる。
- **検索・比較・表示への影響**: ファイル連携中の意図しないトリムや改行変換は、文字列の完全一致やハッシュ／チェックサム比較を崩す。
- **移行・設定変更前の検証手順**: 末尾空白・タブ・CRLF／LF・Unicode 異体表現を含む検証データで Parquet 往復入出力を確認する。
- **文字列不一致時の切り分け**: 再取り込み後に文字列比較が不一致になった場合は、転送前後のバイト長を比較し、トリム・改行変化・正規化差異を特定する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Normalize whitespace (collapse repeated spaces, trim edges) consistently before passing text to similarity functions.
  - Standardize line breaks (CRLF/LF) and Unicode normalization forms so identical phrases score cleanly.
  - Document whether full-width and half-width characters are normalized prior to matching.
- **Search, Comparison & Display Impact**: Extra spaces, line breaks, or unnormalized Unicode forms lower similarity scores and push true duplicate candidates below matching thresholds.
- **Pre-Change Verification**: Score staging pairs contrasting clean text, double spaces, trailing spaces, CRLF/LF, and NFC/NFD variants before deploying matching logic.
- **Troubleshooting String Mismatches**: If obviously similar strings score unexpectedly low, inspect raw whitespace, newlines, full-width/half-width variants, and normalization pipelines.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - 類似度関数へ渡す前に、連続空白の圧縮や前後空白除去などの空白正規化を一貫して行う。
  - 同一フレーズが安定して高スコアとなるよう、改行（CRLF／LF）と Unicode 正規化形式を統一する。
  - 照合前に全角／半角文字を正規化するかどうか明文化する。
- **検索・比較・表示への影響**: 余分な空白・改行・未正規化文字は類似度スコアを下げ、本来一致すべき候補をしきい値未満へ落としてしまう。
- **移行・設定変更前の検証手順**: 照合ロジック展開前に、通常文・二重空白・末尾空白・CRLF／LF・NFC／NFD ペアのスコアを検証する。
- **文字列不一致時の切り分け**: 明らかに似た文字列のスコアが低い場合は、生空白・改行・全角／半角差異・正規化前処理の有無を確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Recognize that query-text formatting (whitespace and newlines) may be normalized differently across PostgreSQL statement collectors.
  - Do not match monitoring queries solely by raw whitespace-sensitive SQL text strings.
  - Strip unexpected line breaks cleanly when exporting query diagnostics into CSV or spreadsheet logs.
- **Search, Comparison & Display Impact**: Multi-line SQL containing CRLF/LF or varying indentation breaks exact text-based filters and corrupts line-oriented log parsing.
- **Pre-Change Verification**: Inspect staging monitoring outputs for multi-line queries containing tabs and mixed whitespace before finalizing alert-filtering scripts.
- **Troubleshooting String Mismatches**: If monitoring text filters miss target queries, inspect normalized query fingerprints and check for embedded newlines or extra spaces.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - クエリ文面の空白・改行の正規化粒度は収集機構によって異なりうる前提で扱う。
  - 監視対象クエリの特定を、空白に敏感な生 SQL 文字列の完全一致のみに依存させない。
  - 診断ログを CSV 等へ出力する際は、埋め込み改行による列崩れを防ぐ。
- **検索・比較・表示への影響**: CRLF／LF やインデント差を含む複数行 SQL は、文字列完全一致フィルタの取りこぼしや行単位ログ解析の崩れを招く。
- **移行・設定変更前の検証手順**: アラート抽出スクリプト確定前に、タブ・複数行・空白差を含む検証クエリで監視出力形式を確認する。
- **文字列不一致時の切り分け**: 監視テキストフィルタが対象クエリを取りこぼす場合は、正規化後クエリ文面の改行・連続空白の有無を確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Handle multi-line log messages and embedded CRLF/LF safely when querying or exporting PG18 diagnostic views.
  - Ensure report parsers do not trim meaningful whitespace inside SQL diagnostic snippets unintentionally.
  - Standardize line endings when archiving exported text reports on Windows.
- **Search, Comparison & Display Impact**: Unescaped newlines inside diagnostic log entries can split CSV/TSV rows and cause text-based alert parsers to miss context.
- **Pre-Change Verification**: Export a staging diagnostic sample containing multi-line log text and verify downstream viewers parse rows cleanly.
- **Troubleshooting String Mismatches**: If archived reports appear broken or searches miss log text, inspect line-ending formats (CRLF vs LF), quoting/escaping rules, and whitespace trimming.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - PG18 診断ビューの参照・出力時に、複数行ログや埋め込み CRLF／LF を安全に扱う。
  - レポート解析時に SQL 診断抜粋の意味のある空白を意図せず除去しない。
  - Windows 上でテキスト診断レポートを保管する際の改行コードを統一する。
- **検索・比較・表示への影響**: ログ内の未エスケープ改行は CSV／TSV の行崩れを起こし、テキスト監視パーサーの検知漏れを招く。
- **移行・設定変更前の検証手順**: 複数行ログを含む検証サンプルを出力し、下流ビューアーで行崩れなく解析できるか確認する。
- **文字列不一致時の切り分け**: 保管レポートの表示崩れやログ検索漏れが出た場合は、改行形式（CRLF／LF）、引用・エスケープ規則、空白トリム処理を確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Verify how the tokenizer handles leading/trailing spaces, repeated whitespace, tabs, and CRLF/LF line breaks.
  - Confirm Unicode normalization (NFC/NFKC) expectations between ingestion and query-time tokenization.
  - Check full-width vs half-width space handling for multilingual documents.
- **Search, Comparison & Display Impact**: Inconsistent normalization between indexing and query time produces mismatched token sequences, lowering search recall.
- **Pre-Change Verification**: Tokenize staging samples with double spaces, tabs, CRLF/LF, and NFC/NFD variants and compare resulting token outputs.
- **Troubleshooting String Mismatches**: If identical-looking queries miss indexed text, compare tokenization output on raw vs normalized strings and inspect hidden whitespace.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - 前後空白・連続空白・タブ・CRLF／LF 改行に対するトークナイザの分割挙動を確認する。
  - インデックス投入時と検索クエリ時で Unicode 正規化（NFC／NFKC 等）が一致しているか確認する。
  - 多言語文書における全角／半角スペースの扱いを確認する。
- **検索・比較・表示への影響**: 投入時と検索時の正規化不一致はトークン列のズレを生み、検索再現率を低下させる。
- **移行・設定変更前の検証手順**: 検証環境で二重空白・タブ・CRLF／LF・NFC／NFD 差異を含むサンプルをトークナイズし出力を比較する。
- **文字列不一致時の切り分け**: 見た目が同じクエリがヒットしない場合は、生文字列と正規化後文字列のトークナイズ結果を比較し不可視空白を特定する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Trim whitespace and line breaks from externally supplied UUID strings before casting into native uuid columns.
  - Standardize canonical lowercase hyphenated formatting whenever exporting UUIDv7 values as text.
  - Prefer native uuid column storage to avoid text-padding or whitespace discrepancies.
- **Search, Comparison & Display Impact**: Trailing spaces or newlines in text-serialized UUIDs break exact text lookups, while native uuid columns ignore surrounding formatting once cast.
- **Pre-Change Verification**: Test staging parsing of UUID strings with leading/trailing spaces, uppercase/lowercase letters, and newlines before rollout.
- **Troubleshooting String Mismatches**: If UUID string lookups fail, check whether columns are text vs uuid, inspect hidden spaces/newlines, and verify case normalization.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - 外部入力の UUID 文字列をネイティブ uuid 列へキャストする前に、前後空白・改行を除去する。
  - UUIDv7 を文字列出力する際は、小文字・ハイフン付きの標準形式へ統一する。
  - 空白やパディングのズレを防ぐため、可能な限りネイティブ uuid 列で格納する。
- **検索・比較・表示への影響**: text 格納した UUID の末尾空白・改行は完全一致検索を失敗させるが、ネイティブ uuid 型はキャスト後の書式差に強い。
- **移行・設定変更前の検証手順**: 展開前に、前後空白・大文字小文字混在・改行付き UUID 文字列のパース挙動を検証環境で確認する。
- **文字列不一致時の切り分け**: UUID 文字列検索が失敗した場合は、列型が text になっていないか、不可視空白・改行、大小文字統一有無を確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Preserve or normalize leading/trailing spaces explicitly when reading SQLite TEXT columns through PG18 foreign tables.
  - Check CRLF vs LF line endings in multi-line SQLite text values edited by Windows tools.
  - Align Unicode normalization expectations before joining SQLite foreign tables with local PostgreSQL tables.
- **Search, Comparison & Display Impact**: Hidden trailing spaces or line-ending differences prevent exact equality matches and JOINs between SQLite and PostgreSQL rows.
- **Pre-Change Verification**: Query staging SQLite rows containing trailing spaces, tabs, CRLF/LF, and Unicode variants via the foreign table and verify exact character lengths.
- **Troubleshooting String Mismatches**: If foreign-table comparisons fail unexpectedly, inspect raw SQLite text bytes, check for trailing spaces/CR characters, and verify normalization rules.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - PG18 外部テーブル経由で SQLite の TEXT 列を参照する際、前後空白の保持・正規化方針を明示する。
  - Windows ツールで編集された SQLite 複数行テキストの CRLF／LF 改行コードを確認する。
  - ローカル PostgreSQL テーブルと結合する前に Unicode 正規化の前提を合わせる。
- **検索・比較・表示への影響**: 不可視の末尾空白や改行差は、SQLite と PostgreSQL 間の完全一致比較や結合漏れを引き起こす。
- **移行・設定変更前の検証手順**: 末尾空白・タブ・CRLF／LF・Unicode 異体表現を含む検証用 SQLite 行を外部テーブル経由で参照し、文字長を比較する。
- **文字列不一致時の切り分け**: 外部テーブル比較が不一致になった場合は、SQLite 側の生バイト列における末尾空白・CR 文字・正規化差異を確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Apply consistent whitespace trimming, newline normalization, and Unicode normalization to source text before generating embeddings.
  - Keep metadata filter strings normalized identically across ingestion and hybrid search requests.
  - Avoid generating redundant embeddings for documents differing only in trailing whitespace or line endings.
- **Search, Comparison & Display Impact**: Inconsistent preprocessing slightly shifts embedding vectors, while unnormalized metadata strings cause exact pre/post-filters to miss relevant vectors.
- **Pre-Change Verification**: Compare metadata exact-filter matches and similarity results on staging texts with varied whitespace, CRLF/LF, and NFC/NFD forms.
- **Troubleshooting String Mismatches**: If hybrid searches miss expected vectors, inspect metadata strings for stray spaces/newlines and verify upstream text normalization parity.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - 埋め込みベクトル生成前に、元テキストへ一貫した空白トリム・改行正規化・Unicode 正規化を適用する。
  - ハイブリッド検索のメタデータフィルタ文字列も、投入時と検索時で同一規則に正規化する。
  - 末尾空白や改行だけが異なる文書に不要な別ベクトルを生成しないよう整える。
- **検索・比較・表示への影響**: 前処理の不統一は埋め込みベクトルを微妙にずらし、未正規化メタデータは完全一致フィルタの取りこぼしを引き起こす。
- **移行・設定変更前の検証手順**: 空白差・CRLF／LF・NFC／NFD 差異を含む検証データで、メタデータ一致と類似検索結果を確認する。
- **文字列不一致時の切り分け**: ハイブリッド検索で期待ベクトルが出ない場合は、メタデータ文字列の余分な空白・改行および上流前処理の一致を確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Normalization, Whitespace & Newline Checks**:
  - Verify custom dictionary and stopword files have consistent line endings (CRLF/LF), no BOM, and no stray trailing spaces.
  - Clarify full-width vs half-width whitespace and punctuation normalization for Chinese text inputs.
  - Keep Unicode normalization aligned between document indexing and keyword query parsing.
- **Search, Comparison & Display Impact**: Dictionary formatting glitches or inconsistent whitespace/Unicode normalization cause missed term recognition and degraded Chinese full-text search recall.
- **Pre-Change Verification**: Parse representative Chinese samples containing mixed whitespace, line breaks, and full-width/half-width variants in staging before deploying updates.
- **Troubleshooting String Mismatches**: If expected terms fail to match or parse incorrectly, inspect dictionary file bytes (BOM, CRLF, trailing spaces) and input normalization.

#### JA
- **文字列の正規化・前後空白・改行の扱い**:
  - カスタム辞書・ストップワードファイルの改行コード一貫性、BOM 無し、行末余分空白無しを確認する。
  - 中国語入力における全角／半角スペースおよび記号の正規化方針を明確にする。
  - 文書インデックス投入時とキーワード検索パース時で Unicode 正規化を揃える。
- **検索・比較・表示への影響**: 辞書の書式崩れや空白・Unicode 正規化不整合は語句認識漏れを招き、中国語全文検索の再現率を低下させる。
- **移行・設定変更前の検証手順**: 更新展開前に、空白混在・改行・全角／半角差異を含む検証用中国語サンプルでパース結果を確認する。
- **文字列不一致時の切り分け**: 想定語句が一致しない／誤分割される場合は、辞書ファイルの生バイト（BOM・CRLF・行末空白）および入力正規化を確認する。

