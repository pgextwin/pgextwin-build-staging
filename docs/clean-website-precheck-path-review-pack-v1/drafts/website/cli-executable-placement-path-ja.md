# Windows `PATH`・実行ファイル配置・複数 CLI バージョン共存ガイド

最終更新日: {{LAST_UPDATED_DATE}}

`pgextwin` は外部設定ファイルや独自環境変数（`PGEXTWIN_*`）を必要としない自己完結型の Windows CLI です。ユーザー単位またはサーバー共通のツールフォルダへ簡潔に配置でき、バージョン検証時には複数リリースの CLI を安全に共存させられます。

## 推奨される実行ファイルの配置パターン

- **個人用ワークステーション**: `%LOCALAPPDATA%\pgextwin\` のようなユーザー管理の ASCII フォルダへ `pgextwin.exe` を配置し、ユーザー環境変数 `PATH` に追加する。
- **共有サーバー・CI ランナー**: `C:\tools\pgextwin\` のような読み取り専用管理フォルダへ配置し、一般ユーザーには実行権限のみを付与して上書きを防ぐ。

配置前には必ず {{DOWNLOAD_PAGE_URL}} から入手した公式バイナリであることを検証してください。

## 実行されるバイナリを事前に確認する

端末上に複数の `pgextwin.exe` が存在する場合、`download` や `verify` を実行する前にどのパスが解決されるか確認してください。

```powershell
Get-Command pgextwin
where.exe pgextwin
pgextwin --version
```

## 複数 CLI バージョンを安全に共存・比較する

本番スクリプトへ影響を与えずに新リリースの `pgextwin` を試す場合は、別名のフォルダ（例: `C:\tools\pgextwin-candidate\pgextwin.exe`）へ配置し、フルパス指定で実行します。

```powershell
C:\tools\pgextwin-candidate\pgextwin.exe --version
C:\tools\pgextwin-candidate\pgextwin.exe verify .\stage-pg17-x64 --json
```

`pgextwin` はグローバル設定やレジストリ状態を持たないため、別フォルダに共存させた複数バージョン同士が干渉することはありません。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
