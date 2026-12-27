# エンタープライズ調達・セキュリティレビューガイド

最終更新日: {{LAST_UPDATED_DATE}}

本ガイドは、企業の IT 調達担当・情報セキュリティ審査担当・アーキテクトが `pgextwin` の社内導入審査を円滑に進められるよう、ツール固有の事実に基づく設計特性をまとめたものです。

## 実行範囲と非侵襲設計

`pgextwin` はカタログ照会・検証付きダウンロード・オフライン検証に限定された Windows 向けスタンドアロン CLI です。

- **提供コマンド**: `pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin COMMAND --help`、`pgextwin --version` のみ。
- **システム・DB への非変更**: ソフトウェアのインストール・アップグレード・アンインストール、Windows サービスの操作、PostgreSQL データベースへの接続・変更は一切行いません。
- **外部設定・独自環境変数なし**: 外部設定ファイルや独自環境変数（`PGEXTWIN_*`）、外部プラグインの読み込みを行いません。

## 整合性と署名付きフィード検証モデル

`pgextwin download` はダウンロードした全ファイルの元バイト列を再照合し、選択した全項目の取得が成功した場合にのみ完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）を `--output DIR` へ書き出します。

審査担当者はネットワーク接続のない環境でも、以下のコマンドでステージング済みディレクトリ全体を検証できます。

```powershell
pgextwin verify .\staged-bundle-dir --json
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検査します。

## 出力ディレクトリの安全性制約

意図しない上書きを防ぐため、`pgextwin download` は出力ディレクトリに以下の制約を課します。

- `--output DIR` は既存の親ディレクトリ配下にある新規フォルダ名である必要があります。
- フォルダ名は ASCII 英数字・`-`・`_` のみに制限されます。
- Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）は拒否されます。

## ライセンス・ガバナンス・セキュリティ連絡先

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- 公式ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- ライセンス・サードパーティ表記: {{LICENSE_PAGE_URL}}
- セキュリティ報告窓口: {{SECURITY_CONTACT_EMAIL}}
- 一般サポート窓口: {{SUPPORT_CHANNEL_URL}}

注記: 商用 SLA や第三者認証の取得有無については、{{PUBLIC_WEBSITE_URL}} 上に明示公開されていない事項を前提としないでください。
