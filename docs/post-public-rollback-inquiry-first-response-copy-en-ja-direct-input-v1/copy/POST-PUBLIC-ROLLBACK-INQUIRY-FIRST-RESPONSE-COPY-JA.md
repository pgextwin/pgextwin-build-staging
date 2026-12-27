# 正式公開後 切り戻し／ロールバック問い合わせ一次対応文案（日本語）

> **公開ステータス**: 切替前直接入力ドラフトです。未確定の実値は Phase B 切替・正式公開（`{{RELEASE_DATE}}`）まで全件 `null` トークン＋解消条件のまま維持します。  
> **反映方針**: 個人メールアドレスは一切公開しません（`mailto:` 0件）。切り戻し・アンインストール手順のご相談は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、切り戻し原因となったリグレッション不具合報告は公開 Issue（`{{PUBLIC_BUILD_ISSUES_URL}}`／`{{PUBLIC_CATALOG_ISSUES_URL}}`）、セキュリティ起因の緊急対応は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ集約します。  
> **文案非掲載の台帳トークン**: `{{GA_ID}}`（W5 SEO 工程の測定台帳のみで管理し、切り戻し／ロールバック問い合わせ文案には掲載しません）。

---

### RO-01: 切り戻し／ロールバック 問い合わせ窓口案内・バックアップ優先の初回確認

pgextwin の拡張パッケージまたは CLI 更新の切り戻しについてお問い合わせいただきありがとうございます。

**追加操作を行う前に、最新の検証済みデータベースバックアップが確保されていることを必ずご確認ください。** 個人メールアドレスは公開しておらず、メールでのサポート受付は行っていません。安全にご案内するため、GitHub Discussions（`{{DISCUSSIONS_URL}}`）— リグレッション不具合の報告は `{{PUBLIC_BUILD_ISSUES_URL}}` — にて以下の情報をご共有ください。

- **更新前後のバージョン**: `{{PUBLIC_CATALOG_SITE_URL}}` 上の拡張名、稼働していた旧バージョン、更新先バージョン、CLI バージョン（`{{CLI_RELEASE_TAG}}`）
- **データベーススキーマの状態**: `ALTER EXTENSION ... UPDATE` を既に実行済みかどうか
- **利用環境**: Windows x64 バージョンおよび PostgreSQL メジャーバージョン（認証情報・内部ホスト名は伏せてください）
- **参照ガイド**: `{{PUBLIC_UPGRADE_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

切り戻しのきっかけがセキュリティ脆弱性の疑いである場合は公開スレッドへ投稿せず、**GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）より非公開でご連絡ください。

---

### RO-02: 拡張バイナリ更新直後の切り戻し案内（`ALTER EXTENSION` 適用前）

`ALTER EXTENSION ... UPDATE` が未実行であることをご確認いただきありがとうございます。

Windows 上のバイナリ／SQL ファイルのみ差し替えた段階であれば、以下の手順で切り戻せます。
1. ロード済みの DLL を安全に解放するため、PostgreSQL の Windows サービスを停止してください。
2. 事前に検証済みの旧バージョンアーカイブから `lib` および `share\extension` へファイルを戻してください（戻す前に `{{PUBLIC_UPGRADE_GUIDE_URL}}` の手順で SHA-256 と Authenticode 署名を再確認してください）。
3. PostgreSQL サービスを起動し、`SELECT extname, extversion FROM pg_extension;` で意図した旧状態に戻っているかご確認ください。

---

### RO-03: `ALTER EXTENSION ... UPDATE` 適用後のデータベース切り戻し案内（バックアップ復元とダウングレード制約）

`ALTER EXTENSION ... UPDATE` が既に実行済みである旨ご共有いただきありがとうございます。

多くの PostgreSQL 上流拡張では、スキーマ変更や内部データ形式変更を安全に逆変換できないため、自動ダウングレード SQL スクリプトは提供されていません。
- **推奨される安全な切り戻し**: 更新前のデータベースバックアップ（またはポイントインタイムリカバリ）を、対応する旧バージョンの拡張バイナリ環境へ復元してください（`{{PUBLIC_UPGRADE_GUIDE_URL}}`）。
- **バージョン混在の回避**: 更新済みカタログ状態の PostgreSQL に対して旧バージョンの DLL だけを戻すと、ロード失敗や実行時クラッシュの原因になるためお控えください（`{{PUBLIC_CATALOG_SITE_URL}}`）。

---

### RO-04: 拡張の安全なアンインストール・`shared_preload_libraries` 戻し案内文案

導入取り消しに伴うクリーンなアンインストール手順についてご質問ありがとうございます。

Windows 環境で拡張を安全に削除する手順は以下のとおりです。
1. 対象拡張を使用している各データベースで依存オブジェクトを確認したうえ、`DROP EXTENSION <拡張名>;` を実行してください（`CASCADE` は依存オブジェクト削除の影響を確認したうえでのみ使用してください）。
2. `postgresql.conf` の `shared_preload_libraries` に追記していた場合は該当項目を削除し、PostgreSQL サービスを再起動してください。
3. ライブラリが解放された状態（または PostgreSQL サービス停止中）で、`{{PUBLIC_UPGRADE_GUIDE_URL}}` および `{{PUBLIC_DOCS_URL}}` の手順に沿って `lib` と `share\extension` から対象ファイルを削除してください。

---

### RO-05: `pgextwin` CLI 本体の切り戻し・既知の安定バージョン固定案内文案

`pgextwin` CLI（`{{CLI_RELEASE_TAG}}`）本体の切り戻しおよび既知の安定バージョン固定についてご質問ありがとうございます。

- **CLI 本体の切り戻し**: `{{PUBLIC_DOCS_URL}}` の手順で SHA-256 チェックサムおよび Authenticode 署名を確認済みの旧公式 CLI 実行ファイルへ差し替えてください。
- **バージョン固定運用**: 再現性のある組織内運用（公開基準日参照: `{{RELEASE_DATE}}`）では、検証済み拡張アーカイブとチェックサム記録を社内アーティファクト保管庫に保持し、`{{PUBLIC_UPGRADE_GUIDE_URL}}` および `{{PUBLIC_CATALOG_SITE_URL}}` のバージョン指定手順をご活用ください。

---

### RO-06: 切り戻し原因となったリグレッション／不具合の報告案内文案

切り戻しのお手数をおかけし申し訳ありません。環境が安定しましたら、他の Windows 版 PostgreSQL 利用者への再発防止のため、差し支えない範囲で原因情報をご共有いただけますと幸いです。

- **再現性のあるパッケージ／実行時リグレッション**: 稼働していた旧バージョン、問題が発生したバージョン、PostgreSQL メジャーバージョン、機密情報を除いたエラー出力を添えて `{{PUBLIC_BUILD_ISSUES_URL}}`（カタログ記載不備の場合は `{{PUBLIC_CATALOG_ISSUES_URL}}`）へご報告ください。
- **セキュリティ起因の事象**: **GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）より非公開でご連絡ください。
