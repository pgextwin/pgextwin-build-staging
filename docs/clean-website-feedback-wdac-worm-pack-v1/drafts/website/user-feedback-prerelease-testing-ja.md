# ユーザーフィードバック・プレリリース検証ガイド

最終更新日: {{LAST_UPDATED_DATE}}

早期検証ユーザーからのフィードバックは、正式リリース前に Windows 環境固有の課題を発見するうえで重要です。本ガイドでは、プレリリース版の `pgextwin` を安全に試し、再現可能な形でフィードバックを共有する手順を説明します。

## プレリリース版を既存環境と分離して検証する

`pgextwin` はインストーラ・外部設定ファイル・独自環境変数（`PGEXTWIN_*`）を必要としないため、本番用バイナリに影響を与えずに別フォルダで検証できます。

1. プレリリース版は必ず {{DOWNLOAD_PAGE_URL}} から案内される公式チャネルより入手する。
2. 検証用バイナリを独立した ASCII フォルダ（例: `C:\pgextwin-preview\pgextwin.exe`）へ配置し、フルパス指定で実行する。
3. 検証用のダウンロード先は使い捨ての新規 `--output DIR`（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）とし、本番ステージング領域と完全に分離する。

```powershell
C:\pgextwin-preview\pgextwin.exe --version
C:\pgextwin-preview\pgextwin.exe list --origin central --pg 17 --arch x64 --json
C:\pgextwin-preview\pgextwin.exe download --all --origin standalone --pg all --arch x64 --output C:\pgextwin-preview\stage-test01
C:\pgextwin-preview\pgextwin.exe verify C:\pgextwin-preview\stage-test01 --json
```

## フィードバックに含めるべき情報

社内の機密情報を伏せたまま再現性を確保するため、以下の情報を添えてください。

- `pgextwin --version` の正確な出力。
- 実行したコマンドおよびフィルタ指定（`--origin`, `--pg`, `--arch`, `--category`, `--json`）。
- Windows OS バージョンおよび使用シェル（PowerShell 5.1 / PowerShell 7+ / `cmd.exe`）。
- 社内ホスト名や内部パスをマスクしたコマンド出力または `--json` 結果。

## フィードバック提出先

- フィードバック・課題報告窓口: {{FEEDBACK_CHANNEL_URL}}
- 一般サポート窓口: {{SUPPORT_CHANNEL_URL}}
- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
