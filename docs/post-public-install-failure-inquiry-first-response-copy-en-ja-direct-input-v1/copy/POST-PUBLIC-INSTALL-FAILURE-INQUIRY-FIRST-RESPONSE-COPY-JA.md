# 正式公開後 インストール失敗問い合わせ一次対応文案（日本語）

> **公開ステータス**: 切替前直接入力ドラフトです。未確定の実値は Phase B 切替・正式公開（`{{RELEASE_DATE}}`）まで全件 `null` トークンのまま維持します。  
> **反映方針**: 個人メールアドレスは一切公開しません（`mailto:` 0件）。インストール時の環境相談・切り分けは GitHub Discussions（`{{DISCUSSIONS_URL}}`）、再現性のある CLI／パッケージ不具合は公開 Issue（`{{PUBLIC_BUILD_ISSUES_URL}}`／`{{PUBLIC_CATALOG_ISSUES_URL}}`）、改ざん疑いやセキュリティ懸念は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ集約します。  
> **文案非掲載の台帳トークン**: `{{GA_ID}}`（W5 SEO 工程の測定台帳のみで管理し、インストール失敗問い合わせ文案には掲載しません）。

---

### IF-01: インストール失敗 問い合わせ窓口案内・初回確認項目

pgextwin のインストールに関するお問い合わせありがとうございます。

個人メールアドレスは公開しておらず、メールでのサポート受付は行っていません。原因を速やかに切り分けるため、以下の最小限の情報（機密情報はマスク済み）を GitHub Discussions（`{{DISCUSSIONS_URL}}`）— 再現する CLI／パッケージ不具合の場合は `{{PUBLIC_BUILD_ISSUES_URL}}` — にてご共有いただけますでしょうか。

- **利用環境**: Windows のバージョン・アーキテクチャ（x64）および PostgreSQL メジャーバージョン
- **対象拡張・CLI バージョン**: `{{PUBLIC_CATALOG_SITE_URL}}` 上の拡張名および CLI リリース（`{{CLI_RELEASE_TAG}}`）
- **実行コマンドと出力**: 実行したコマンド、終了コード、エラーメッセージ全文（内部ホスト名・パスワード・機密パスは伏せてください）
- **参照ドキュメント**: `{{PUBLIC_TROUBLESHOOTING_URL}}` / `{{PUBLIC_DOCS_URL}}`

なお、アーカイブ改ざんの疑いやセキュリティ脆弱性に関わる場合は公開スレッドへ投稿せず、**GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）より非公開でご連絡ください。

---

### IF-02: 管理者権限（UAC）・PostgreSQL導入先ディレクトリ権限エラー 一次対応文案

エラー内容のご共有ありがとうございます。Windows 上でのインストール時に権限エラーや書き込み失敗が発生する場合、主に次の 3 点が原因となります。

1. **管理者権限の不足**: `C:\Program Files\PostgreSQL\<major>\lib` や `share\extension` への配置には、通常 PowerShell またはコマンドプロンプトを「管理者として実行」する必要があります。
2. **PostgreSQL サービスによるファイルロック**: 既に旧バージョンの拡張 DLL が読み込まれている場合は、PostgreSQL サービスを一時停止してから上書き配置し、その後サービスを再起動してください。
3. **導入先パスの不一致**: CLI（`{{CLI_RELEASE_TAG}}`）に指定した PostgreSQL インストール先ディレクトリが、実際に稼働中のインスタンスと一致しているかご確認ください。

手順の詳細は `{{PUBLIC_TROUBLESHOOTING_URL}}` にもまとめています。再試行しても解消しない場合は、結果を `{{DISCUSSIONS_URL}}` にてお知らせください。

---

### IF-03: PostgreSQLメジャーバージョン不一致・依存DLLロード失敗（CREATE EXTENSION）一次対応文案

状況のご共有ありがとうございます。ファイル配置は完了したにもかかわらず `CREATE EXTENSION` やサーバー起動時に DLL ロードが失敗する場合は、以下をご確認ください。

