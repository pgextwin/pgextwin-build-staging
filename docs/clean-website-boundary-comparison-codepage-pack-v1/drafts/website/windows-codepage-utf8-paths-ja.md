# Windows コンソール文字コード・UTF-8 出力・ASCII パス規約ガイド

最終更新日: {{LAST_UPDATED_DATE}}

日本語版 Windows（従来のコンソールで `CP932` が既定となる環境など）を含む非英語ロケールの Windows 環境では、CLI 出力のリダイレクトやフォルダ命名で文字コード起因の問題が起きることがあります。本ガイドでは、どのロケールの Windows でも `pgextwin` を安定実行するためのルールをまとめます。

## `--output DIR` の厳格な ASCII 命名ルール

`pgextwin download` では、`--output DIR` に指定する新規フォルダ名にロケール非依存のルールが適用されます。

- フォルダ名に使用できるのは **ASCII 英数字・`-`・`_` のみ**です。
- 日本語（全角文字）やアクセント付き文字、空白を含む新規フォルダ名は使用できません。
- Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）は拒否されます。
- 親ディレクトリは既存であり、指定フォルダ自体は新規である必要があります。

英語版・日本語版 Windows 間でスクリプトや `pgextwin verify DIR` の挙動を完全に統一するため、親ディレクトリも `C:\pgextwin-staging\pg17-x64-run01` のように ASCII パスで管理することを推奨します。

## `--json` 出力を UTF-8 で安全に保存する

Windows PowerShell 5.1 では `>` リダイレクトの既定エンコーディングが UTF-16LE であるのに対し、PowerShell 7 以降では BOM なし UTF-8 です。`pgextwin list --json` や `pgextwin verify DIR --json` の結果を後続ツールや他環境へ渡す場合は、明示的に UTF-8 を指定してください。

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
pgextwin list --origin central --pg 17 --arch x64 --json | Set-Content -Encoding utf8 .\catalog-pg17-x64.json
pgextwin verify C:\pgextwin-staging\pg17-x64-run01 --json | Set-Content -Encoding utf8 .\verify-pg17-x64.json
```

`cmd.exe` を使用して UTF-8 の JSON ファイルを出力したい場合は、リダイレクト前に `chcp 65001` でコードページを UTF-8 へ切り替えてください。

## 各ロケール環境での基本動作確認

`pgextwin` は独自環境変数（`PGEXTWIN_*`）や外部設定ファイルを読み込みません。日本語版など任意のロケール環境では、まず以下でコンソール出力を確認できます。

```powershell
pgextwin --version
pgextwin download --help
```

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
