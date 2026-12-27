# プライバシーポリシー — pgextwin カタログ Web サイトおよび CLI

- 言語: [English](privacy-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。最終公開 URL およびスラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 発効日: `{{EFFECTIVE_DATE}}`（Phase B 公開切替前は未確定）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1322`（`docs/clean-website-privacy-terms-accessibility-pack-v1/drafts/website/privacy-ja.md`）

## 1. 静的サイトおよびデータ収集の最小化

pgextwin カタログ Web サイトは、GitHub Pages 上で配信する静的ドキュメントおよびカタログサイトとして設計しています。ユーザーアカウント登録、ログインセッション、コメント入力欄は設けず、利用者の個人プロフィール情報を直接収集・保存しません。

## 2. ホスティング事業者のアクセスログ

本静的サイトは GitHub Pages 経由で配信されるため、標準的なサーバーアクセスログ（IP アドレス、ブラウザのユーザーエージェント、リファラ、アクセスパス等）は GitHub のプライバシー声明に従って取り扱われます。pgextwin メンテナ側で独自のアプリケーションサーバーを運用したり、生の IP ログを保存したりすることはありません。

## 3. 任意のアクセス解析（Phase B 承認後のみ）

Phase B 公開時または公開後に集計的なウェブ解析（`{{GA_ID}}`、staging リハーサル `#1307` 参照）が明示的に承認・有効化された場合、ドキュメントの利用状況を把握する目的のみで集計的な `page_view` 指標を取得することがあります。pgextwin の静的ページから個人を特定する情報を意図的に送信することはありません。Phase B 公開切替が承認されるまでアクセス解析は無効であり、`{{GA_ID}}` は未確定です。

## 4. `pgextwin` CLI のプライバシーと非侵襲スコープ

検証済み CLI 1.0 契約（`pgextwin.catalog.feed/v1`）に基づき、`pgextwin` CLI が提供するコマンドは `pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help` のみです。

- **テレメトリ非送信**: CLI は利用状況テレメトリ、クラッシュレポート、ホスト構成情報、PostgreSQL データベース内容を外部送信しません。
- **公開 HTTPS 取得のみ**: `list` および `download` は公開カタログフィード（`pgextwin.catalog.feed/v1`）と拡張アーカイブを HTTPS 経由で取得し、`verify` は取得済みステージングディレクトリに対してローカルで SHA-256 および署名を検証します。
- **ローカル環境非改変**: CLI は PostgreSQL サーバー本体、データベースカタログ、Windows レジストリ、外部設定ファイルを変更せず、独自の `PGEXTWIN_*` 環境変数も定義しません。

## 5. 外部リンクおよび第三者のポリシー

カタログやドキュメントからリンクしている上流拡張リポジトリ、外部配布ミラー、その他外部サイトにおけるデータ取り扱いは、各提供元のプライバシーポリシーに従います。pgextwin は外部サイトの運用やデータ収集を管理しません。

## 6. プライバシーに関するお問い合わせ・関連文書

公開切替後のプライバシーに関するお問い合わせは `{{PRIVACY_CONTACT_EMAIL}}`（Phase B 前は未確定）までご連絡ください。セキュリティ脆弱性や機微な個人情報を公開 Issue に投稿せず、`SECURITY_ja.md` の非公開報告手順に従ってください。

- 対訳: [Privacy Policy (EN)](privacy-en.md)
- 関連ポリシー文書: [利用規約](terms-ja.md) | [アクセシビリティ声明](accessibility-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `README_ja.md` | `website-copy-ja.md` | `SECURITY_ja.md` | `SUPPORT_ja.md` | `faq-ja.md` | `CODE_OF_CONDUCT_ja.md`
