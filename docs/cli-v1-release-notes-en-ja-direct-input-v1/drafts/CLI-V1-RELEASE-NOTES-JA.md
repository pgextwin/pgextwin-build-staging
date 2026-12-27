# pgextwin CLI {{CLI_RELEASE_VERSION}}（`{{CLI_RELEASE_TAG}}`）

- **公開日**: `{{RELEASE_DATE}}`
- **CLI バージョン**: `{{CLI_VERSION}}`
- **対象環境**: Windows x64（`PostgreSQL 15–19`）
- **リリースページ**: `{{CLI_RELEASE_DOWNLOAD_URL}}`
- **実行ファイル URL**: `{{CLI_EXE_URL}}`
- **SHA-256（`pgextwin.exe`）**: `{{CLI_SHA256}}`

## 1. 概要

`pgextwin` は、固定の署名カタログフィード（`{{SIGNED_FEED_ENDPOINT_URL}}`）を参照し、Windows x64 向け PostgreSQL 拡張機能アーカイブの検索・取得・整合性検証を行うコマンドラインツールです。

- **収録範囲**: Windows x64 向け PostgreSQL 15–19 対応 拡張機能 **63件・296枠**。
- **ライセンス・NOTICE**: **83/83 枠**の NOTICE を閉包済み。
- **非収録項目**: 非収録 **29件**および審査理由は別の非収録ページで案内しています。

## 2. コマンドと実契約

- **`pgextwin list`**: 固定の署名カタログからパッケージ一覧を検索します（`--query`, `--origin` [`central|external|standalone|all`], `--pg` [`MAJOR|all`], `--arch` [`x64|x86|all`], `--category` [`extensions|spatial|tools|drivers`], `--parity` [`all` または重複なしカンマ区切り `upstream, noted, custom-port, limited`], `--json`, `--verbose`。`--json` と `--verbose` は併用不可）。
- **`pgextwin download`**: 単体（`NAME`）または一括（`--all --origin ... --pg ... --arch ...`）で署名ピン一致の原本アーカイブを `--output DIR` へ取得し、`pgextwin.download.receipt/v1` を保存します。既存ファイルの上書きは一切行いません（競合時は終了コード `6` / `output_exists`）。`--cache DIR` は `PGEXTWIN_INSTALL_PLAN` 有効ビルドのみ利用可能です。
- **`pgextwin verify DIR`**: `DIR` 内の取得済みアーカイブを `pgextwin.download.receipt/v1` および固定署名カタログと照合します。JSON 出力では `verificationLevel: "INTEGRITY_ONLY"`・`artifactSignatureVerified: false` を返します。
- **`pgextwin install`（計画専用境界）**: `PGEXTWIN_INSTALL_PLAN` 有効ビルドのみ提供（`--version`, `--revision`, `--pg-config`, `--proof-dir`, 任意 `--offline` + `--cache | --bundle`, `--json`）。インストール計画の生成専用であり、**PostgreSQL のファイルやデータベースは一切変更しません**。`--apply` は現候補では未提供であり、終了コード `5`（`install_apply_not_available`）で終了します。

## 3. 固定フィード検証・JSON 出力・終了コード

- **JSON 結果スキーマ**: `pgextwin.cli.result/v1`（正常時は `stdout`、エラー時は `stderr` へ出力）。
- **終了コード**: `0`（正常）、`1`（`internal_error`）、`2`（`invalid_argument` / `ambiguous_target`）、`3`（`no_match`）、`4`（`network_error`）、`5`（検証・信頼・ポリシー失敗／`install_apply_not_available`）、`6`（`local_io_error` / `output_exists` / `unsupported_install_target`）、`130`（`cancelled`）。

## 4. ダウンロード済み実行ファイルの SHA-256 検証（PowerShell）

```powershell
(Get-FileHash .\pgextwin.exe -Algorithm SHA256).Hash.ToLowerInvariant()
# 照合先: {{CLI_SHA256}}
```

## 5. 既知の境界・制限

- 既存出力先の上書きは行いません（終了コード `6`）。
- 現候補では `install --apply` は未提供（終了コード `5`）であり、PostgreSQL 環境への自動配置は行いません。
- 実行時の表示言語切替オプションは本リリースに含まれません。

## 6. サポート・廃止告知・セキュリティ方針

- **廃止告知**: サポート対象経路の廃止は原則 **90日前**までに告知します（セキュリティ上の緊急時を除く）。
- **質問・相談**: GitHub Discussions（`{{DISCUSSIONS_URL}}`）。
- **脆弱性報告**: GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）にて受け付け、初回応答は **7日以内ベストエフォート** で対応します。個人メールアドレスは公開していません。

## 7. 参照先

- リリースページ: `{{CLI_RELEASE_DOWNLOAD_URL}}`
- 固定署名カタログフィード: `{{SIGNED_FEED_ENDPOINT_URL}}`
