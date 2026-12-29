# Approved 16 Regex & Pattern Matching Confirmation Cards (EN/JA v1)

> **PRE-PUBLICATION STAGING DRAFT** — Not formally included, published, signed, or merged.
> Author / 担当表記: GeminiアプリTask担当
> Theme: Regex & Pattern Matching Confirmation Cards / 正規表現・パターンマッチ確認カード
> Coverage: 16 approved extensions × EN/JA = **32 units** (`ready EN 16 / JA 16`, `placeholders: 0`)
> Overlap Check (`#1945`–`#2038`): `0` overlapping PRs (direct implementation)

## Extension Cards (EN / JA)

### 1. `hll` (`2.21` — PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Anchor regex filters (^...$) explicitly when matching HLL group keys or partition labels so partial matches do not merge unrelated buckets.
  - Escape literal dots, brackets, and backslashes in key-extraction patterns before hashing strings into HLL sketches.
  - Standardize case-sensitivity flags when applying regex replacement or extraction prior to HLL aggregation.
- **Search, Comparison & Display Impact**: Unanchored or unescaped extraction patterns map distinct source values into wrong buckets or merge unrelated keys, skewing estimated cardinality.
- **Pre-Change Verification**: Run regex extraction and replacement tests on representative staging keys (with metacharacters, mixed case, and near-duplicates) before changing HLL rollup jobs.
- **Troubleshooting Non-Matches / Unexpected Matches**: If bucket counts look inflated or collapsed, inspect extracted key samples against raw inputs, check anchors (^/$), case flags, and escaping.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - HLL の集計キーやグループ名抽出では、部分一致で別バケットが混ざらないようアンカー（^...$）を明示する。
  - ハッシュ化前のキー抽出パターンで、ドット・括弧・バックスラッシュ等のメタ文字を適切にエスケープする。
  - HLL 集計前の正規表現置換・抽出で大文字小文字の区別フラグを統一する。
- **検索・比較・表示への影響**: アンカー欠落やエスケープ漏れは別々の元値を誤バケットへ寄せたり結合させたりし、推定カーディナリティを歪める。
- **移行・設定変更前の検証手順**: HLL 集計ジョブ変更前に、メタ文字・大小文字混在・近似重複を含む検証キーで抽出・置換結果を確認する。
- **一致しない／想定外に一致する場合の切り分け**: バケット件数が急増／減少した場合は、元入力と抽出キーを比較し、アンカー（^/$）・大小文字フラグ・エスケープを確認する。

### 2. `icu_ext` (`1.11.0` — PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Verify regex character classes and case-insensitive flags behave as intended on multilingual text under PG18 ICU locales.
  - Use explicit anchors (^...$) and escaping when mixing LIKE/ILIKE wildcards (%/_) with regex patterns.
  - Confirm regex replacement and capture groups preserve Unicode characters cleanly without corrupting multibyte sequences.
- **Search, Comparison & Display Impact**: Ambiguous character classes or mismatched case-folding rules shift partial vs full matches and produce inconsistent extraction or UI highlighting.
- **Pre-Change Verification**: Execute staging pattern tests with accented Latin, CJK, punctuation, and regex metacharacters under the target ICU collation and locale.
- **Troubleshooting Non-Matches / Unexpected Matches**: If multilingual strings fail to match or over-match, inspect active collation/locale, regex flags, character-class definitions, and escaping.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - PG18 ICU ロケール下での多言語テキストに対し、文字クラスと大小文字無視フラグが期待どおり動くか確認する。
  - LIKE／ILIKE ワイルドカード（%／_）と正規表現を使い分ける際は、アンカー（^...$）とエスケープを明示する。
  - 正規表現置換やキャプチャグループがマルチバイト文字を破損しないか確認する。
- **検索・比較・表示への影響**: 文字クラスの曖昧さや大小文字畳み込み規則の差は、部分一致／完全一致のズレや抽出・表示ハイライトの不整合を招く。
- **移行・設定変更前の検証手順**: 検証環境でアクセント付き文字・CJK・記号・メタ文字を含むサンプルを使い、対象 ICU 照合順序下のパターン一致を確認する。
- **一致しない／想定外に一致する場合の切り分け**: 多言語文字列がマッチしない／過剰にマッチする場合は、適用ロケール／照合順序、正規表現フラグ、文字クラス定義、エスケープを確認する。