- **PostgreSQL メジャーバージョンの一致**: 拡張バイナリは Windows x64 の特定 PostgreSQL メジャーバージョン向けにビルドされています（例: PG 16 用バイナリは PG 17 では読み込めません）。`SELECT version();` の結果と `{{PUBLIC_CATALOG_SITE_URL}}` 上の対象バージョンが一致しているかご確認ください。
- **`shared_preload_libraries` の設定要否**: 一部の拡張は `postgresql.conf` の `shared_preload_libraries` にライブラリ名を追記し、PostgreSQL サービスを再起動してから `CREATE EXTENSION` を実行する必要があります。
- **ランタイム依存関係**: 必要な Microsoft Visual C++ 再頒布可能パッケージ（x64）および `{{PUBLIC_DOCS_URL}}` に記載の拡張固有依存ファイルが揃っているかご確認ください。

上記がすべて一致しているにもかかわらず失敗する場合は、機密情報を除いた PostgreSQL サーバーログの抜粋を `{{DISCUSSIONS_URL}}` または `{{PUBLIC_BUILD_ISSUES_URL}}` へご共有ください。

---

### IF-04: SHA-256ハッシュ不一致・署名検証／署名フィード検証失敗 一次対応文案

検証失敗のご報告ありがとうございます。**チェックサムや署名検証エラーを無視して導入を強行しないでください。**

まず次の点をご確認ください。
1. **クリーンな再ダウンロード**: 通信途絶や社内プロキシによる応答改変を切り分けるため、CLI（`{{CLI_RELEASE_TAG}}`）で再取得・再検証を行ってください。
2. **システム時刻・ルート証明書**: Authenticode 署名検証および TLS 検証を正常に行うため、Windows のシステム時刻とルート証明書が最新状態であることをご確認ください。
3. **カタログ記載との照合**: `{{PUBLIC_CATALOG_SITE_URL}}` および `{{PUBLIC_TROUBLESHOOTING_URL}}` の記載と対象バージョンが一致しているかご確認ください。

クリーンな再取得後も公式リリースに対する SHA-256 または署名検証が失敗し続ける場合は、完全性・セキュリティ上の懸念として **GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ非公開でご報告ください。

---

### IF-05: 社内プロキシ・ファイアウォール・TLS・ウイルス対策／SmartScreen検知 一次対応文案

ご利用環境の詳細ありがとうございます。制限のある社内ネットワークや公開直後のリリース（基準日参照: `{{RELEASE_DATE}}`）では、PostgreSQL 以外の環境要因でブロックされることがあります。

- **プロキシ／TLS 復号監視**: `HTTPS_PROXY` や Windows プロキシ設定で GitHub Pages・GitHub Releases への HTTPS 通信が許可されているか、プロキシによる証明書差し替えが発生していないかご確認ください。
- **SmartScreen／ウイルス対策ソフト**: 新規署名バイナリ（`{{CLI_RELEASE_TAG}}`）は、環境によってエンドポイント保護のヒューリスティック検知や隔離対象になる場合があります。隔離ログを確認のうえ、`{{PUBLIC_DOCS_URL}}` の手順に従って Authenticode 署名および SHA-256 ハッシュをご確認ください。

ダウンロード URL の不備やカタログ表記の誤りにお気づきの場合は、`{{PUBLIC_CATALOG_ISSUES_URL}}` または `{{PUBLIC_BUILD_ISSUES_URL}}` よりお知らせください。

---

### IF-06: 途中失敗時のクリーンアップ案内・不具合報告へのエスカレーション文案

途中終了後のご確認ありがとうございます。

再試行前に環境をクリーンな状態へ戻すため、以下の手順をおすすめします。
1. PostgreSQL ディレクトリ配下の `lib` および `share\extension` に失敗した拡張の途中コピーが残っていないか確認し、不完全なファイルがあれば削除してください（DLL がロックされている場合は PostgreSQL サービス停止後に実施してください）。
2. `{{CLI_RELEASE_TAG}}` でアーカイブを再検証し、`{{PUBLIC_TROUBLESHOOTING_URL}}` のチェック項目をご確認ください。
3. サポート対象の Windows x64＋PostgreSQL 環境で再現性のある失敗が続く場合は、機密情報を除いた実行コマンド・終了コード・環境バージョンを添えて `{{PUBLIC_BUILD_ISSUES_URL}}` に不具合報告を作成してください。
