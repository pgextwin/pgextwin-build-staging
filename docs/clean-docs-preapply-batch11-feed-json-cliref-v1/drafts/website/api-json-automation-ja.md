# API リファレンス: JSON 出力・自動化連携 — pgextwin

- 言語: [English](api-json-automation-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・JSON スキーマ URI・終了コード仕様 URL・公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1331`（`docs/clean-website-reference-api-cli-pack-v1/drafts/website/api-json-automation-ja.md`）

スクリプト、PowerShell 自動化、および CI/CD パイプラインから `pgextwin` CLI 1.0（`pgextwin.catalog.feed/v1`、`{{CLI_RELEASE_VERSION}}`）をプログラム連携するための仕様です。

> **インターフェース範囲:** `pgextwin` の自動化インターフェースは `--json` を指定したローカル CLI 呼び出しのみで提供されます。常駐デーモンは動作せず、独自の `PGEXTWIN_*` 環境変数や外部設定ファイルを持たず、PostgreSQL 本体・Windows レジストリ・データベースを変更しません。

## 1. JSON 出力対応コマンド

主要な 3 つの実行コマンドすべてで `--json` を指定し、構造化された標準出力を取得できます（版数・ヘルプは `pgextwin --version`・`pgextwin COMMAND --help` で確認できます）。

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] --json
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] --json
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] --json
pgextwin verify DIR --json
```

## 2. スキーマおよび終了コード契約

- **JSON スキーマ**: 正式なスキーマ URI は `{{JSON_SCHEMA_URL}}`（Phase B 公開切替前は未確定。確定前の個別フィールド名は本ドラフトでは未確定として扱います）。
- **終了コード判定**: 終了コード `0` を正常完了、非ゼロを失敗として扱います（詳細仕様: `{{EXIT_CODE_SPEC_URL}}`、Phase B 前は未確定）。`pgextwin verify DIR --json` が非ゼロ終了した場合は、手動配置へ進まないでください。
- **フォルダ完全性の保証**: 受領記録と署名付き `pgextwin.catalog.feed/v1` 証明は `download` で指定した全対象の取得が成功した場合にのみ `DIR` へ保存されるため、自動化では `pgextwin verify DIR --json` をアーキテクチャフィルタなしの単一ゲートとして利用できます。

## 3. 自動化での推奨事項

- 環境間で再現性を保つため、スクリプト内では `--origin`・`--pg`・`--arch` を明示指定してください。
- パイプライン実行ごとに既存フォルダを再利用せず、ASCII 規則（Windows 予約デバイス名 `CON`/`PRN`/`AUX`/`NUL`/`COM1`〜`COM9`/`LPT1`〜`LPT9` 不可）に従う新規 `--output DIR` 名を生成してください。

## 4. 関連文書

- 対訳: [API Reference: JSON Output & Automation (EN)](api-json-automation-en.md)
- 関連リファレンス: [リファレンス: カタログ・署名付きフィード](reference-catalog-feed-ja.md) | [CLI 1.0 完全リファレンス](cli-reference-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `examples-ja.md` | `recipes-ja.md` | `download-ja.md` | `verify-ja.md` | `VERSIONING_ja.md`