### 3. `odbc_fdw` (`0.5.2.3 (rev 2)` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Confirm whether LIKE/ILIKE/regex predicates execute locally in PostgreSQL or push down to the remote ODBC source with different dialect rules.
  - Escape literal % and _ characters explicitly when matching foreign-table text columns via LIKE.
  - Account for trailing spaces on fixed-width remote columns when writing anchored regex patterns (^...$).
- **Search, Comparison & Display Impact**: Differing remote vs local wildcard escaping and case-sensitivity cause missed rows or false matches across foreign-table queries.
- **Pre-Change Verification**: Test staging foreign-table queries containing %, _, regex metacharacters, mixed case, and trailing spaces against expected remote rows.
- **Troubleshooting Non-Matches / Unexpected Matches**: If foreign-table pattern searches disagree with the remote system, inspect pushdown behavior, wildcard escaping, case-sensitivity, and trailing whitespace.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - LIKE／ILIKE／正規表現条件が PostgreSQL ローカルで実行されるか、方言差のあるリモート ODBC 側へプッシュダウンされるか確認する。
  - 外部テーブルの文字列検索でリテラルの % や _ を扱う際は明示的にエスケープする。
  - 固定長リモート列の末尾空白を考慮して、アンカー付き正規表現（^...$）を作成する。
- **検索・比較・表示への影響**: リモートとローカルのワイルドカード・エスケープ・大小文字区別の差は、外部テーブル検索での取りこぼしや誤一致を招く。
- **移行・設定変更前の検証手順**: 検証用外部テーブルで %・_・メタ文字・大小文字混在・末尾空白を含む条件を実行し、リモート期待行と比較する。
- **一致しない／想定外に一致する場合の切り分け**: リモート結果と不一致が出た場合は、プッシュダウン有無、ワイルドカードのエスケープ、大小文字区別、末尾空白を確認する。

### 4. `pg_graphql` (`1.6.3` — PG15, PG16, PG17, PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Document clearly how GraphQL string filter operators map to exact equality vs LIKE/ILIKE substring matching.
  - Escape JSON backslashes and SQL wildcard characters (%/_) carefully in client-supplied filter values.
  - Verify case-sensitivity expectations when exposing prefix, suffix, or contains filters through the API.
- **Search, Comparison & Display Impact**: Unescaped user input containing % or _ turns literal lookups into broad wildcard scans, causing unexpected matches and extra result rows.
- **Pre-Change Verification**: Send staging GraphQL filter queries with %, _, quotes, backslashes, and mixed-case text, comparing returned rows directly against SQL.
- **Troubleshooting Non-Matches / Unexpected Matches**: If API filters return too many or zero rows, inspect raw JSON escaping, client-side wildcard handling, and case-sensitivity mapping.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - GraphQL 文字列フィルタ演算子が完全一致と LIKE／ILIKE 部分一致のどちらに対応するか明確化する。
  - クライアント入力値に含まれる JSON のバックスラッシュおよび SQL ワイルドカード（%／_）を慎重にエスケープする。
  - 前方・後方・部分一致フィルタ公開時の大小文字区別期待を整理する。
- **検索・比較・表示への影響**: % や _ を未エスケープのまま扱うと、リテラル検索が意図しない広範囲ワイルドカード検索に変わり誤一致が増える。
- **移行・設定変更前の検証手順**: 検証環境で %・_・引用符・バックスラッシュ・大小文字混在を含む GraphQL フィルタを実行し、SQL 結果と比較する。
- **一致しない／想定外に一致する場合の切り分け**: API フィルタで過多／0件が返る場合は、生 JSON エスケープ、ワイルドカード処理、大小文字マッピングを確認する。

### 5. `pg_hashids` (`1.2.1` — PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Use strict anchored patterns (^...$) matching the exact configured alphabet when pre-validating hashid tokens on PG18.
  - Keep regex validation strictly case-sensitive whenever the configured alphabet mixes uppercase and lowercase characters.
  - Escape any special regex characters if a custom alphabet includes non-alphanumeric symbols.
