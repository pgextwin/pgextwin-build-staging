# Approved 16 Encryption & Key Management Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 暗号化と鍵管理確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-encryption-key-mgmt-cards-en-ja-v1`
- **Pivot Note**: Requested theme `接続プーリングと接続上限` overlaps existing PR `#2029` (`c02c6bdee3ca0a249686458174c7e3add2058f17`, `rehearsal/approved-16-connection-pool-session-cards-en-ja-v1`), so this draft switches to the uncovered theme `暗号化と鍵管理` (0 strict hits across `#1945`–`#2061`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **In-transit & at-rest**: HyperLogLog sketch columns hold probabilistic aggregates rather than raw plaintext, though sketch-bearing traffic still relies on server TLS in transit and volume-level encryption at rest.
- **Key & credential handling**: hll does not manage cryptographic keys or accept external key material; treat the underlying database encryption and backup encryption keys as the primary protection boundary.
- **Rotation & renewal**: Rotate server TLS certificates and disk/backup encryption keys independently of hll metadata, confirming sketch reads succeed after reconnect.
- **Leakage prevention**: If input identifiers used to build sketches are sensitive, avoid logging raw hash input expressions in statement logs and restrict access to aggregate tables if cardinality trends are confidential.
- **Verification items**:
  - Verify hll reads/writes succeed over a TLS-enforced connection.
  - Confirm encrypted backup restore reproduces hll sketch union results.
  - Check statement logging excludes sensitive raw input values passed to hll_add.

### JA
- **通信・保存暗号化**: HyperLogLogスケッチ列は生テキストではなく確率的集計値を保持しますが、通信経路のTLSと保存領域の暗号化は引き続きサーバー側の保護に依存します。
- **鍵・認証情報の扱い**: hll自体は暗号鍵や外部鍵マテリアルを管理しないため、データベース本体およびバックアップ暗号化鍵を主たる保護境界として扱います。
- **ローテーション・更新影響**: サーバーTLS証明書およびディスク／バックアップ暗号化鍵はhllメタデータと独立してローテーションし、再接続後にスケッチ参照が成功することを確認します。
- **漏洩防止**: スケッチ生成元の識別子が機微な場合は、SQLログに生入力式が出力されないよう制御し、カーディナリティ傾向が非公開であれば集計テーブルへのアクセスを制限します。
- **検証項目**:
  - TLS必須接続上でhllの読み書きが成功することを確認する。
  - 暗号化バックアップからの復元後にhllスケッチ結合結果が一致することを確認する。
  - hll_addへ渡す機微な生入力値がログに記録されないことを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **In-transit & at-rest**: icu_ext performs collation, locale, and text transformation inside PostgreSQL; protect transported strings with server TLS and stored text/indexes with storage-level encryption.
- **Key & credential handling**: No extension-specific encryption keys or credentials are stored by icu_ext; rely on host key management for TLS private keys and volume encryption.
- **Rotation & renewal**: Rotating TLS certificates or OS/storage encryption keys requires no icu_ext data migration; re-establish sessions and confirm locale-sensitive queries behave identically.
- **Leakage prevention**: Avoid placing sensitive plaintext values directly in error-generating collation inputs or diagnostic logs when testing custom ICU rules.
- **Verification items**:
  - Verify icu_ext text operations succeed under TLS-enforced client connections.
  - Confirm storage key rotation does not affect ICU collation index scans.
  - Ensure diagnostic logs avoid exposing sensitive sample strings.

### JA
- **通信・保存暗号化**: icu_extはPostgreSQL内部で照合順序・ロケール・文字列変換を行うため、通信中文字列はサーバーTLSで、保存データやインデックスはストレージ暗号化で保護します。
- **鍵・認証情報の扱い**: icu_ext固有の暗号鍵や認証情報は保持しないため、TLS秘密鍵およびボリューム暗号化はホスト側の鍵管理に委ねます。
- **ローテーション・更新影響**: TLS証明書やストレージ暗号化鍵のローテーションはicu_extのデータ移行を伴いません。セッション再接続後にロケール依存クエリが同様に動作することを確認します。
- **漏洩防止**: カスタムICUルールの検証時に、機微な平文値をエラー誘発入力や診断ログへ直接含めないようにします。
- **検証項目**:
  - TLS必須接続でicu_extの文字列処理が正常に動作することを確認する。
  - ストレージ鍵更新後もICU照合インデックス検索に影響がないことを確認する。
  - 診断ログに機微なサンプル文字列が露出しないことを確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **In-transit & at-rest**: Outbound ODBC traffic crosses network boundaries to external databases; enforce TLS/encryption in both the ODBC DSN/driver settings and client-to-PostgreSQL TLS.
- **Key & credential handling**: External DSN entries, user mappings, and authentication material must be tightly restricted; never store plaintext remote credentials in version-controlled SQL scripts or broadly readable views.
- **Rotation & renewal**: Coordinate remote credential and CA/TLS certificate rotation across both the target database and PostgreSQL user mappings/DSN files to avoid prolonged authentication outages.
- **Leakage prevention**: Restrict visibility of foreign server options and user mapping catalogs, and scrub connection strings from error messages, logs, and support bundles.
- **Verification items**:
  - Verify outbound ODBC connections reject unencrypted fallback when TLS is required.
  - Confirm rotated remote credentials work via updated user mapping without plaintext leaks in logs.
  - Check that non-admin roles cannot inspect foreign server connection options.

### JA
- **通信・保存暗号化**: 外部DBへのODBC通信はネットワーク境界をまたぐため、クライアント〜PostgreSQL間のTLSに加え、ODBC DSN／ドライバ設定でもTLS暗号化を必須化します。
- **鍵・認証情報の扱い**: 外部DSN定義・ユーザーマッピング・認証情報の権限を厳格に制限し、平文の接続認証情報をリポジトリ管理下のSQLや広範に参照可能なビューへ残さないようにします。
- **ローテーション・更新影響**: 接続先DBとPostgreSQL側のユーザーマッピング／DSNファイル間で認証情報およびCA・TLS証明書の更新を協調させ、認証エラーによる停止を防ぎます。
- **漏洩防止**: 外部サーバーオプションやユーザーマッピングの参照権限を限定し、エラーメッセージ・ログ・サポート資料から接続文字列を除外します。
- **検証項目**:
  - TLS必須時に非暗号化へのフォールバックが拒否されることを確認する。
  - 更新後の認証情報でユーザーマッピング経由の接続が成功し、ログに平文が残らないことを確認する。
  - 一般ロールから外部サーバー接続オプションが閲覧できないことを確認する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **In-transit & at-rest**: GraphQL payloads sent through PostgreSQL functions often carry user or business data; terminate TLS at the API gateway and enforce TLS on database connections.
- **Key & credential handling**: pg_graphql does not hold its own encryption keys; protect JWT signing keys, API tokens, and TLS private keys in the external identity/gateway layer rather than inside table defaults.
- **Rotation & renewal**: When rotating API gateway TLS certificates or token signing keys, confirm pg_graphql callers continue passing valid session claims without caching stale credentials.
- **Leakage prevention**: Prevent introspection or overly broad GraphQL error payloads from disclosing internal column names, encrypted field internals, or sensitive values in logs.
- **Verification items**:
  - Verify GraphQL function calls run strictly over TLS-protected channels.
  - Confirm error responses and query logs do not leak sensitive payload fields.
  - Test gateway certificate/token rotation end-to-end against pg_graphql queries.

### JA
- **通信・保存暗号化**: PostgreSQL関数経由で処理されるGraphQLペイロードには業務データやユーザー情報が含まれることが多いため、APIゲートウェイ終端TLSとDB接続TLSの両方を強制します。
- **鍵・認証情報の扱い**: pg_graphql自体は暗号鍵を保持しません。トークン署名鍵・APIトークン・TLS秘密鍵はテーブル既定値などではなく外部ID基盤／ゲートウェイ層で管理します。
- **ローテーション・更新影響**: APIゲートウェイのTLS証明書や署名鍵をローテーションする際、古い認証情報をキャッシュせず有効なセッションクレームでpg_graphql呼び出しが継続することを確認します。
- **漏洩防止**: イントロスペクションや過剰なエラー詳細から、内部列名・暗号化列の構造・機微ペイロード値がログや応答へ漏洩しないようにします。
- **検証項目**:
  - GraphQL関数呼び出しがTLS保護経路のみで実行されることを確認する。
  - エラー応答およびクエリログに機微フィールドが露出しないことを確認する。
  - ゲートウェイ証明書／トークン更新後にpg_graphqlクエリが疎通することを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **In-transit & at-rest**: Hashids are reversible obfuscation encodings, NOT cryptographic encryption; always protect Hashid-bearing traffic with TLS and stored identifiers with proper encryption if confidential.
- **Key & credential handling**: Do not treat Hashids salt strings as strong encryption keys; restrict access to salt values if obfuscation consistency matters, and avoid hardcoding production salts in public repos.
- **Rotation & renewal**: Changing a Hashids salt alters all newly generated IDs and breaks decoding of old tokens; plan dual-read mapping windows before any salt change.
- **Leakage prevention**: Never rely on Hashids alone to hide authorization boundaries or sensitive primary keys; enforce access checks and keep salt values out of query logs.
- **Verification items**:
  - Confirm Hashids is documented as obfuscation only, never encryption.
  - Verify authorization checks remain enforced even when a decoded numeric ID is known.
  - Test salt-change transition plan in staging without breaking existing encoded ID lookups.

### JA
- **通信・保存暗号化**: Hashidsは可逆な難読化エンコードであり暗号化ではありません。通信経路はTLSで保護し、識別子自体に機密性がある場合は別途暗号化を適用します。
- **鍵・認証情報の扱い**: Hashidsのソルト文字列を強固な暗号鍵として扱わないでください。難読化の一貫性が必要な場合はソルト参照権限を絞り、本番ソルトを公開リポジトリへ直書きしないようにします。
- **ローテーション・更新影響**: ソルトを変更すると新規生成IDが変化し既存トークンの復号ができなくなるため、変更前に新旧両読みの移行期間を設計します。
- **漏洩防止**: 認可境界や機微な主キー保護をHashidsのみに依存せず、アクセス制御を徹底しクエリログからソルト値を除外します。
- **検証項目**:
  - Hashidsが難読化用途であり暗号化ではない旨が運用手順に明記されていることを確認する。
  - 復号後の数値IDが推測されても認可チェックが機能することを確認する。
  - ステージングでソルト変更時の既存ID互換移行手順を検証する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **In-transit & at-rest**: Tokenization and full-text search run locally inside PostgreSQL; protect client queries and returned snippets with TLS and stored search vectors with storage-level encryption.
- **Key & credential handling**: pg_jieba does not manage cryptographic keys; dictionary files on disk should inherit OS-level integrity and access controls alongside volume encryption.
- **Rotation & renewal**: Rotating TLS certificates or storage encryption keys requires no dictionary rebuild; restart or reconnect affected clients and confirm search results match.
- **Leakage prevention**: Search vectors (tsvector) can still reveal sensitive words from encrypted source columns; avoid indexing highly sensitive plaintext terms unless required and authorized.
- **Verification items**:
  - Verify full-text search queries succeed over TLS-enforced connections.
  - Confirm OS permissions prevent unauthorized modification of custom dictionary files.
  - Review indexed columns to ensure confidential plaintext is not exposed via tsvector.

### JA
- **通信・保存暗号化**: 形態素解析および全文検索はPostgreSQL内部で実行されるため、検索クエリ・スニペット通信はTLSで、保存済み検索ベクトルはストレージ暗号化で保護します。
- **鍵・認証情報の扱い**: pg_jiebaは暗号鍵を管理しません。ディスク上の辞書ファイルはボリューム暗号化と合わせてOSレベルの整合性・アクセス制御で保護します。
- **ローテーション・更新影響**: TLS証明書やストレージ暗号化鍵の更新で辞書再構築は不要です。再接続後に検索結果が変わらないことを確認します。
- **漏洩防止**: 暗号化対象列から生成した検索ベクトル（tsvector）にも語彙情報が残りうるため、機微な平文語彙は不要かつ未認可のインデックス対象に含めないようにします。
- **検証項目**:
  - TLS必須接続上で全文検索クエリが成功することを確認する。
  - カスタム辞書ファイルへの不正変更がOS権限で防止されていることを確認する。
  - 機微な平文がtsvector経由で露出しないよう対象列を見直す。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **In-transit & at-rest**: JSON validation executes in-database on submitted payloads; protect sensitive JSON documents in transit with TLS and at rest with volume/column encryption.
- **Key & credential handling**: pg_jsonschema does not store cryptographic keys; if JSON fields carry encrypted envelopes, ensure validation schemas enforce structural rules without demanding plaintext keys.
- **Rotation & renewal**: TLS certificate and storage key rotation do not alter JSON schema check constraints; reconnect clients and verify insert/update validation still passes.
- **Leakage prevention**: Validation errors may echo portions of rejected JSON payloads; configure logging and client error handling so confidential attributes are redacted before emission.
- **Verification items**:
  - Verify JSON schema validation succeeds under TLS-enforced connections.
  - Confirm constraint violation logs do not leak sensitive JSON attribute values.
  - Ensure schema checks remain compatible with encrypted-field JSON structures.

### JA
- **通信・保存暗号化**: JSONスキーマ検証はDB内で投入ペイロードに対して実行されるため、機微なJSON文書は通信時TLSおよび保存時ボリューム／列暗号化で保護します。
- **鍵・認証情報の扱い**: pg_jsonschemaは暗号鍵を保持しません。JSON内に暗号化エンベロープを持たせる場合、検証スキーマが平文鍵や平文値を要求しない構造にします。
- **ローテーション・更新影響**: TLS証明書やストレージ鍵の更新はJSONスキーマCHECK制約を変更しません。クライアント再接続後に登録・更新検証が正常に動作することを確認します。
- **漏洩防止**: 検証エラー時に拒否されたJSONの一部がログへ出力されうるため、機微属性が外部へ露出する前にマスクする構成を確認します。
- **検証項目**:
  - TLS必須接続上でJSONスキーマ検証が成功することを確認する。
  - 制約違反ログに機微なJSON属性値が漏洩しないことを確認する。
  - 暗号化フィールドを含むJSON構造とスキーマ制約が両立することを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **In-transit & at-rest**: Parquet import/export moves data to local files or remote object storage; enforce HTTPS/TLS for remote object stores and server TLS for PostgreSQL client transfers.
- **Key & credential handling**: External object-storage credentials and KMS encryption keys must stay outside SQL scripts and tables; use short-lived credentials or tightly scoped host/role configuration.
- **Rotation & renewal**: Rotate object-storage access keys, KMS data-encryption keys, and TLS trust bundles regularly, verifying both export and read-back paths immediately afterward.
- **Leakage prevention**: Apply bucket/file-level encryption by default and restrict OS/bucket read permissions on exported Parquet files so unencrypted copies are never left in temp directories.
- **Verification items**:
  - Verify remote Parquet transfers fail if TLS is disabled.
  - Confirm rotated object-storage credentials succeed for both copy-out and copy-in tests.
  - Check temporary staging paths do not retain unencrypted Parquet exports.

### JA
- **通信・保存暗号化**: Parquet入出力はローカルファイルや外部オブジェクトストレージへデータを移動するため、外部ストレージ通信のTLSとクライアント〜PostgreSQL間TLSの双方を強制します。
- **鍵・認証情報の扱い**: 外部ストレージ認証情報およびKMS暗号化鍵はSQLスクリプトやテーブルに埋め込まず、短寿命資格情報または権限を絞ったホスト／ロール設定で管理します。
- **ローテーション・更新影響**: オブジェクトストレージのアクセス鍵・KMS鍵・TLS信頼ストアを定期更新し、更新直後にエクスポートと再読み込みの双方を検証します。
- **漏洩防止**: 出力先バケット／ファイルの暗号化を既定とし、OSおよびバケット権限を絞って一時ディレクトリへ非暗号化コピーが残らないようにします。
- **検証項目**:
  - TLS無効時にリモートParquet転送が失敗することを確認する。
  - 更新後の外部ストレージ資格情報で入出力テストが成功することを確認する。
  - 一時ディレクトリに非暗号化Parquetファイルが残存しないことを確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **In-transit & at-rest**: Similarity functions compute scores inside PostgreSQL; protect compared strings in transit via TLS and at rest via storage-level encryption.
- **Key & credential handling**: pg_similarity has no internal key storage or external credential hooks; rely on server TLS and host encryption key lifecycle controls.
- **Rotation & renewal**: Certificate and storage key rotations require no extension reconfiguration; verify similarity queries continue returning consistent scores after reconnection.
- **Leakage prevention**: Similarity scores and threshold probing can inadvertently infer sensitive stored strings if exposed to unauthorized users; restrict query access to authorized roles.
- **Verification items**:
  - Verify similarity queries execute over TLS-enforced sessions.
  - Confirm non-authorized roles cannot probe sensitive string columns via similarity functions.
  - Check query logs avoid storing sensitive comparison literals.

### JA
- **通信・保存暗号化**: 類似度関数はPostgreSQL内部でスコアを算出するため、比較対象文字列の通信はTLSで、保存データはストレージ暗号化で保護します。
- **鍵・認証情報の扱い**: pg_similarityは内部鍵保管や外部認証情報機構を持たないため、サーバーTLSとホスト暗号鍵のライフサイクル管理に依存します。
- **ローテーション・更新影響**: 証明書やストレージ鍵の更新で拡張の再設定は不要です。再接続後に類似度クエリが一貫したスコアを返すことを確認します。
- **漏洩防止**: 類似度スコアの閾値プロービングにより、未認可利用者が保存文字列を推測できる恐れがあるため、機微列に対する関数実行権限を認可ロールに限定します。
- **検証項目**:
  - TLS必須セッション上で類似度クエリが実行できることを確認する。
  - 未認可ロールが類似度関数で機微文字列列を探れないことを確認する。
  - クエリログに機微な比較リテラルが残らないことを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **In-transit & at-rest**: pg_stat_kcache exposes OS resource telemetry joined with query statistics; restrict monitoring connections to TLS-protected internal networks.
- **Key & credential handling**: No cryptographic keys are stored by pg_stat_kcache; protect monitoring collector credentials and TLS client certificates used to scrape statistics views.
- **Rotation & renewal**: Rotating collector credentials or server TLS certificates requires reconnecting telemetry scrapers; confirm metric continuity without gaps or stale auth failures.
- **Leakage prevention**: Paired with statement statistics, telemetry views can reveal query shapes and operational metadata; grant read access only to designated observability roles.
- **Verification items**:
  - Verify telemetry scrapers read pg_stat_kcache views over TLS only.
  - Confirm non-monitoring roles cannot inspect sensitive execution statistics.
  - Test monitoring credential rotation with zero prolonged scrape failures.

### JA
- **通信・保存暗号化**: pg_stat_kcacheはクエリ統計と結合されたOSリソーステレメトリを公開するため、監視接続をTLS保護された内部ネットワークに限定します。
- **鍵・認証情報の扱い**: pg_stat_kcacheは暗号鍵を保持しません。統計ビューを取得する監視コレクタの認証情報およびTLSクライアント証明書を適切に保護します。
- **ローテーション・更新影響**: コレクタ認証情報やサーバーTLS証明書の更新時は監視スクレイパーを再接続させ、欠損や認証エラーが残らないことを確認します。
- **漏洩防止**: 実行統計と組み合わせることでクエリ傾向や運用メタ情報が把握されうるため、参照権限を専任の観測ロールのみに付与します。
- **検証項目**:
  - 監視コレクタがTLS経由でのみpg_stat_kcacheビューを参照することを確認する。
  - 非監視ロールから機微な実行統計が見えないことを確認する。
  - 監視認証情報更新後もスクレイプが継続することを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **In-transit & at-rest**: pg_statsinfo stores operational snapshots and can ship data to a repository database; enforce TLS on both local agent-to-DB and remote repository connections.
- **Key & credential handling**: Protect repository connection credentials, TLS certificates, and log-parsing permissions outside shared SQL scripts; limit OS access to snapshot configuration files.
- **Rotation & renewal**: When rotating repository credentials or TLS certificates, update the statsinfo collector config and verify snapshot writes resume cleanly.
- **Leakage prevention**: Captured logs, GUC snapshots, and SQL text can inadvertently carry sensitive literals; review log redaction settings and restrict repository read access.
- **Verification items**:
  - Verify remote statsinfo repository links enforce TLS encryption.
  - Confirm snapshot configuration files are unreadable by unauthorized OS accounts.
  - Review stored snapshots for unintended plaintext credentials or literals.

### JA
- **通信・保存暗号化**: pg_statsinfoは運用スナップショットを保持しリポジトリDBへ送信できるため、ローカル接続およびリモートリポジトリ接続の双方でTLSを強制します。
- **鍵・認証情報の扱い**: リポジトリ接続認証情報・TLS証明書・ログ読取権限を共有SQLスクリプト外で管理し、スナップショット設定ファイルのOSアクセス権を厳格に絞ります。
- **ローテーション・更新影響**: リポジトリ認証情報やTLS証明書を更新する際はコレクタ設定を更新し、スナップショット書込が正常に再開することを確認します。
- **漏洩防止**: 収集ログ・GUCスナップショット・SQLテキストに機微リテラルが混入しうるため、マスキング設定とリポジトリ参照権限を点検します。
- **検証項目**:
  - リモートstatsinfoリポジトリ接続がTLS必須であることを確認する。
  - 設定ファイルを未認可OSアカウントが読めないことを確認する。
  - 保存済みスナップショットに意図しない平文認証情報やリテラルがないことを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **In-transit & at-rest**: Tokenization executes on text payloads within PostgreSQL; secure client queries/results with TLS and stored token arrays with disk-level encryption.
- **Key & credential handling**: pg_tokenizer does not store cryptographic keys; if external tokenizer models or vocabulary assets are deployed, verify file integrity and restrict write permissions.
- **Rotation & renewal**: Rotating server TLS certificates or volume encryption keys does not alter token IDs; reconnect clients and verify tokenization outputs remain deterministic.
- **Leakage prevention**: Token arrays can reconstruct significant portions of original text if vocabulary mappings are known; treat token columns with the same classification as source text.
- **Verification items**:
  - Verify tokenization calls run over TLS-enforced connections.
  - Confirm OS permissions protect tokenizer assets from unauthorized replacement.
  - Ensure token output columns carry access controls matching the source text.

### JA
- **通信・保存暗号化**: トークン化処理はPostgreSQL内のテキストに対して実行されるため、通信はTLSで、保存済みトークン配列はディスク暗号化で保護します。
- **鍵・認証情報の扱い**: pg_tokenizerは暗号鍵を保持しません。外部モデルや語彙資産を配置する場合はファイル整合性と書込権限の制限を徹底します。
- **ローテーション・更新影響**: サーバーTLS証明書やボリューム暗号化鍵の更新でトークンIDは変化しません。再接続後に決定論的な出力が維持されることを確認します。
- **漏洩防止**: 語彙マッピングが既知であればトークン配列から原文の多くを復元できる可能性があるため、元テキストと同等の機密区分で保護します。
- **検証項目**:
  - TLS必須接続上でトークン化処理が実行されることを確認する。
  - トークン化資産の不正差替がOS権限で防止されていることを確認する。
  - トークン列のアクセス制御が元テキストと同水準であることを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **In-transit & at-rest**: UUIDv7 identifiers are generated inside PostgreSQL and embed a creation timestamp; protect traffic with TLS and stored columns with encryption if identifiers are sensitive.
- **Key & credential handling**: pg_uuidv7 requires no cryptographic keys; do not treat UUIDv7 values as security tokens or unguessable bearer credentials.
- **Rotation & renewal**: TLS certificate and storage encryption key rotation do not affect UUIDv7 generation; verify inserts succeed after reconnection.
- **Leakage prevention**: Because UUIDv7 contains an ordered timestamp prefix, exposing raw UUIDv7 values externally can leak record creation timing and approximate volume trends.
- **Verification items**:
  - Confirm UUIDv7 is not used as an authentication or bearer token.
  - Verify record creation timing exposure is acceptable where UUIDv7 is externally visible.
  - Confirm generation succeeds normally over TLS-enforced connections.

### JA
- **通信・保存暗号化**: UUIDv7識別子はPostgreSQL内で生成され生成時刻を内包します。通信はTLSで保護し、識別子自体が機微な場合は保存列の暗号化を適用します。
- **鍵・認証情報の扱い**: pg_uuidv7は暗号鍵を必要としませんが、UUIDv7値をセキュリティトークンや推測不能なベアラー資格情報として扱わないでください。
- **ローテーション・更新影響**: TLS証明書およびストレージ暗号化鍵の更新はUUIDv7生成に影響しません。再接続後にINSERTが正常に成功することを確認します。
- **漏洩防止**: UUIDv7は先頭部に順序付きタイムスタンプを含むため、外部へそのまま公開すると作成時刻や登録量の傾向が推測されうる点に留意します。
- **検証項目**:
  - UUIDv7が認証トークンやベアラー資格情報として使われていないことを確認する。
  - 外部公開されるUUIDv7の作成時刻露出が要件上許容されることを確認する。
  - TLS必須接続上でUUIDv7生成が正常動作することを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **In-transit & at-rest**: sqlite_fdw reads local SQLite database files; client-to-PostgreSQL traffic needs TLS, while the backing SQLite file depends on host filesystem/volume encryption.
- **Key & credential handling**: Protect OS-level disk encryption keys and file permissions for the SQLite file, journal/WAL files, and backups; sqlite_fdw itself does not implement transparent file encryption.
- **Rotation & renewal**: When rotating host disk encryption keys or migrating to encrypted storage, verify PostgreSQL retains least-privilege read/write access to the SQLite file and sidecar files.
- **Leakage prevention**: SQLite WAL/SHM/journal sidecar files hold unencrypted row images unless the underlying volume is encrypted; keep all sidecar files inside the same protected directory.
- **Verification items**:
  - Verify the SQLite file and WAL/journal files reside on encrypted storage.
  - Confirm OS permissions restrict SQLite file access to the PostgreSQL service account.
  - Test reads/writes over TLS-enforced PostgreSQL client connections.

### JA
- **通信・保存暗号化**: sqlite_fdwはローカルSQLiteファイルを参照するため、クライアント〜PostgreSQL間はTLS、背後のSQLiteファイルはホストのファイルシステム／ボリューム暗号化で保護します。
- **鍵・認証情報の扱い**: SQLite本体・ジャーナル／WALファイル・バックアップのOS暗号鍵とファイル権限を保護します。sqlite_fdw自体は透過的ファイル暗号化を提供しません。
- **ローテーション・更新影響**: ホストのディスク暗号鍵更新や暗号化ストレージ移行時は、PostgreSQLサービスアカウントがSQLite本体と付随ファイルに最小権限でアクセスできることを確認します。
- **漏洩防止**: ボリュームが非暗号化の場合、SQLiteのWAL／SHM／ジャーナルファイルに平文行イメージが残りうるため、すべての付随ファイルを同一の保護ディレクトリに収めます。
- **検証項目**:
  - SQLiteファイルおよびWAL／ジャーナルファイルが暗号化領域にあることを確認する。
  - OS権限がPostgreSQLサービスアカウントのみに限定されていることを確認する。
  - TLS必須のPostgreSQL接続上で読み書きが成功することを確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **In-transit & at-rest**: Vector embeddings and similarity queries often derive from sensitive user content; protect client queries/results with TLS and stored tables/DiskANN indexes with volume encryption.
- **Key & credential handling**: vectorscale does not manage its own encryption keys; rely on host storage encryption, backup key management, and TLS certificate lifecycle controls.
- **Rotation & renewal**: Rotating TLS certificates or storage encryption keys requires no DiskANN index rebuild; confirm approximate nearest-neighbor queries succeed after reconnect.
- **Leakage prevention**: Embeddings and DiskANN index pages can encode semantic traces of source text; classify vector tables and indexes at the same sensitivity level as source content.
- **Verification items**:
  - Verify vector similarity queries execute over TLS-enforced connections.
  - Confirm DiskANN index storage resides on encrypted volumes and backups.
  - Ensure access controls on vector tables match the underlying source content.

### JA
- **通信・保存暗号化**: ベクトル埋め込みや類似検索クエリは機微なユーザーコンテンツ由来であることが多いため、通信はTLSで、テーブルおよびDiskANNインデックスはボリューム暗号化で保護します。
- **鍵・認証情報の扱い**: vectorscale独自の暗号鍵管理機能はないため、ホスト側のストレージ暗号化・バックアップ鍵管理・TLS証明書ライフサイクル管理に依存します。
- **ローテーション・更新影響**: TLS証明書やストレージ暗号化鍵の更新でDiskANNインデックス再構築は不要です。再接続後に近傍探索クエリが正常応答することを確認します。
- **漏洩防止**: 埋め込みベクトルおよびDiskANNインデックスページには元テキストの意味情報が反映されうるため、元データと同等の機密区分で管理します。
- **検証項目**:
  - TLS必須接続上でベクトル類似検索クエリが成功することを確認する。
  - DiskANNインデックス領域およびバックアップが暗号化されていることを確認する。
  - ベクトルテーブルのアクセス制御が元コンテンツと同水準であることを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **In-transit & at-rest**: Chinese text segmentation runs inside PostgreSQL; protect search queries and returned snippets with TLS and stored tsvector/dictionary data with volume encryption.
- **Key & credential handling**: zhparser has no internal key manager; protect custom dictionary files with OS permissions, integrity checks, and host-level disk encryption.
- **Rotation & renewal**: TLS certificate and storage key rotations require no zhparser dictionary rebuild; reconnect clients and verify segmented search queries match baseline behavior.
- **Leakage prevention**: Full-text vectors built from sensitive Chinese documents still expose term presence; restrict indexing and search view access to authorized roles only.
- **Verification items**:
  - Verify segmented full-text search queries succeed over TLS-enforced connections.
  - Confirm custom dictionary files cannot be modified by unprivileged OS users.
  - Review indexed text columns to prevent unintended exposure via tsvector.

### JA
- **通信・保存暗号化**: 中国語テキスト分割はPostgreSQL内部で実行されるため、検索クエリ・スニペット通信はTLSで、保存済みtsvectorや辞書データはボリューム暗号化で保護します。
- **鍵・認証情報の扱い**: zhparserは内部鍵管理機能を持たないため、カスタム辞書ファイルはOS権限・整合性確認・ホストレベルのディスク暗号化で保護します。
- **ローテーション・更新影響**: TLS証明書やストレージ鍵の更新でzhparser辞書の再構築は不要です。再接続後に分割検索結果が基準動作と一致することを確認します。
- **漏洩防止**: 機微な中国語文書から生成した全文検索ベクトルにも語句の存在情報が残りうるため、インデックス作成と検索ビューの参照権限を認可ロールに限定します。
- **検証項目**:
  - TLS必須接続上で分割全文検索クエリが成功することを確認する。
  - カスタム辞書ファイルを非特権OSユーザーが変更できないことを確認する。
  - tsvector経由で意図しない語句情報が露出しないよう対象列を見直す。
