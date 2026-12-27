# Issue テンプレート — 日本語（バグ報告・機能／拡張機能追加要望）

> 対訳: [English (`issue-templates-en.md`)](issue-templates-en.md) | ドキュメントハブ: `docs-hub-ja.md`（公開スラッグ未確定: `{{SITE_BASE_URL}}`）  
> PR `#1321`（`bug_report_ja.md` および `feature_request_ja.md`）を統合整理した `.github/ISSUE_TEMPLATE/` 向け適用前整備ドラフトです（Phase B `0/2` 維持）。

## 1. テンプレート A: バグ報告（`.github/ISSUE_TEMPLATE/bug_report_ja.md`）

> **セキュリティ注意**: セキュリティ脆弱性はここへ投稿せず、`SECURITY_ja.md`（`#1378`）に従ってください。  
> 起票前に `troubleshooting-ja.md`（`#1380`）および `SUPPORT_ja.md`（`#1378`）をご確認ください。

- **概要**: ビルド・パッケージ・CLI・`pgextwin.catalog.feed/v1` カタログに関する不具合の要約。
- **環境**:
  - Windows のバージョンおよびアーキテクチャ（`x64` / `x86`）
  - PostgreSQL のメジャー・マイナーバージョン（`15` / `16` / `17` / `18` / `19`）
  - `pgextwin --version`（`{{CLI_RELEASE_TAG}}`、該当する場合）
  - 拡張機能名・バージョン・origin（`central` / `external` / `standalone`）
- **再現手順**:
  1. 実行した正確なコマンド（`pgextwin list` / `pgextwin download` / `pgextwin verify` / `CREATE EXTENSION ...`）
  2. 発生したエラー出力と終了コード
  3. 期待した動作
- **検証状況**: `pgextwin verify DIR --json` は通過しましたか？（`はい` / `いいえ` / `該当なし`）

## 2. テンプレート B: 機能・拡張機能追加要望（`.github/ISSUE_TEMPLATE/feature_request_ja.md`）

- **事前確認**:
  - [ ] カタログの**非収録**リスト（審査済み29件、`website-copy-ja.md`・`#1378` 参照）を確認し、すでに非収録対象として記載されていないことを確認しました。
- **概要**: 要望する拡張機能・CLI 機能・カタログ改善の内容。
- **上流・ライセンス情報（拡張機能追加要望の場合）**:
  - 上流リポジトリ／公式 URL
  - 上流ライセンス（SPDX 識別子およびライセンスファイル所在）
  - 対象 PostgreSQL メジャーバージョン（`15` / `16` / `17` / `18` / `19`）
  - 既知の Windows `x64` / MSVC ビルド要件や同梱依存ライブラリ
- **背景・目的**: Windows 版 PostgreSQL 利用者にとっての有用性。

## 3. 関連ドキュメント

- **行動規範・Pull Request テンプレート**: `CODE_OF_CONDUCT_ja.md`、`PULL_REQUEST_TEMPLATE_ja.md`
- **貢献・セキュリティ・サポート**: `CONTRIBUTING_ja.md`（`#1375`）、`SECURITY_ja.md`、`SUPPORT_ja.md`（`#1378`）、`troubleshooting-ja.md`（`#1380`）
- **ドキュメントハブ**: `docs-hub-ja.md`（`#1374`、公開スラッグ未確定: `{{SITE_BASE_URL}}`）