- **Search, Comparison & Display Impact**: Unanchored validation patterns accept tokens with stray leading/trailing characters, causing avoidable decode errors downstream.
- **Pre-Change Verification**: Test staging pre-validation regexes against valid tokens, wrong-case variants, stray whitespace, and out-of-alphabet characters.
- **Troubleshooting Non-Matches / Unexpected Matches**: If valid tokens fail validation or invalid inputs reach decoding, compare the regex character class against the exact configured alphabet and check anchors.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - PG18 で hashid トークンを事前検証する際は、設定文字集合に一致する厳密なアンカー付きパターン（^...$）を使う。
  - 文字集合に英大文字・小文字が混在する場合は、正規表現検証でも大小文字を厳密に区別する。
  - カスタム文字集合に記号を含む場合は、正規表現のメタ文字を必ずエスケープする。
- **検索・比較・表示への影響**: アンカー欠落の検証パターンは余分な前後文字を含むトークンを通過させ、後段のデコードエラーを招く。
- **移行・設定変更前の検証手順**: 検証環境で正常トークン・大小文字違い・余分空白付き・文字集合外文字に対して事前検証パターンを確認する。
- **一致しない／想定外に一致する場合の切り分け**: 正常トークンが弾かれる／不正値が通過する場合は、正規表現の文字クラスと実文字集合の一致、アンカー有無を確認する。

### 6. `pg_jieba` (`2.0.1` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Distinguish full-text token matching (tsquery) from raw substring LIKE/regex matching on Chinese documents.
  - Escape special query syntax characters when constructing tsquery or regex patterns from user input.
  - Verify regex preprocessing/extraction rules preserve intended Chinese terms and punctuation boundaries.
- **Search, Comparison & Display Impact**: Applying regex preprocessing aggressively can strip meaningful characters or alter word boundaries before tokenization, hurting search recall.
- **Pre-Change Verification**: Compare raw text regex extraction, tokenized output, and tsquery matches on staging Chinese and mixed-language documents.
- **Troubleshooting Non-Matches / Unexpected Matches**: If keyword searches miss expected phrases, inspect whether preprocessing stripped characters, check tsquery escaping, and compare with substring matches.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - 中国語文書に対する全文検索（tsquery）のトークン一致と、LIKE／正規表現による生文字列部分一致を使い分ける。
  - ユーザー入力から tsquery や正規表現を組み立てる際は、構文特殊文字を適切にエスケープする。
  - 前処理の正規表現抽出・置換が意図した中国語語句や記号境界を壊さないか確認する。
- **検索・比較・表示への影響**: 過度な正規表現置換は意味のある文字の欠落や語句境界の変化を招き、検索再現率を低下させる。
- **移行・設定変更前の検証手順**: 検証用の中国語・多言語混在文書で、前処理正規表現・トークナイズ出力・tsquery 一致結果を比較する。
- **一致しない／想定外に一致する場合の切り分け**: 期待フレーズがヒットしない場合は、前処理での文字除去有無、tsquery エスケープ、部分一致との差異を切り分ける。

### 7. `pg_jsonschema` (`0.3.4` — PG15, PG16, PG17, PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Remember JSON Schema pattern keywords perform unanchored partial matching unless ^ and $ anchors are explicitly written.
  - Double-escape backslashes accurately inside JSON strings representing regex patterns (for example \\d for digits).
  - Confirm regex dialect compatibility (avoid engine-specific extensions unsupported by the validator).
- **Search, Comparison & Display Impact**: Omitting ^/$ anchors lets invalid prefixes/suffixes pass CHECK constraints silently; bad escaping breaks pattern compilation or alters match semantics.
- **Pre-Change Verification**: Test staging JSON payloads with exact matches, invalid prefix/suffix additions, escaped characters, and multibyte text against schema pattern rules.
- **Troubleshooting Non-Matches / Unexpected Matches**: If constraints reject valid payloads or accept malformed strings, inspect JSON escaping, verify ^/$ anchors, and check supported regex syntax.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - JSON Schema の pattern は ^ と $ を明示しない限り部分一致になる点に注意する。
  - JSON 文字列内に正規表現を書く際のバックスラッシュ二重エスケープ（例: \\d）を正確に確認する。
  - バリデータが未対応の方言拡張を避け、互換性のある正規表現構文のみを使う。
