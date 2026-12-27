# pgextwin build

> 対訳: [English (`README.md`)](README.md) | ドキュメントハブ: `docs-hub-ja.md`（公開スラッグ未確定: `{{SITE_BASE_URL}}`）  
> `pgextwin/build-clean-candidate`（ID `1512723678`、スナップショット HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`）の Phase B 公開切替向け適用前整備ドラフトです。Phase B（`0/2`）完了までは公開しないでください。

## 1. 概要

`pgextwin` は、Windows `x64` 向けの PostgreSQL `15`–`19` 対応拡張機能をビルド・検証し、署名済みカタログ（`pgextwin.catalog.feed/v1`）と非侵襲 Windows CLI（`pgextwin`）を通じて配布するプロジェクトです。お使いの PostgreSQL メジャーバージョンに適合するパッケージを取得し、PostgreSQL 環境へ配置する前に `pgextwin verify DIR` でオフライン検証してください。

## 2. クイック CLI 案内（CLI 1.0）

`pgextwin` は非侵襲設計であり、PostgreSQL 本体・Windows サービス・Windows レジストリ・外部設定ファイル・独自の `PGEXTWIN_*` 環境変数を変更せず、指定した新規 `--output DIR` への一覧取得・ダウンロード・検証のみを実行します。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

コマンド仕様の詳細、`--all` 一括取得、`standalone` ツール、`--json` 出力については `docs-hub-ja.md`（`#1374`）・`quickstart-ja.md`（`#1327`）・`cli-reference-ja.md`（`#1331`）または `pgextwin COMMAND --help` を参照してください。

## 3. 対象範囲と検証方針

- **中央ビルド対象**: Windows `x64`（PostgreSQL `15` / `16` / `17` / `18` / `19`。CLI のカタログ絞り込みは `--arch x64|x86|all` および数値 `--pg MAJOR` 未指定時の `standalone` ツールにも対応）。
- **自己完結型の検証証跡**: 完了した `pgextwin download` は完了レシートと署名済み `pgextwin.catalog.feed/v1` 証跡を `--output DIR` に書き出し、`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体をオフライン検証します。
- **上流プロジェクトとの関係**: 拡張機能本体の開発・保守は各上流プロジェクトが担い、`pgextwin` は上流ライセンスおよび第三者通知を保持したまま Windows 向けビルドと検証を提供します。

## 4. 関連ドキュメント

- **リリースノート**: `release-notes-ja.md`（公開リリースタグ・URL 未確定: `{{BUILD_RELEASES_URL}}`）
- **コントリビューションガイド**: [CONTRIBUTING_ja.md](CONTRIBUTING_ja.md)
- **セキュリティ・サポート方針**: `SECURITY_ja.md`、`SUPPORT_ja.md`（`#1317`）
- **ドキュメントハブ**: `docs-hub-ja.md`（`#1374`、公開 URL 未確定: `{{SITE_BASE_URL}}`）

## 5. ライセンスと第三者通知

`pgextwin` 独自のビルド用ツールおよび文書には PostgreSQL License（`LICENSE`）を適用します。第三者の拡張機能・同梱ライブラリ・上流由来パッチにはそれぞれのライセンス条件と表示が適用されます。詳細は `THIRD-PARTY-NOTICES.md`（帰属・通知ポリシーの正本は `#1340`）を参照してください。
