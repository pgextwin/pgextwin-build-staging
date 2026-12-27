# 配布チャネルガイド（Distribution Channels）

`pgextwin` の公式な配布元（Origin）、パッケージカテゴリ、および取得時の検証方針の概要です（`{{CLI_RELEASE_VERSION}}`）。

## 1. カタログ配布元（`--origin`）

`pgextwin` ではパッケージの配布経路を 3 種類（および全指定 `all`）に分類しています。
- **`central`**: `pgextwin` の中央配布経路から直接提供されるパッケージ。
- **`external`**: カタログ上で外部の上流配布元として管理されるパッケージ。
- **`standalone`**: 特定の PostgreSQL メジャーバージョンに紐づかない単体 Windows ツール（数値の `--pg MAJOR` を指定しない場合のみ対象）。

## 2. パッケージカテゴリ（`--category`）

各配布元のパッケージは `extensions`・`spatial`・`tools`・`drivers` に分類されます。一覧は次のコマンドでいつでも確認できます。

```powershell
pgextwin list [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

## 3. 公式チャネルと検証の徹底

- 公式の公開面（`{{WEBSITE_BASE_URL}}`、`{{CATALOG_REPO_URL}}`）から取得し、直接ダウンロードか閉域網への持ち込みかを問わず、Windows PostgreSQL サーバーへの配置前には必ず `pgextwin verify DIR` で検証してください。関連: リリースチェックリスト（`{{WEBSITE_RELEASE_CHECKLIST_JA_URL}}`）。