- **検索・比較・表示への影響**: ^／$ アンカー欠落は不正な前後文字付き値の CHECK 制約通過を招き、エスケープ誤りはコンパイル失敗や判定反転を起こす。
- **移行・設定変更前の検証手順**: CHECK 制約展開前に、完全一致・不正前後文字付き・エスケープ文字・マルチバイト文字の検証用 JSON で合否を確認する。
- **一致しない／想定外に一致する場合の切り分け**: 妥当値が拒否される／不正値が通過する場合は、JSON エスケープ、^／$ アンカー有無、対応正規表現構文を確認する。

### 8. `pg_parquet` (`0.6.2` — PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Verify glob or filename-matching patterns on PG18 handle Windows path separators (\ vs /) and spaces cleanly.
  - Escape literal regex metacharacters when building dynamic export/import file-selection filters.
  - Keep path-matching checks case-aware when targeting cross-platform storage destinations.
- **Search, Comparison & Display Impact**: Overly broad filename patterns accidentally ingest unintended files or skip valid partitions; bad escaping breaks path resolution on Windows.
- **Pre-Change Verification**: Test staging file-matching patterns against directories containing similar filenames, spaces, nested folders, and uppercase/lowercase variants.
- **Troubleshooting Non-Matches / Unexpected Matches**: If imports pick up wrong files or return zero rows, inspect resolved paths, glob/regex escaping, separator handling, and case sensitivity.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - PG18 上のファイル名・glob マッチで、Windows パス区切り（\ と /）や空白を安全に扱えるか確認する。
  - 動的なエクスポート／インポート対象絞り込みではリテラルのメタ文字をエスケープする。
  - 他 OS ストレージとの連携も考慮し、パスマッチの大小文字区別を意識する。
- **検索・比較・表示への影響**: 緩すぎるファイル名パターンは意図しないファイルの誤取り込みや必要パーティションの漏れを招き、エスケープ漏れは Windows パス解決失敗を起こす。
- **移行・設定変更前の検証手順**: 類似ファイル名・空白入り・ネストフォルダ・大小文字違いを含む検証ディレクトリでパスマッチ挙動を確認する。
- **一致しない／想定外に一致する場合の切り分け**: 誤ファイル取り込みや 0件になった場合は、解決後パス、glob／正規表現エスケープ、区切り文字、大小文字区別を確認する。

### 9. `pg_similarity` (`1.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Clarify when to use fuzzy similarity matching vs deterministic regex/LIKE pattern matching.
  - Escape special characters cleanly if regex cleanup removes boilerplate before similarity scoring.
  - Verify anchors and replacement flags so cleanup regexes do not collapse meaningful tokens.
- **Search, Comparison & Display Impact**: Over-eager regex replacement before similarity scoring creates false-positive matches between distinct records.
- **Pre-Change Verification**: Compare cleaned strings and resulting similarity scores on curated staging pairs before deploying regex preprocessing edits.
- **Troubleshooting Non-Matches / Unexpected Matches**: If unrelated records suddenly match above threshold, inspect regex replacement outputs alongside raw source strings.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - あいまい類似度照合を使う場面と、決定論的な正規表現／LIKE 一致を使う場面を明確に使い分ける。
  - スコア計算前の定型文除去に正規表現を使う場合、特殊文字のエスケープを徹底する。
  - 置換パターンが意味のある語句まで消さないよう、アンカーとフラグを確認する。
- **検索・比較・表示への影響**: 過度な事前正規表現置換は、本来異なるレコード同士を誤マッチさせる要因になる。
- **移行・設定変更前の検証手順**: 正規表現前処理の変更前に、検証比較ペアで置換後文字列と類似度スコアの変化を確認する。
- **一致しない／想定外に一致する場合の切り分け**: 無関係レコードがしきい値を超えて一致した場合は、生文字列と正規表現置換後の文字列を比較確認する。

