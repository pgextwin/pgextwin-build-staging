# 単体ダウンロード（`NAME`）と一括ダウンロード（`--all`）の使い分けガイド

最終更新日: {{LAST_UPDATED_DATE}}

`pgextwin download` には単体パッケージ取得（`download NAME`）と一括取得（`download --all`）の2つのモードがあります。用途に応じて適切に使い分けることで、ステージングフォルダを最小かつ検証しやすい状態に保てます。

## 2つのモードの比較

- **単体モード**:
  `pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]`
  - PostgreSQL 依存パッケージでは数値の `--pg MAJOR`（`15`〜`19`）指定が必須です。
  - 開発者ワークステーション、特定拡張機能の検証、必要最小限の本番サーバー向けに適しています。
- **一括モード（`--all`）**:
  `pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]`
  - `--origin`（`central` / `external` / `standalone` / `all`）および `--arch`（`x64` / `x86` / `all`）の明示指定が必須です。
  - 社内ミラー構築、オフライン媒体作成、フリート共通ベースラインの作成に適しています。

## 実行例

```powershell
# 単体パッケージのステージング
pgextwin download postgis --pg 17 --arch x64 --output .\stage-pg17-x64-postgis
pgextwin verify .\stage-pg17-x64-postgis

# カテゴリ指定による一括ステージング
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output .\stage-pg17-x64-central-ext
pgextwin verify .\stage-pg17-x64-central-ext
```

## 完了レシートの原子性と `standalone` ルール

いずれのモードでも、`pgextwin download` は取得バイト列を再照合し、選択した**全項目**が成功した場合にのみ完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）を `--output DIR` へ書き出します。広範囲な `--all` 実行で1件でも失敗した場合は、`--origin` や `--category` で範囲を絞る（または単体 `download NAME` に切り替える）うえで、新規の `--output DIR` へ再取得してください。

また `standalone` ツールは数値の `--pg MAJOR` を指定しない場合にのみ対象となるため、PostgreSQL メジャー別バンドルとは別フォルダで取得してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
