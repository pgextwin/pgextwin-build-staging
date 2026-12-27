# 定期カタログ差分監視・リリースウォッチ運用ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

Windows 上で複数の PostgreSQL 環境を運用するチームでは、新しい拡張機能ビルドの追加や PostgreSQL メジャーバージョン（`15`–`19`）対応の拡充を早期に把握しつつ、未承認のバイナリを毎回自動ダウンロードせずに済ませたいケースが多くあります。本ガイドでは、`pgextwin list --json` を用いた読み取り専用の定期カタログ差分監視ワークフローを説明します。

## 2. スコープ別カタログスナップショットの取得

運用対象のプロファイルごとにフィルタ引数（`--origin`、`--pg`、`--arch`、必要に応じて `--category` や `--query`）を明示して `pgextwin list --json` を保存します。

```powershell
$stamp = Get-Date -Format "yyyyMMdd"
pgextwin list --origin central --pg 17 --arch x64 --json | Set-Content -Encoding utf8 ".\snapshots\central_pg17_x64_$stamp.json"
pgextwin list --origin standalone --pg all --arch x64 --json | Set-Content -Encoding utf8 ".\snapshots\standalone_x64_$stamp.json"
```

`pgextwin` は外部設定ファイルや独自の `PGEXTWIN_*` 環境変数を参照しないため、実行ホストやスケジュール環境が変わってもスナップショット条件は再現性を保ちます。なお、`standalone` ツールは数値の `--pg MAJOR` を指定しない条件でのみ出力に含まれます。

## 3. 決定的なスナップショット比較

CLI 更新に伴う出力変化を切り分けられるよう、スナップショット保存ディレクトリに `pgextwin --version` の出力も併記します。そのうえで PowerShell の `Compare-Object` や `jq -S` + `diff` で連続するスナップショットを比較します。

```powershell
$prev = Get-Content -Encoding utf8 .\snapshots\central_pg17_x64_20261220.json
$curr = Get-Content -Encoding utf8 .\snapshots\central_pg17_x64_20261227.json
Compare-Object -ReferenceObject $prev -DifferenceObject $curr
```

差分がない場合はダウンロードを実行せず終了することで、帯域消費や不要な変更チケット起票を防げます。

## 4. 承認済み差分のステージング昇格

カタログ差分で必要な更新や新規パッケージを検知したら、次の手順でステージングへ進みます。

1. DBA および変更承認プロセス（`{{CHANGE_APPROVAL_CHANNEL}}`）で差分内容を確認する。
2. 承認されたパッケージ（または `--origin`・`--arch` を明示した `--all` 範囲）のみを、既存親ディレクトリ配下の新規 `--output DIR`（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）へ取得する。

```powershell
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\staging\pg17_x64_diff_20261227 --json
pgextwin verify D:\staging\pg17_x64_diff_20261227 --json
```

3. `DIR` 内に完了レシートと署名済み `pgextwin.catalog.feed/v1` 証跡が生成され、`pgextwin verify DIR --json` がディレクトリ全体でエラーなく通過することを確認する。

## 5. マルチバージョン構成の監視マトリクス

複数の PostgreSQL メジャーバージョン（`15`–`19`）や `x64`/`x86` を併用する組織では、`(origin, pg, arch)` の組み合わせごとに `pgextwin list --json` を実行し、スナップショットをリポジトリまたは社内保管先（`{{SNAPSHOT_ARCHIVE_STORE}}`）へ蓄積します。利用可能なフィルタ引数は `pgextwin list --help` で確認できます。

## 6. 運用ガードレール

- カタログ監視は読み取り専用（`pgextwin list --json`）に限定し、ダウンロード実行や承認工程と分離する。
- 過去のスナップショットを上書きせず日付付きで保存し、変更履歴を監査可能にする。
- 承認済み差分をステージングした後は、必ず `pgextwin verify DIR --json` の通過を後続展開の条件とする。
