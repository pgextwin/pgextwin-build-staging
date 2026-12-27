# 正式公開後 アンインストール／削除問い合わせ一次対応文案（日本語）

> **公開ステータス**: 切替前直接入力ドラフトです。未確定の実値は Phase B 切替・正式公開（`{{RELEASE_DATE}}`）まで全件 `null` トークン＋解消条件のまま維持します。  
> **反映方針**: 個人メールアドレスは一切公開しません（`mailto:` 0件）。削除手順や環境相談は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、再現性のある削除不具合や手順不足は公開 Issue（`{{PUBLIC_BUILD_ISSUES_URL}}`／`{{PUBLIC_CATALOG_ISSUES_URL}}`）、セキュリティに関わるご連絡は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ集約します。  
> **文案非掲載の台帳トークン**: `{{GA_ID}}`（W5 SEO 工程の測定台帳のみで管理し、アンインストール／削除問い合わせ文案には掲載しません）。

---

### UN-01: アンインストール／削除 問い合わせ窓口案内・削除前確認項目

PostgreSQL 拡張または pgextwin CLI のアンインストール／削除についてお問い合わせいただきありがとうございます。

**データベース側の拡張を削除する前に、最新の検証済みバックアップが確保されていることを必ずご確認ください。** 個人メールアドレスは公開しておらず、メールでのサポート受付は行っていません。GitHub Discussions（`{{DISCUSSIONS_URL}}`）— 再現性のある削除不具合の場合は `{{PUBLIC_BUILD_ISSUES_URL}}` — にて以下の情報をご共有ください。

- **削除対象**: `{{PUBLIC_CATALOG_SITE_URL}}` 上の拡張名および／または CLI リリース（`{{CLI_RELEASE_TAG}}`）
- **利用環境**: Windows x64 バージョンおよび PostgreSQL メジャーバージョン
- **現在の症状**: SQL またはファイル削除時のエラーメッセージ（認証情報・機密パスは伏せてください）
- **参照ガイド**: `{{PUBLIC_UNINSTALL_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

セキュリティ脆弱性に関わるご連絡は公開スレッドへ投稿せず、**GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）をご利用ください。

---

### UN-02: データベース側の拡張削除（`DROP EXTENSION` と依存オブジェクト確認）一次対応文案

PostgreSQL データベース側からの安全な拡張削除手順についてご質問ありがとうございます。

ディスク上のバイナリファイルを削除する前に、以下を実施してください。
1. 各データベースで `SELECT extname, extversion FROM pg_extension;` を実行し、対象拡張が有効化されているデータベースをすべて特定します。
2. 該当する各データベース上で `DROP EXTENSION <拡張名>;` を実行します。
3. テーブル・ビュー・インデックス・関数などの依存オブジェクトがある旨のエラーが出た場合は、影響を事前に確認したうえで判断してください（`DROP EXTENSION <拡張名> CASCADE;` は依存オブジェクトも恒久的に削除するためご注意ください。参照: `{{PUBLIC_UNINSTALL_GUIDE_URL}}`）。

---

### UN-03: 拡張ファイル削除・`shared_preload_libraries` 解除・Windows DLL ロック解消 一次対応文案

ファイル削除やサービス再起動エラーのご共有ありがとうございます。

Windows 環境では削除順序を誤るとファイルロックや PostgreSQL 起動失敗が発生します。以下の順序で実施してください。
1. `postgresql.conf` の `shared_preload_libraries` に対象ライブラリを記載している場合は、先にその記述を削除してください。
2. ロード済み DLL を解放するため、PostgreSQL の Windows サービスを停止してください。
3. `{{PUBLIC_UNINSTALL_GUIDE_URL}}` および `{{PUBLIC_DOCS_URL}}` に従い、`lib` および `share\extension` から対象拡張のファイルを削除してください（`Program Files` 配下の場合は管理者権限のターミナルを使用してください）。
4. PostgreSQL サービスを再起動し、エラーなく起動することをご確認ください。

---

### UN-04: `pgextwin` CLI 本体・ローカルキャッシュ・Windows PATH 設定の削除案内文案

`pgextwin` CLI（`{{CLI_RELEASE_TAG}}`）本体の完全削除手順についてご質問ありがとうございます。

- **CLI 実行ファイル**: 配置したフォルダから `pgextwin.exe` を削除してください。
- **ローカルキャッシュ／ダウンロードファイル**: 利用時に作成されたローカルの署名フィードキャッシュや `.zip` アーカイブ保存先を削除してください（`{{PUBLIC_UNINSTALL_GUIDE_URL}}`）。
- **Windows PATH 設定**: ユーザーまたはシステム環境変数 `PATH` に CLI フォルダを手動追加していた場合は、Windows の環境変数設定から削除してください。

なお、`pgextwin.exe` を削除しても、既に PostgreSQL ディレクトリへ配置済みの拡張ファイル自体は自動削除されません（`{{PUBLIC_DOCS_URL}}`）。

---

### UN-05: 削除完了後のクリーン状態確認・PostgreSQL サービス健全性確認 一次対応文案

削除手順の実施ありがとうございます。

アンインストール後に環境がクリーンであることを確認するため（基準日参照: `{{RELEASE_DATE}}`）、以下をご確認ください。
1. すべてのデータベースで `SELECT extname FROM pg_extension;` に対象拡張が残っていないこと。
2. `SELECT name FROM pg_available_extensions;` に削除した拡張の制御ファイルが残っていないこと。
3. 最新の PostgreSQL 起動ログに、欠損ライブラリに関する警告やエラーが出ていないこと。

代替拡張をお探しの場合は `{{PUBLIC_CATALOG_SITE_URL}}` をご参照ください。

---

### UN-06: 削除できないファイルロック・権限エラー・手順不足のエスカレーション案内文案

`{{PUBLIC_UNINSTALL_GUIDE_URL}}` の手順を実施しても Windows のファイルロック、`Access denied` エラー、または残存ファイルが解消しない場合は以下よりご連絡ください。

- **環境面の切り分け相談**: Windows バージョン、PostgreSQL メジャーバージョン、機密情報を除いたエラー文を GitHub Discussions（`{{DISCUSSIONS_URL}}`）へご投稿ください。
- **再現性のある削除不具合・手順不備**: CLI／パッケージ削除の不具合は `{{PUBLIC_BUILD_ISSUES_URL}}`、ドキュメントの削除手順不足は `{{PUBLIC_CATALOG_ISSUES_URL}}` へ Issue を作成してください。
- **セキュリティに関わる懸念**: **GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）をご利用ください。
