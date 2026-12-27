# ユーザビリティ・情報設計ガイド（Usability and Information Architecture Guide）

このガイドでは、Windows 上の PostgreSQL 管理者が目的の情報へ素早く到達できるよう、**pgextwin** 公式サイトのナビゲーション階層、タスク起点の情報設計、および検索・視認性の基準を定めます。

## タスク起点の情報設計

公式サイトのドキュメントは、非侵襲な **pgextwin** CLI 1.0 契約（`list`、`download`、`verify`、`COMMAND --help`、`--version`）に基づく利用者の実務タスクを軸に整理します。

- **導入・全体像の把握**: Getting Started、Quickstart、Concepts、Glossary などの初回向け導線
- **取得と検証**: Download/Verify、オフライン・エアギャップ手順、プロキシ・ネットワーク、設定リファレンス
- **運用と診断**: 運用ランブック、インシデント対応、メンテナンス、エラーメッセージ・診断、既知の制限
- **ガバナンスと信頼性**: ライセンス・第三者通知、セキュリティ方針、サプライチェーン監査、バージョニング・非推奨方針

## ナビゲーションと導線のルール

- **日英構造の対称性**: 英語版（`en`）と日本語版（`ja`）でセクション構成・見出し階層・URL スラッグを揃え、言語切替時に閲覧コンテキストが失われないようにします。
- **明確な主要導線**: トップページから Getting Started（`{{GETTING_STARTED_GUIDE_URL}}`）、CLI Reference（`{{CLI_REFERENCE_GUIDE_URL}}`）、Download/Verify（`{{DOWNLOAD_VERIFY_GUIDE_URL}}`）へ迷わず到達できる導線を設けます。
- **意味の伝わるリンク文言**: 「こちら」などの曖昧な表現を避け、「エラーメッセージ・診断ガイド」のように遷移先が分かる文言を使用します。
- **浅い階層構造**: 主要ガイドへトップナビゲーションまたは目次から少ないクリック数で到達できる構成を維持します（最終的なメニュー階層は公開適用時に要確認）。

## 検索性と読みやすさ（スキャン性）

- 各ページの冒頭で、対象読者と適用範囲を 1 文で明示します。
- 簡潔な見出し（`##`、`###`）と短い段落を用い、`pgextwin list`・`pgextwin download`・`pgextwin verify` などのコマンド例が一目で分かる構成にします。
- PowerShell 実行例は `--pg`・`--arch`・`--origin`・`--output`・`--json` を明示した自己完結形式で記載します。

## 関連ガイド

- アクセシビリティ方針および技術基準: `{{ACCESSIBILITY_GUIDE_URL}}`
- インクルーシブデザインと平易な表現基準: `{{INCLUSIVE_DESIGN_GUIDE_URL}}`
- ドキュメントスタイル・トーン指針: `{{DOCUMENTATION_STYLE_GUIDE_URL}}`
- 検索発見性と内部リンク設計: `{{DISCOVERABILITY_INDEXING_GUIDE_URL}}`
