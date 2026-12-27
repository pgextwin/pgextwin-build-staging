# カタログ取得元・カテゴリガイド（Catalog Origins and Categories Guide）

このガイドでは、**pgextwin** の署名付きカタログおよび CLI フィルタ（`--origin`・`--category`）で使用される **origin（取得元）** と **category（カテゴリ）** の分類基準を説明します。

## カタログ取得元（`--origin`）の意味

署名付きカタログの各項目は 3 つの origin のいずれかに分類され、フィルタ指定では `all` も利用できます。

- **`central`**: Windows 向けの中央 `pgextwin` ビルドパイプラインから直接配布されるパッケージです。
- **`external`**: 署名付きカタログに記録された、外部上流の配布物を参照する検証済みエントリです。
- **`standalone`**: 特定の PostgreSQL メジャーバージョンに紐づかないスタンドアロン Windows ツールです。CLI 1.0 契約により、`standalone` ツールは数値の `--pg MAJOR` を指定しない場合に**のみ**含まれます。
- **`all`**: `pgextwin list` および一括 `pgextwin download --all`（`--origin` と `--arch` の明示指定必須）で全 origin を対象とします。

## カタログカテゴリ（`--category`）の意味

`pgextwin list` や `pgextwin download --all` で用途別に絞り込む際に `--category` を指定します。

- **`extensions`**: インデックス、全文検索、データ型、運用補助などの PostgreSQL サーバー拡張機能です。
- **`spatial`**: 地理空間・GIS 関連パッケージです。
- **`tools`**: Windows 上の PostgreSQL 運用を補助するスタンドアロン・周辺 CLI ツールです。
- **`drivers`**: 署名付きカタログに収録されるクライアントドライバおよび接続コンポーネントです。

## 安全なフィルタ指定の例

```powershell
# PostgreSQL 17 (x64) 向けの central 拡張を確認する
pgextwin list --origin central --pg 17 --arch x64 --category extensions --json

# スタンドアロンツールを確認する（数値の --pg MAJOR を指定しない）
pgextwin list --origin standalone --arch x64 --category tools --json
```

- どの origin から取得する場合でも、すべてのダウンロードで元バイト列の転送と再検証が行われ、選択した全対象が成功した場合にのみ `--output DIR` へレシートと署名付きフィード証跡が保存されます。

## 関連ガイド

- 署名付きフィード・レシート・証跡フォーマット: `{{SIGNED_FEED_PROOFS_GUIDE_URL}}`
- 設定および CLI フラグ一覧: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- origin ごとのプロキシ・ファイアウォール設計: `{{PROXY_NETWORKING_GUIDE_URL}}`
- ライセンスおよび第三者通知: `{{LICENSING_GUIDE_URL}}`
