# プライバシーポリシー — pgextwin カタログ Web サイトおよび CLI

> 対訳: [English (`site/en/docs/privacy.md`)](../../en/docs/privacy.md) | ドキュメントハブ: `docs-hub-ja.md`（`https://pgextwin.github.io/catalog`） | 発効日: `{{EFFECTIVE_DATE}}`（正式切替日に統一）

## 1. 静的サイトおよびデータ収集の最小化

pgextwin カタログ Web サイトは、GitHub Pages 上で配信する静的ドキュメントおよびカタログサイトとして設計しています。ユーザーアカウント登録、ログインセッション、コメント入力欄は設けず、利用者の個人プロフィール情報を直接収集・保存しません。

## 2. ホスティング事業者のアクセスログ

本静的サイトは GitHub Pages 経由で配信されるため、標準的なサーバーアクセスログ（IP アドレス、ブラウザのユーザーエージェント、リファラ、アクセスパス等）は GitHub のプライバシー声明に従って取り扱われます。pgextwin メンテナ側で独自のアプリケーションサーバーを運用したり、生の IP ログを保存したりすることはありません。

## 3. 任意のアクセス解析

pgextwin では、ドキュメントの利用状況を把握する目的のみで集計的な Google Analytics 4（GA4）ウェブ解析（測定ID `{{GA_ID}}` は公開後の SEO 工程で発行・投入）を有効化します。pgextwin の静的ページから個人を特定する情報を意図的に送信することはありません。

## 4. `pgextwin` CLI のプライバシーと非侵襲スコープ

検証済み CLI 1.0 契約（`pgextwin.catalog.feed/v1`）に基づき、`pgextwin` CLI が提供するコマンドは `pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help` のみです。

- **テレメトリ非送信**: CLI は利用状況テレメトリ、クラッシュレポート、ホスト構成情報、PostgreSQL データベース内容を外部送信しません。
- **公開 HTTPS 取得のみ**: `list` および `download` は公開カタログフィード（`pgextwin.catalog.feed/v1`）と拡張アーカイブを HTTPS 経由で取得し、`verify` は取得済みステージングディレクトリに対してローカルで SHA-256 および署名を検証します。
- **ローカル環境非改変**: CLI は PostgreSQL サーバー本体、データベースカタログ、Windows レジストリ、外部設定ファイルを変更せず、独自の `PGEXTWIN_*` 環境変数も定義しません。

## 5. 外部リンクおよび第三者のポリシー

カタログやドキュメントからリンクしている上流拡張リポジトリ、外部配布ミラー、その他外部サイトにおけるデータ取り扱いは、各提供元のプライバシーポリシーに従います。pgextwin は外部サイトの運用やデータ収集を管理しません。

## 6. プライバシーに関するお問い合わせ・関連文書

本プロジェクトでは個人のメールアドレスを公開していません。一般的なプライバシーに関するお問い合わせは GitHub Discussions をご利用ください。セキュリティ脆弱性や機微な個人情報を公開 Issue や Discussions に投稿せず、`SECURITY_ja.md` に従い GitHub Private Vulnerability Reporting（初回応答7日以内ベストエフォート）からご報告ください。

- **関連ポリシー文書**: [terms.md](terms.md) | [accessibility.md](accessibility.md)
- **関連ドキュメント**: [faq.md](faq.md) | `docs-hub-ja.md` | `README_ja.md` | `website-copy-ja.md` | `SECURITY_ja.md` | `SUPPORT_ja.md` | `CODE_OF_CONDUCT_ja.md`
