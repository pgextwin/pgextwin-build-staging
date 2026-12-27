# CLI コマンド例（Examples）— pgextwin

- 言語: [English](examples-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・最終公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1329`（`docs/clean-website-use-cases-examples-recipes-pack-v1/drafts/website/examples-ja.md`）

検証済み `pgextwin` CLI 1.0 契約（`pgextwin.catalog.feed/v1`、`{{CLI_RELEASE_VERSION}}`）に準拠した具体的な実行例です。`NAME` は `pgextwin list` で確認した実際のパッケージ名に置き換えてください（版数・ヘルプは `pgextwin --version`・`pgextwin COMMAND --help` で確認できます）。

## 1. カテゴリ・メジャーバージョン・アーキテクチャで絞り込む

```powershell
pgextwin list --category spatial --pg 17 --arch x64
```

## 2. カタログ一覧を JSON 形式で取得する

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
```

## 3. 単体の PostgreSQL 紐づきパッケージをダウンロードする

単体の PostgreSQL 紐づきパッケージでは、数値の `--pg MAJOR`（`15`〜`19`）と、既存親ディレクトリ配下の新規 ASCII フォルダ名（`--output DIR`）を指定します。

```powershell
pgextwin download NAME --pg 17 --arch x64 --output ext_pg17_x64
```

## 4. PG 17 x64 向け central 拡張を一括ダウンロードする

`--all` による一括取得では、`--origin` と `--arch` の明示指定が必須です。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output bulk_pg17_x64
```

## 5. Standalone ツールを一覧確認・一括取得する

`standalone` ツールは、数値の `--pg MAJOR` を指定しない場合のみ対象に含まれます。

```powershell
pgextwin list --origin standalone --arch x64
pgextwin download --all --origin standalone --pg all --arch x64 --output tools_x64
```

## 6. ダウンロード済みフォルダを検証する（通常出力・JSON 出力）

`pgextwin verify DIR` はアーキテクチャフィルタなしでフォルダ全体を検証します。

```powershell
pgextwin verify bulk_pg17_x64
pgextwin verify bulk_pg17_x64 --json
```

## 7. 関連文書

- 対訳: [CLI Examples (EN)](examples-en.md)
- 関連実践ガイド: [ユースケース](use-cases-ja.md) | [運用レシピ](recipes-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `download-ja.md` | `verify-ja.md` | `cli-quick-reference-ja.md` | `quickstart-ja.md`
