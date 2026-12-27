# カタログ検索・フィルタリングレシピ（Catalog Search and Filtering Recipes）

このガイドでは、ダウンロード前に署名付き Windows PostgreSQL カタログを探索し、正確なパッケージ棚卸しを行うための `pgextwin list` 実行パターンをまとめます。

## `--query`・`--origin`・`--pg`・`--arch`・`--category` の組み合わせ

CLI 1.0 契約において、`pgextwin list` では次のフィルタを組み合わせて利用できます。

```powershell
# PostgreSQL 17 (x64) 向けにキーワード検索する
pgextwin list --query <TEXT> --pg 17 --arch x64 --json

# PostgreSQL 17 (x64) 向けの central オリジン・spatial カテゴリのみ一覧取得する
pgextwin list --origin central --pg 17 --arch x64 --category spatial --json

# スタンドアロンツールを一覧取得する（数値の --pg MAJOR を指定しない）
pgextwin list --origin standalone --arch x64 --category tools --json

# 全 origin・全メジャー（15〜19）・全アーキテクチャを横断確認する
pgextwin list --origin all --pg all --arch all --json
```

## フィルタリング時の重要なルール

- **数値 `--pg MAJOR`（`15`〜`19`）**: PostgreSQL 向けパッケージを対象メジャーバージョンへ厳密に絞り込みます。
- **スタンドアロンツールの扱い**: CLI 1.0 契約により、`standalone` ツールは数値の PostgreSQL メジャーバージョンを指定しない場合に**のみ**含まれます。
- **カテゴリ（`--category`）**: 指定可能な値は `extensions`・`spatial`・`tools`・`drivers` です。
- **取得元（`--origin`）**: 指定可能な値は `central`・`external`・`standalone`・`all` です。

## ダウンロード前の棚卸しスナップショット採取

PowerShell で後続の `pgextwin download` を自動化する前に、`--json` 出力を保存して `$LASTEXITCODE` を確認してください。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > inventory_pg17_x64.json
if ($LASTEXITCODE -ne 0) { throw "Catalog query failed" }
```

## 関連ガイド

- カタログ取得元・カテゴリ分類の概要: `{{CATALOG_ORIGINS_GUIDE_URL}}`
- 設定および CLI フラグ一覧: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- PowerShell・シェル連携パターン: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- ステージングディレクトリ命名・整理ルール: `{{STAGING_HYGIENE_GUIDE_URL}}`
