# カタログ JSON 出力の自動化・パースガイド（PowerShell・jq）

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

`pgextwin` の主要コマンド（`pgextwin list`、`pgextwin download`、`pgextwin verify`）はいずれも `--json` オプションに対応しており、端末向け表示を文字列解析する代わりに構造化データとして処理できます。本ガイドでは、PowerShell と `jq` を使って `--json` 出力を取得・検査・保管するための実践パターンを説明します。

## 2. パース前の生 JSON 取得

後続スクリプトで加工する前に、必ず生の JSON 出力をファイルへ保存し、終了コードおよび `pgextwin --version` の結果とあわせて記録します。

```powershell
$version = pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json | Set-Content -Encoding utf8 .\list_pg17_x64.json
if ($LASTEXITCODE -ne 0) { throw "pgextwin list failed with exit code $LASTEXITCODE" }
```

`pgextwin` は外部設定ファイルや独自の `PGEXTWIN_*` 環境変数を参照しないため、JSON 出力の内容を左右する条件（`--query`、`--origin`、`--pg`、`--arch`、`--category`）はすべてコマンドライン引数に明示されます。

## 3. PowerShell での構造確認

社内スクリプトへプロパティ名を固定実装する前に、導入済み CLI が返す JSON 構造を `ConvertFrom-Json` で確認します。

```powershell
$payload = Get-Content -Raw -Encoding utf8 .\list_pg17_x64.json | ConvertFrom-Json
$payload | Get-Member -MemberType NoteProperty
```

ステージング取得とオフライン検証でも同様に JSON を保存して確認します。

```powershell
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\stage\pg17_x64_run01 --json | Set-Content -Encoding utf8 .\download_run01.json
pgextwin verify C:\stage\pg17_x64_run01 --json | Set-Content -Encoding utf8 .\verify_run01.json
```

`--output DIR` は既存親ディレクトリ配下の新規フォルダ名（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）である必要があり、選択対象すべてが成功した場合にのみ完了レシートと署名済み `pgextwin.catalog.feed/v1` 証跡が `DIR` に書き出されます。

## 4. jq を使った抽出と差分比較

クロスプラットフォームの CI ランナーや `jq` を導入した Windows 環境では、まずトップレベルキーを確認し、キー順を正規化してスナップショット比較を行います。

```bash
jq 'keys' list_pg17_x64.json
jq -S '.' list_pg17_x64.json > list_pg17_x64.normalized.json
```

`jq -S` でキー順を揃えておくと、週次取得した `pgextwin list --json` 同士の `diff` により、ステージング予定前のカタログ追加・更新を容易に把握できます。

## 5. 自動化時のガードレール

1. **終了コードを最優先で判定する**: 標準エラーにメッセージが出た場合や終了コードが非 0 の場合は、後続処理へ進まず失敗として停止します。
2. **一括取得フラグを明示する**: `pgextwin download --all --json` を自動化する際は、`--origin`（`central` / `external` / `standalone` / `all`）と `--arch`（`x64` / `x86` / `all`）を常に明示します。`standalone` ツールは数値の `--pg MAJOR`（`15`–`19`）を指定しない場合にのみ含まれる点に留意してください。
3. **ディレクトリ全体の検証をゲートにする**: 後続工程の前に必ず `pgextwin verify DIR --json`（アーキテクチャフィルタなしで全件検証）を通過させます。

## 6. 構造化証跡の保管

`list`・`download`・`verify` の 3 つの生 JSON ファイルと `pgextwin --version` の出力を、社内の自動実行ログ保管先（`{{AUTOMATION_LOG_STORE}}`）へまとめて保管します。CLI 更新時は、パーサーを変更する前に `pgextwin COMMAND --help` で最新オプションを確認してください。
