# API リファレンス: JSON 出力・自動化連携

スクリプト、PowerShell 自動化、および CI/CD パイプラインから `pgextwin` CLI 1.0（`{{CLI_RELEASE_VERSION}}`）をプログラム連携するための仕様です。

> **インターフェース範囲:** `pgextwin` の自動化インターフェースは `--json` を指定したローカル CLI 呼び出しによって提供されます。常駐デーモンは動作せず、PostgreSQL 本体やデータベースを変更しません。

## 1. JSON 出力対応コマンド

主要な 3 つの実行コマンドすべてで `--json` を指定し、構造化された標準出力を取得できます。

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] --json
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] --json
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] --json
pgextwin verify DIR --json
```

## 2. スキーマおよび終了コード契約

- **JSON スキーマ**: 正式なスキーマ URI は `{{JSON_SCHEMA_URL}}`（G1 完了後に公開予定。確定前の個別フィールド名は本ドラフトでは未確定として扱います）。
- **終了コード判定**: 終了コード `0` を正常完了、非ゼロを失敗として扱います（詳細仕様: `{{EXIT_CODE_SPEC_URL}}`）。`pgextwin verify DIR --json` が非ゼロ終了した場合は、手動配置へ進まないでください。
- **フォルダ完全性の保証**: 受領記録と署名付きフィード証明は `download` で指定した全対象の取得が成功した場合にのみ `DIR` へ保存されるため、自動化では `pgextwin verify DIR --json` をアーキテクチャフィルタなしの単一ゲートとして利用できます。

## 3. 自動化での推奨事項

- 環境間で再現性を保つため、スクリプト内では `--origin`・`--pg`・`--arch` を明示指定してください。
- パイプライン実行ごとに既存フォルダを再利用せず、ASCII 規則に従う新規 `--output DIR` 名を生成してください。

関連: CLI リファレンス（`{{WEBSITE_CLI_REFERENCE_JA_URL}}`）、カタログ・署名付きフィードリファレンス（`{{WEBSITE_REFERENCE_JA_URL}}`）。
