# CI 連携ガイド（CI）

Windows 環境の CI/CD パイプラインへ `pgextwin` CLI 1.0（`{{CLI_RELEASE_VERSION}}`）を組み込み、再現可能なパッケージ取得と自動検証を実現するための手順です。

## 1. フィルタオプションの明示固定

CI ジョブ間で結果の再現性を保つため、`--origin`・`--pg`・`--arch` を常に明示指定します。

```powershell
pgextwin --version
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output ci_pg17_x64 --json
```

- `--output DIR` はジョブごとに新規のフォルダ名（半角英数字・`-`・`_`、Windows 予約デバイス名不可）を使用してください。

## 2. `pgextwin verify` を必須ゲートとして組み込む

ダウンロード直後に `pgextwin verify DIR --json` を実行し、非ゼロ終了時は直ちにジョブを停止します。

```powershell
$verifyOut = pgextwin verify ci_pg17_x64 --json
if ($LASTEXITCODE -ne 0) {
    Write-Error "Verification failed; stopping CI pipeline."
    exit 1
}
$verifyOut | Out-File -Encoding utf8 ci-verify-report.json
```

## 3. 検証証跡のアーティファクト保存

`ci-verify-report.json` および出力フォルダ内の受領記録（receipt）・署名付きフィード証明を CI のビルド成果物として保管してください（API リファレンス: `{{API_REFERENCE_URL}}`、品質保証ガイド: `{{WEBSITE_QA_JA_URL}}`）。
