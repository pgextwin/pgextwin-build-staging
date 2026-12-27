# CLI 1.0 人間向けヘルプ／エラー文案 直接入力束（`list`・`download`・`verify`・`install` EN/JA）

本書は、`#1498`（HEAD `2d930f77`）・`#1441`（HEAD `e06c106a`）および実候補コード（`pgextwin/catalog-clean-candidate` `cli-v1-integrated-candidate` `1cfb2625efccec60c23f66ba6e7af3562ca3d7d2`）の **実在するコマンド名・オプション・終了コード・JSON 出力契約のみ** に基づく人間向けヘルプ／エラー文案の直接入力束です。

- **分子**: CLI 1.0 人間向けヘルプ／エラー文案 直接入力 **`0/4 → 4/4` 件 ready**（CLI 候補完成 `0/1` 件・clean 本適用 `0/68` 文書を維持）
- **既存文書との差分（作り直し禁止）**:
  - `#1493`（公開ドキュメント68文書統合束）および `#1347`（Website 側 `error-messages-diagnostics` / `exit-status-json-output` / `known-limitations` EN/JA）は作り直さず参照維持します。
  - 本束の純増差分は、候補 C# 実装（`Program.cs` / `InstallCommand.cs` / `InstallCandidate.cs` / `V1Feed.cs` / `InstallTrust.cs`）に存在する **4コマンドの `--help` 文案・19種エラーコード・8種終了コード（0/1/2/3/4/5/6/130）・`PGEXTWIN_INSTALL_PLAN` 条件付き公開および `--apply` 未提供契約** をコード直結の EN/JA 文案として整理した点です。
  - 現行候補 `Program.cs` にはロケール切替オプション（例: `--lang`）が存在しないため、存在しないオプションは追加せず `cliLocaleSelectionMechanism: null` として記録しています。

## 1. 終了コード・JSON 出力契約対応表（実コード `1cfb2625` 基準）

JSON スキーマ: `pgextwin.cli.result/v1`（正常時は `stdout`、エラー時は `stderr` へ `{"schemaVersion":"pgextwin.cli.result/v1","command":...,"status":"error","error":{"code":"...","message":"..."}}` を出力）。`download` / `verify` のレシートスキーマは `pgextwin.download.receipt/v1`、JSON には `verificationLevel: "INTEGRITY_ONLY"`・`artifactSignatureVerified: false` が含まれます。

| 終了コード | 契約上の意味（JA） | 実コードの `error.code` 一覧 |
| --- | --- | --- |
| `0` | 正常終了 | （なし / `status: "ok"`） |
| `1` | 予期しない内部エラー | `internal_error` |
| `2` | 引数・オプション不正、または対象一意特定不可 | `invalid_argument`, `ambiguous_target` |
| `3` | 指定条件に一致するパッケージなし | `no_match` |
| `4` | 固定カタログまたは配布物エンドポイント取得失敗 | `network_error` |
| `5` | 検証・信頼ルート・パリティ・リリースID・`install` ポリシー失敗（`--apply` 未提供含む） | `verification_failed`, `artifact_mismatch`, `parity_not_available`, `release_identity_not_configured`, `offline_trust_root_not_configured`, `install_apply_not_available`, `install_proofs_required`, `install_asset_too_large`, `install_route_not_approved`, `install_trust_not_configured` |
| `6` | ローカル I/O・既存出力競合（上書き禁止）・未対応 PG 配置先 | `local_io_error`, `output_exists`, `unsupported_install_target` |
| `130` | ユーザー中断（Ctrl+C） | `cancelled` |

## 2. 4コマンド別 EN/JA `--help` 文案・代表エラー文案

### (1) `list`（適用先: `dotnet/src/PgExtWin.Cli/Program.cs`）
- **EN `--help`**:
  - `pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--parity PARITY] [--json]`
  - 許可値: `--origin` (`central|external|standalone|all`), `--arch` (`x64|x86|all`), `--category` (`extensions|spatial|tools|drivers`), `--parity` (`all` または重複なしカンマ区切り `upstream, noted, custom-port, limited`)。`--json` と `--verbose` は併用不可。
- **JA `--help`**: 固定の署名カタログからパッケージ一覧を表示。上記同一オプション・許可値のみ記載。
- **代表エラー**: `invalid_argument` (exit 2), `no_match` (exit 3), `network_error` (exit 4), `verification_failed` (exit 5)。

### (2) `download`（適用先: `dotnet/src/PgExtWin.Cli/Program.cs`）
- **EN / JA `--help`**:
  - 単体: `pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--parity PARITY] [--json]`
  - 一括: `pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--parity PARITY] [--json]`
  - 注記: `--cache DIR`（絶対パス必須）は `#if PGEXTWIN_INSTALL_PLAN` ビルド時のみ有効であり、`--output` と併用不可。既存ファイルの上書きは一切行わない。
- **代表エラー**: `invalid_argument` (exit 2), `ambiguous_target` (exit 2), `network_error` (exit 4), `artifact_mismatch` (exit 5), `output_exists` (exit 6), `local_io_error` (exit 6)。

### (3) `verify`（適用先: `dotnet/src/PgExtWin.Cli/Program.cs`）
- **EN / JA `--help`**:
  - `pgextwin verify DIR [--json]`
  - `DIR` 内のダウンロード済み配布物を `pgextwin.download.receipt/v1` および署名カタログと照合（JSON では `verificationLevel: "INTEGRITY_ONLY"`, `artifactSignatureVerified: false`）。
- **代表エラー**: `invalid_argument` (exit 2), `verification_failed` (exit 5), `artifact_mismatch` (exit 5), `local_io_error` (exit 6)。

### (4) `install`（適用先: `dotnet/src/PgExtWin.Cli/Program.cs` / `InstallCommand.cs` / `InstallCandidate.cs`）
- **EN / JA `--help`（`#if PGEXTWIN_INSTALL_PLAN` ビルドのみ）**:
  - オンライン計画: `pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --proof-dir DIR [--json]`
  - オフライン計画: `pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --offline (--cache DIR | --bundle DIR) --proof-dir DIR [--json]`
  - 計画生成専用。PostgreSQL ファイルや DB は一切変更せず、`--apply` は現候補では未提供（exit 5 `install_apply_not_available`）。
- **代表エラー**: `invalid_argument` (exit 2), `no_match` (exit 3), `install_apply_not_available` (exit 5), `install_proofs_required` (exit 5), `install_trust_not_configured` (exit 5), `unsupported_install_target` (exit 6)。

## 3. 候補への適用・検証手順

1. 本束のオフライン検証（`verify_cli_v1_help_error_copy.py` および `unittest` 6/6 PASS）を通過させる。
2. dot 側の CLI 候補ブランチ（`cli-v1-integrated-candidate`）で EN `--help` / エラー文言を更新する場合、`Program.cs` の `Help()` および `Fail()` / `V1Error` メッセージと 1:1 照合し、`cli-contract-fixtures.yml`（Run `52130875900` と同等の false 164 / true 252 チェック）で既存のエラーコード・終了コード契約を壊さないことを確認する。
3. 未確定値（`CLI_EXE_URL`, `CLI_RELEASE_TAG`, `CLI_SHA256`, `CLI_VERSION`, `catalogRepositoryId`, `buildRepositoryId`, `offlineTrustRootSha256`, `cliLocaleSelectionMechanism` 等 13項目）は正式確定まで `null` を維持する。
