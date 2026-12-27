# CLI アップグレード前スモークテスト・回帰検証チェックリスト

最終更新日: {{LAST_UPDATED_DATE}}

本番ステージングホストや CI ランナーの `pgextwin.exe` を {{DOWNLOAD_PAGE_URL}} の新リリースへ差し替える前に、別フォルダへ配置した新バイナリに対して以下のスモークテストを実施してください。

## ステップ1: バージョンと CLI ヘルプ面の確認

候補バイナリをフルパスで実行し、バージョン表記および各サブコマンドのヘルプ出力を確認します。

```powershell
C:\tools\pgextwin-new\pgextwin.exe --version
C:\tools\pgextwin-new\pgextwin.exe list --help
C:\tools\pgextwin-new\pgextwin.exe download --help
C:\tools\pgextwin-new\pgextwin.exe verify --help
```

## ステップ2: 既存の保管済みステージングディレクトリを再検証する

過去に取得・保管した読み取り専用の既知正常ディレクトリに対して `verify` を実行し、後方互換性を確認します。

```powershell
C:\tools\pgextwin-new\pgextwin.exe verify C:\pgextwin-archive\known-good-pg17-x64 --json
```

既存の完了レシートおよび署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）が問題なく合格することを確認してください。

## ステップ3: 新規 `list`・`download`・`verify` の一連スモークテスト

使い捨ての新規 `--output DIR`（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）に対して最小限の一連動作を確認します。

```powershell
C:\tools\pgextwin-new\pgextwin.exe list --origin central --pg 17 --arch x64 --json
C:\tools\pgextwin-new\pgextwin.exe download --all --origin standalone --pg all --arch x64 --output C:\pgextwin-smoke\cli-smoke-01
C:\tools\pgextwin-new\pgextwin.exe verify C:\pgextwin-smoke\cli-smoke-01 --json
```

## ステップ4: 本番差し替えとスモークフォルダの片付け

上記3ステップがすべて合格した後にのみ本番の `pgextwin.exe` を差し替え（即時ロールバック用に旧バイナリは別フォルダへ保管）、`C:\pgextwin-smoke\cli-smoke-01` を削除して完了します。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
