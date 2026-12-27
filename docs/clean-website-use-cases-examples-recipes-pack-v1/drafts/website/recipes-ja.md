# 運用レシピ（Recipes）

`pgextwin` CLI 1.0（`{{CLI_RELEASE_VERSION}}`）と安全な Windows PostgreSQL 運用手順を組み合わせた定型レシピ集です。

## レシピ 1: オフライン環境への持ち込みバンドル作成

1. インターネット接続可能な作業端末で新規 ASCII フォルダへダウンロード・検証します。
   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output bundle_pg17_x64
   pgextwin verify bundle_pg17_x64 --json
   ```
2. `bundle_pg17_x64` フォルダ全体（受領記録および署名付きフィード証明を含む）をオフラインの Windows サーバーへコピーします。
3. 持ち込み先サーバー上で `pgextwin verify bundle_pg17_x64` を再実行し、転送中の破損がないことを確認します。
4. インストールガイド（`{{INSTALL_GUIDE_URL}}`）に従って手動配置します。

## レシピ 2: PostgreSQL メジャーバージョン更新（PG 15〜19）前の事前準備

1. 移行元クラスタで導入済み拡張を確認します（`SELECT extname, extversion FROM pg_extension;`）。
2. 移行先メジャーバージョン向けのバイナリを専用の新規フォルダへ取得・検証します（例: PG 18 への移行）。
   ```powershell
   pgextwin download NAME --pg 18 --arch x64 --output stage_pg18_x64
   pgextwin verify stage_pg18_x64
   ```
3. 配置および SQL アップグレード手順はアップグレード・アンインストールガイド（`{{UPGRADE_UNINSTALL_GUIDE_URL}}`）に従って実施します。

## レシピ 3: CI での PowerShell 検証ゲート

```powershell
$verifyJson = pgextwin verify bundle_pg17_x64 --json
if ($LASTEXITCODE -ne 0) {
    Write-Error "pgextwin verify failed; aborting deployment."
    exit 1
}
$verifyJson | Out-File -Encoding utf8 verify-result.json
```

## レシピ 4: ダウンロード中断時の安全なやり直し

受領記録（receipt）および署名付きフィード証明は、指定した全対象の取得が成功した場合にのみ `DIR` 内へ保存されます。中断や `pgextwin verify DIR` の失敗が起きたフォルダは配置に使用せず、ASCII 命名規則（半角英数字・`-`・`_`、Windows 予約デバイス名不可）を満たす新規の `--output NEW_DIR` を指定して `pgextwin download` と `pgextwin verify NEW_DIR` をやり直してください。
