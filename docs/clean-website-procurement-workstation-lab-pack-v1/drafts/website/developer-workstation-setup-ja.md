# 開発者ワークステーション・ローカルサンドボックス環境ガイド

最終更新日: {{LAST_UPDATED_DATE}}

本ガイドでは、Windows 上で日々の開発・検証を行う開発者向けに、`pgextwin` を使って拡張機能バイナリを安全にステージング・検証するローカル作業環境の整え方を紹介します。

## プロジェクト単位のステージング作業領域を用意する

ワークステーション上に専用の親フォルダ（例: `C:\dev\pgextwin-staging`）を用意し、検証のたびに分かりやすい新規 `--output DIR` へ出力すると管理しやすくなります。

- フォルダ名には ASCII 英数字・`-`・`_` のみを使用してください（例: `pg17-x64-postgis`）。
- Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）は避けてください。
- 既存の PostgreSQL インストール先フォルダを直接 `--output DIR` に指定しないでください。`pgextwin` は新規フォルダを前提とし、PostgreSQL への自動インストールは行いません。

## ローカル PostgreSQL バージョンに合う拡張機能を探す

まず `pgextwin` のバージョンを確認し、手元の PostgreSQL メジャーバージョン（`15`〜`19`）とアーキテクチャ（`x64` / `x86`）に合わせてカタログを検索します。

```powershell
pgextwin --version
pgextwin list --query pgvector --pg 17 --arch x64
```

特定の PostgreSQL メジャーに紐づかない `standalone` ツールを確認したい場合は、数値の `--pg` を指定せずに検索します。

```powershell
pgextwin list --origin standalone --arch x64
```

## 単体拡張機能のステージングと検証

必要な拡張機能を新規フォルダへダウンロードし、直ちに `pgextwin verify` で整合性を確認します。

```powershell
pgextwin download pgvector --pg 17 --arch x64 --output .\pg17-x64-pgvector
pgextwin verify .\pg17-x64-pgvector
```

`pgextwin download` は選択全体が成功した場合にのみ完了レシートと署名付きフィード証跡（`pgextwin.catalog.feed/v1`）を保存するため、`pgextwin verify` の合格を確認してからローカル PostgreSQL サンドボックスへ配置できます。

## 一時ステージングフォルダの片付け

`pgextwin` はグローバル設定ファイルや隠し状態を保持しないため、不要になったステージングフォルダを削除し、次回テスト時に別の新規 `--output DIR` を作成するだけでクリーンにやり直せます。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
