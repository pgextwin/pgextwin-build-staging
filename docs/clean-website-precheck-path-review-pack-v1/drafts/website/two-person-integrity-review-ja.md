# 二名相互検証（フォーアイズ）・職務分離ワークフローガイド

最終更新日: {{LAST_UPDATED_DATE}}

統制要件の厳しい組織では、外部バイナリを取得した担当者と本番展開を承認する担当者を分ける二名相互検証（職務分離）が求められます。`pgextwin` のオフライン `verify` 機能は、この運用をそのまま支える設計になっています。

## 役割1: 取得担当者（ステージングと初回検証）

取得担当者は新規の `--output DIR`（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）へ対象バイナリを取得し、実行条件と検証結果を記録します。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json > intake-list-pg17-x64.json
pgextwin download --all --origin central --pg 17 --arch x64 --output .\intake-pg17-x64-01
pgextwin verify .\intake-pg17-x64-01 --json > intake-verify-pg17-x64.json
```

完了後、`.\intake-pg17-x64-01`（完了レシートと署名付きフィード証跡 `pgextwin.catalog.feed/v1` を含む無改変のディレクトリ）を読み取り専用のレビュー共有領域へ配置します。

## 役割2: 独立レビュアー（オフライン再検証と承認）

別のレビュー専用端末上で、{{DOWNLOAD_PAGE_URL}} から独自に検証・配置した `pgextwin` を用い、第二担当者が以下を確認します。

1. 使用 CLI バージョンが承認済みバージョンであること（`pgextwin --version`）。
2. ステージングディレクトリ全体がオフライン検証に合格すること。

```powershell
pgextwin verify .\intake-pg17-x64-01 --json > review-verify-pg17-x64.json
```

3. 取得した `--origin`・`--pg`・`--arch`・`--category` の範囲が変更依頼内容と一致していることを確認したうえで、本番 DBA への展開を承認する。

## オフライン `verify` が職務分離を強化する理由

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検査し、外部ネットワーク接続・外部設定ファイル・DB 接続のいずれも必要としません。レビュアーは取得担当者の環境に依存せず、全ファイルが署名付きカタログフィード証跡と一致することを独立して確認できます。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