### 10. `pg_stat_kcache` (`2.3.2` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Escape SQL metacharacters and literal dollar signs when writing regex filters over captured query text in monitoring dashboards.
  - Use case-insensitive flags deliberately when filtering SQL keywords (SELECT vs select) across collectors.
  - Avoid overly greedy dot-star (.*) patterns across multi-line SQL snippets in alert pipelines.
- **Search, Comparison & Display Impact**: Brittle or unanchored regex filters in dashboards either hide expensive queries or flood operators with false-positive alerts.
- **Pre-Change Verification**: Test monitoring regex rules against sanitized staging query samples (single-line, multi-line, mixed case, comments) before activation.
- **Troubleshooting Non-Matches / Unexpected Matches**: If alerts miss known queries or fire excessively, inspect normalized query text samples, regex flags, escaping, and dot-newline behavior.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - 監視ダッシュボードで捕捉クエリ文を正規表現抽出する際、SQL 記号やドル記号等のメタ文字をエスケープする。
  - SQL キーワード（SELECT／select 等）の抽出では大小文字無視フラグを意図的に指定する。
  - 複数行 SQL に対して過度な最長一致（.*）を避ける。
- **検索・比較・表示への影響**: 脆い・アンカー欠落の監視正規表現は、高負荷クエリの見落としや誤検知アラートの多発を招く。
- **移行・設定変更前の検証手順**: 監視ルール有効化前に、単一行・複数行・大小文字混在・コメント付きのサニタイズ済み検証クエリで確認する。
- **一致しない／想定外に一致する場合の切り分け**: アラートの漏れや過剰発報が出た場合は、正規化後クエリ文面、フラグ、エスケープ、改行一致の扱いを確認する。

### 11. `pg_statsinfo` (`18.0` — PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Handle multi-line log entries carefully when filtering PG18 diagnostic views with regex patterns.
  - Escape brackets, colons, and backslashes found in Windows paths and PostgreSQL error prefixes.
  - Define explicit case-sensitivity when categorizing diagnostic messages into alert groups.
- **Search, Comparison & Display Impact**: Unescaped log-filter regexes fail to compile or misclassify diagnostic events, delaying operational awareness.
- **Pre-Change Verification**: Validate log-filtering regex rules against representative sanitized staging error and warning messages before updating alert configurations.
- **Troubleshooting Non-Matches / Unexpected Matches**: If expected events do not trigger diagnostic groupings, test the regex directly against raw log samples checking escaping and newline flags.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - PG18 診断ビューのログ検索で正規表現を使う際は、複数行ログの扱いに注意する。
  - Windows パスや PostgreSQL エラー接頭辞に含まれる括弧・コロン・バックスラッシュをエスケープする。
  - 診断メッセージのアラート分類で大小文字区別方針を明示する。
- **検索・比較・表示への影響**: 未エスケープのログ抽出正規表現はコンパイルエラーや誤分類を起こし、運用検知を遅らせる。
- **移行・設定変更前の検証手順**: アラート設定更新前に、マスク済み検証エラー・警告ログで抽出正規表現の合致を確認する。
- **一致しない／想定外に一致する場合の切り分け**: 想定イベントが分類されない場合は、生ログ抜粋に対して正規表現単体を試し、エスケープと改行フラグを確認する。

### 12. `pg_tokenizer` (`0.1.1` — PG15, PG16, PG17, PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Confirm regex-based pre-tokenizers or text-cleanup steps match intended Unicode word boundaries.
  - Escape literal punctuation and backslashes in custom replacement/extraction patterns.
  - Verify case-folding consistency across regex cleanup and downstream tokenizer settings.
