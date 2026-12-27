# 終了ステータス・JSON 出力ガイド（Exit Status and JSON Output Guide）

このガイドでは、自動化スクリプト、PowerShell パイプライン、CI ジョブで **pgextwin** の終了ステータスを判定し、`--json` 構造化出力を安全に処理する方法を説明します。

## 終了ステータスの契約

スクリプトではプロセスの終了コードを厳格な成功・失敗ゲートとして扱ってください。

- **終了コード `0`**: コマンドが正常完了したことを示します。`pgextwin download` では選択した全対象が成功し、`--output DIR` へレシートと署名付きフィード証跡が保存された状態です。`pgextwin verify DIR` ではディレクトリ全体の検証に合格した状態です。
- **非ゼロの終了コード**: コマンドが失敗したことを示します（引数不正、ネットワーク/フィード障害、途中失敗、または検証不一致）。後続処理を直ちに中断してください。ゼロ/非ゼロ以外の個別数値コードの細分化仕様は CLI リリース時点で要確認です（`{{CLI_REFERENCE_GUIDE_URL}}` を参照）。

## 自動化における `--json` の活用

`pgextwin list`、`pgextwin download`、`pgextwin verify` は `--json` オプションで機械可読な出力を返します。

```powershell
pgextwin list --pg 17 --arch x64 --json > list_pg17.json
if ($LASTEXITCODE -ne 0) { throw "pgextwin list failed" }

pgextwin verify .\stage_pg17 --json > verify_pg17.json
if ($LASTEXITCODE -ne 0) { throw "pgextwin verify failed" }
```

- JSON ファイルを解析する前に、必ず `$LASTEXITCODE`（PowerShell）または `%ERRORLEVEL%`（コマンドプロンプト）を確認してください。
- 自動化処理で人間向けの標準出力文言に依存せず、`--json` 出力を解析・保管してください。
- Windows シェルで `--json` 出力をリダイレクトする際は、UTF-8 文字コードが保たれる設定を使用してください。

## レシートと証跡の仕様

- レシートおよび署名付きフィード証跡は、`pgextwin download` で選択した全対象が成功した場合に**のみ** `--output DIR` へ書き込まれます。
- `pgextwin verify DIR --json` はアーキテクチャによる絞り込みを行わずディレクトリ全体を検証するため、配置前の単一ゲートとして利用できます。

## 関連ガイド

- エラー区分と診断手順: `{{ERROR_MESSAGES_GUIDE_URL}}`
- 既知の制限と Windows プラットフォーム制約: `{{KNOWN_LIMITATIONS_GUIDE_URL}}`
- CLI・API 詳細リファレンス: `{{CLI_REFERENCE_GUIDE_URL}}`
- サプライチェーン検証と監査証跡: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
