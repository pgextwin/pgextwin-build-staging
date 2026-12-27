# Windows タスクスケジューラによる定期チェック・整合性検証ガイド

最終更新日: {{LAST_UPDATED_DATE}}

Windows Server の管理者は、`pgextwin` を Windows タスクスケジューラと組み合わせることで、カタログ更新の定期チェックや保管済みステージングディレクトリのオフライン整合性検証を非対話で実行できます。

## 定期実行に適したワークフロー

`pgextwin` は非侵襲かつ外部設定ファイルや独自環境変数（`PGEXTWIN_*`）を必要としないため、以下の2つの定期タスクを安全に自動化できます。

1. **カタログ差分チェック**: 対象 PostgreSQL メジャー（`15`〜`19`）とアーキテクチャ（`x64` / `x86`）を指定して `pgextwin list --json` を定期出力する。
2. **オフライン整合性スイープ**: 保管済みステージングディレクトリに対して `pgextwin verify DIR --json` を定期実行し、取得後の改変・破損・隔離がないことを確認する。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > C:\ops\pgextwin-reports\catalog-pg17-x64.json
pgextwin verify C:\ops\pgextwin-archive\stage-pg17-x64 --json > C:\ops\pgextwin-reports\verify-pg17-x64.json
```

## 定期ステージング実行時のフォルダ命名ルール

`pgextwin download --all` を定期実行してミラースナップショットを作成する場合、`--output DIR` には常に既存親ディレクトリ内の**新規フォルダ名**を指定する必要があります。

- ASCII 英数字・`-`・`_` のみを用いたタイムスタンプや実行識別子を付与してください（例: `stage-pg17-x64-20261227`）。
- 複数回の実行で同じ固定フォルダ名を使い回さず、Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）は避けてください。
- `--all` 実行時は必ず `--origin` と `--arch` を明示指定してください。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\ops\pgextwin-staging\stage-pg17-x64-run01
```

## 実行アカウント権限と非対話運用の注意点

- タスクの実行アカウントには `SYSTEM` やドメイン管理者ではなく、専用の最小権限サービスアカウントを使用してください。
- 書き込み権限はステージング親フォルダとレポート出力先に限定し、アーカイブ済みディレクトリは検証タスクから読み取り専用としてください。
- ラッパースクリプトで標準出力と終了コードの両方を記録し、`verify` または `download` の失敗を運用チームへ確実に通知できる構成にしてください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