- **Search, Comparison & Display Impact**: Misconfigured regex pre-processing splits domain terms improperly or removes meaningful tokens, degrading retrieval quality.
- **Pre-Change Verification**: Inspect before/after text and resulting token outputs on staging multilingual samples whenever updating regex preprocessing rules.
- **Troubleshooting Non-Matches / Unexpected Matches**: If tokens disappear or split unexpectedly, isolate the regex cleanup output prior to tokenization and verify anchors and escaping.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - 正規表現による事前分割・クリーニングが意図する Unicode 単語境界と一致しているか確認する。
  - カスタム置換・抽出パターン内の記号やバックスラッシュを適切にエスケープする。
  - 正規表現前処理と後段トークナイザ設定の間で大小文字統一ルールを揃える。
- **検索・比較・表示への影響**: 正規表現前処理の誤設定は業務語句の誤分割や必要トークン欠落を引き起こし、検索品質を低下させる。
- **移行・設定変更前の検証手順**: 正規表現ルール更新時は、検証用多言語サンプルで前処理前後と生成トークン出力を確認する。
- **一致しない／想定外に一致する場合の切り分け**: トークンの消失や想定外分割が出た場合は、トークナイズ前の正規表現出力を切り出し、アンカー・エスケープを確認する。

### 13. `pg_uuidv7` (`1.8.0` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Anchor UUID validation patterns (^...$) strictly and restrict hex character classes and version/variant markers accurately.
  - Allow or enforce lowercase/uppercase hex explicitly depending on API contract.
  - Prefer native uuid column validation over brittle regex-only checks when writing to PostgreSQL.
- **Search, Comparison & Display Impact**: Loose unanchored regexes accept malformed strings that later fail uuid casts; overly strict case rules reject valid uppercase UUID inputs.
- **Pre-Change Verification**: Test staging validation patterns with canonical lowercase UUIDv7, uppercase variants, hyphenless strings, and malformed near-misses.
- **Troubleshooting Non-Matches / Unexpected Matches**: If valid UUIDv7 strings fail regex checks, inspect case rules, hyphen expectations, version/variant digits, and start/end anchors.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - UUID 検証パターンには ^...$ アンカーを付け、16進文字クラス・バージョン／バリアント桁を正確に指定する。
  - API 契約に応じて16進数の小文字／大文字許容方針を明示する。
  - PostgreSQL 格納時は脆い正規表現のみに頼らず、可能な限りネイティブ uuid 型の検証を併用する。
- **検索・比較・表示への影響**: 緩い・アンカー欠落の正規表現は不正文字列を通してキャストエラーを招き、厳格すぎる大小文字指定は正当な大文字 UUID を拒否しうる。
- **移行・設定変更前の検証手順**: 検証環境で標準小文字 UUIDv7・大文字・ハイフン無し・不正近似文字列を用いて検証パターンを確認する。
- **一致しない／想定外に一致する場合の切り分け**: 正当な UUIDv7 が弾かれる場合は、大小文字規則、ハイフン有無、バージョン／バリアント桁、先頭・末尾アンカーを確認する。

### 14. `sqlite_fdw` (`2.5.0` — PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Verify whether LIKE/GLOB/regex predicates run locally in PostgreSQL or push down to SQLite (where case-sensitivity defaults differ).
  - Escape literal % and _ wildcards when filtering foreign-table text columns via LIKE.
  - Account for trailing whitespace or mixed CRLF/LF when applying anchored regex patterns (^...$).
- **Search, Comparison & Display Impact**: SQLite LIKE is commonly case-insensitive for ASCII whereas PostgreSQL LIKE is case-sensitive, causing divergent results depending on pushdown.
- **Pre-Change Verification**: Compare staging foreign-table LIKE/regex query outputs with direct SQLite queries across mixed-case, wildcard, and boundary strings.
- **Troubleshooting Non-Matches / Unexpected Matches**: If matches differ from SQLite directly, check pushdown behavior, case-sensitivity rules, wildcard escaping, and trailing whitespace.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - LIKE／GLOB／正規表現条件が PostgreSQL ローカル評価か、大小文字既定が異なる SQLite 側プッシュダウンか確認する。
  - 外部テーブルの LIKE 検索でリテラル %・_ を扱う際は明示的にエスケープする。
  - 末尾空白や CRLF／LF 混在を考慮してアンカー付き正規表現（^...$）を作成する。
