# 複数ステージングディレクトリの一括オフライン検証ガイド

最終更新日: {{LAST_UPDATED_DATE}}

PostgreSQL `15`〜`19`、`x64`/`x86`、`standalone` ツールなど複数のステージングバンドルを並存管理しているチームでは、保管済みフォルダ全体をまとめて定期検証したい場面があります。本ガイドでは `pgextwin verify` を使った安全な一括検証ループの例を紹介します。

## ディレクトリ単位での `pgextwin verify` の動作

`pgextwin verify DIR` は、アーキテクチャフィルタなし・ネットワーク通信なしで、指定した1つのステージングディレクトリ全体を完了レシートおよび署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）と照合します。複数バンドルを検証する場合は、各ディレクトリを1つずつ巡回し、終了コードと `--json` 結果を個別に記録します。

## PowerShell による複数ディレクトリ一括検証ループ例

```powershell
$root = "C:\pgextwin-archive"
Get-ChildItem -Path $root -Directory | ForEach-Object {
    $dir = $_.FullName
    $report = Join-Path "C:\pgextwin-reports" ("verify-" + $_.Name + ".json")
    pgextwin verify $dir --json | Set-Content -Encoding utf8 $report
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Verification failed for: $dir"
    }
}
```

## 検証失敗ディレクトリが見つかった場合の対処

一括検証でいずれかのフォルダが失敗した場合は、以下を実施してください。

1. 失敗したディレクトリ内のファイルをその場で上書き・手動修復しないでください。
2. ディレクトリ別に保存した `--json` レポートを確認し、ファイル欠損や改変（ウイルス対策ソフトによる隔離やコピー中断等）の原因を特定します。
3. 新規の ASCII フォルダ `--output DIR`（Windows 予約デバイス名不可）へ再取得するか、検証済みの読み取り専用アーカイブから復元したうえで再度 `pgextwin verify DIR` を実行してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
