# プライバシー方針（Privacy Policy）— pgextwin カタログ Web サイトおよび CLI

> 対訳: [English (`site/en/docs/privacy.md`)](../../en/docs/privacy.md) | ドキュメントハブ: [ドキュメントハブ](index.md)（`https://pgextwin.github.io/catalog`） | 施行日: `{{EFFECTIVE_DATE}}`

## 1. 静的サイトおよびデータ収集の最小化

pgextwin カタログ Web サイト（`https://pgextwin.github.io/catalog`）は、GitHub Pages 上で配信する静的ドキュメントおよびカタログサイトです。ユーザーアカウント登録、ログインセッション、コメント入力欄は設けず、利用者の個人プロフィール情報を直接収集・保存しません。

## 2. ホスティング事業者のアクセスログ

本静的サイトは GitHub Pages 経由で配信されるため、標準的なサーバーアクセスログ（IP アドレス、ブラウザのユーザーエージェント、リファラ、アクセスパス等）は GitHub のプライバシー声明に従って取り扱われます。pgextwin メンテナ側で独自のアプリケーションサーバーを運用したり、生の IP ログを保存したりすることはありません。

## 3. アクセス解析（Google Analytics 4）

本カタログ Web サイトでは、ドキュメントの利用状況を把握し導線を改善する目的のみで **Google Analytics 4（GA4）**（測定 ID: `{{GA_ID}}`）を利用し、集計的な利用指標（`page_view` 数等）を取得します。

- pgextwin の静的ページから個人を特定する情報（PII）を意図的に送信することはありません。
- 利用者はブラウザのプライバシー設定、コンテンツブロッカー、または Google アナリティクス オプトアウト アドオンにより計測を制限・無効化できます。

## 4. `pgextwin` CLI のプライバシーと非侵襲スコープ

検証済み CLI 1.0 契約（`pgextwin.catalog.feed/v1`）に基づき、`pgextwin` CLI が提供するコマンドは `pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help` のみです。

- **テレメトリ非送信**: CLI は利用状況テレメトリ、クラッシュレポート、ホスト構成情報、PostgreSQL データベース内容を外部送信しません。
- **公開 HTTPS 取得のみ**: `list` および `download` は公開カタログフィード（`pgextwin.catalog.feed/v1`）と拡張アーカイブを HTTPS 経由で取得し、`verify` は利用者が指定した出力先ディレクトリ（`--output DIR`）に対してローカルで SHA-256 および署名を検証します。
- **ローカル環境非改変**: CLI は PostgreSQL 本体、Windows サービス、Windows レジストリを変更せず、外部設定ファイルや独自の `PGEXTWIN_*` 環境変数にも依存しません。

## 5. 外部リンクおよび第三者のポリシー

カタログやドキュメントからリンクしている上流拡張リポジトリ、外部配布ミラー、その他外部サイトにおけるデータ取り扱いは、各提供元のプライバシーポリシーに従います。pgextwin は外部サイトの運用やデータ収集を管理しません。

## 6. 問い合わせ窓口および関連文書

個人メールアドレスは非公開とします。一般的な質問やプライバシーに関するお問い合わせは **GitHub Discussions**（`pgextwin/catalog` または `pgextwin/build`）をご利用ください。セキュリティ脆弱性や機微な個人情報は公開 Issue や Discussions に投稿せず、`pgextwin/build` の `SECURITY_ja.md` に定める **GitHub Private Vulnerability Reporting** へ報告してください（初回応答は 7 日以内のベストエフォート）。

- **関連ポリシー文書**: [利用規約](terms.md) | [アクセシビリティ方針](accessibility.md) | [非推奨化方針](../../../docs/DEPRECATION_ja.md) | [行動規範](../../../CODE_OF_CONDUCT_ja.md)
- **関連ドキュメント**: [ドキュメントハブ](index.md) | [FAQ](faq.md) | [インストールガイド](install.md) | [バージョニング方針](../../../docs/VERSIONING_ja.md)