- **検索・比較・表示への影響**: SQLite の LIKE は ASCII に対して大文字小文字を区別しない場合が多く、プッシュダウン有無によって PostgreSQL 側と結果が食い違いうる。
- **移行・設定変更前の検証手順**: 大小文字混在・ワイルドカード・境界文字列を使い、検証用外部テーブルと SQLite 直接参照の結果を比較する。
- **一致しない／想定外に一致する場合の切り分け**: SQLite 直接結果と一致しない場合は、プッシュダウン有無、大小文字区別規則、ワイルドカードエスケープ、末尾空白を確認する。

### 15. `vectorscale` (`0.9.1` — PG15, PG16, PG17, PG18)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Apply regex cleanup/extraction deterministically to source text before embedding generation so identical content aligns cleanly.
  - Escape literal wildcards (%/_) when using LIKE/regex filters on metadata text columns in hybrid vector queries.
  - Verify case-sensitivity and anchors on metadata category/tag matching patterns.
- **Search, Comparison & Display Impact**: Broken metadata pattern filters exclude relevant candidate vectors silently during hybrid search, reducing recall.
- **Pre-Change Verification**: Test staging hybrid queries combining vector similarity with metadata LIKE/regex filters containing special characters and mixed case.
- **Troubleshooting Non-Matches / Unexpected Matches**: If expected vectors disappear from hybrid top-k results, isolate the metadata pattern filter separately from vector distance ranking.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - 埋め込み生成前の正規表現クリーニング・抽出を決定論的に揃え、同一内容の表現を統一する。
  - ハイブリッド検索のメタデータ文字列列に LIKE／正規表現フィルタを使う際は %・_ 等をエスケープする。
  - メタデータのカテゴリ・タグ一致パターンで大小文字区別とアンカーを確認する。
- **検索・比較・表示への影響**: メタデータパターンフィルタの不備は、ハイブリッド検索で本来対象となる候補ベクトルを黙って除外し再現率を落とす。
- **移行・設定変更前の検証手順**: 特殊文字や大小文字混在を含むメタデータ LIKE／正規表現フィルタ付きハイブリッド検索を検証環境で確認する。
- **一致しない／想定外に一致する場合の切り分け**: ハイブリッド top-k から期待ベクトルが消えた場合は、ベクトル距離順位とメタデータパターン条件を分離して確認する。

### 16. `zhparser` (`2.3` — PG15, PG16, PG17, PG18, PG19)

#### EN
- **Pattern Matching, Escaping & Extraction Checks**:
  - Clarify when to use Chinese full-text token queries (tsquery) vs literal regex/LIKE substring matching.
  - Escape special syntax characters in user input before building tsquery or regex expressions.
  - Check that preprocessing regex replacements preserve intended Chinese characters and punctuation boundaries.
- **Search, Comparison & Display Impact**: Overly aggressive regex sanitization strips characters needed for Chinese segmentation, degrading search accuracy and recall.
- **Pre-Change Verification**: Compare raw text regex outputs, parsed tokens, and full-text search hits on staging Chinese and mixed-language samples.
- **Troubleshooting Non-Matches / Unexpected Matches**: If expected Chinese phrases miss searches, check regex preprocessing output, syntax escaping, and compare against raw LIKE matching.

#### JA
- **正規表現・パターンマッチの確認観点**:
  - 中国語の全文検索トークン照合（tsquery）と、正規表現／LIKE による生文字列部分一致を使い分ける。
  - ユーザー入力から tsquery や正規表現を生成する際は特殊構文文字をエスケープする。
  - 前処理の正規表現置換が意図した中国語文字や記号境界を損なわないか確認する。
- **検索・比較・表示への影響**: 過度な正規表現サニタイズは中国語分かち書きに必要な文字を削り、検索精度・再現率を低下させる。
- **移行・設定変更前の検証手順**: 検証用の中国語・多言語混在サンプルで、正規表現出力・解析トークン・全文検索ヒット結果を比較確認する。
- **一致しない／想定外に一致する場合の切り分け**: 期待フレーズがヒットしない場合は、前処理正規表現の出力、構文エスケープ、生 LIKE 一致との差異を確認する。

