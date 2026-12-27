# pgextwin Phase B リリースノート（`{{RELEASE_TAG}}` — `{{RELEASE_DATE}}`）

> 対訳: [English (`release-notes-en.md`)](release-notes-en.md) | ドキュメントハブ: `docs-hub-ja.md`（公開スラッグ未確定: `{{SITE_BASE_URL}}`）  
> **状態**: 適用前整備ドラフト（未公開）— G1 オーナー確認、Phase B 2リポジトリ切替（`0/2`、`#1308` / `#1309`）、正式署名・公開が完了するまで公開しないでください。`#1312` の統合ドラフト（`release-notes-en-ja.md`）を EN/JA 分離した正本候補であり、旧 `095ebfc6` 向けテンプレート（`#1123`）は置き換え済みです。

## 1. 主なハイライト

- **clean リポジトリ準備**: PostgreSQL `15` / `16` / `17` / `18` / `19` 向けの `pgextwin/build-clean-candidate`（ID `1512723678`、スナップショット `8ce2b5d943996cf4008f69a4dd7144426b5ef084`）および `pgextwin/catalog-clean-candidate`（ID `1512723737`、スナップショット `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）。
- **CLI `{{CLI_RELEASE_TAG}}`（CLI 1.0 契約）**: 署名済みカタログ（`pgextwin.catalog.feed/v1`）に対して `pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help` を実行できる非侵襲 Windows 単体 CLI。
- **公開パッケージ範囲（公開時に確定値を記入）**: 本リリースで公開される検証済み組み合わせ数は `{{PUBLISHED_COMBINATION_COUNT}}` です（正式リリース作成までは未確定）。

## 2. 検証メタデータ（正式公開時のみ記入）

- **カタログ Web サイト**: `{{SITE_BASE_URL}}`（未確定）
- **CLI バイナリ URL**: `{{CLI_EXE_URL}}`（未確定）
- **CLI バイナリ SHA-256**: `{{CLI_SHA256}}`（未確定）
- **署名済みカタログフィード（`pgextwin.catalog.feed/v1`）SHA-256**: `{{SIGNED_CATALOG_SHA256}}`（未確定）

## 3. クイック検証コマンド

`pgextwin` を取得し、新規の `--output DIR`（ASCII 英数字、`-`、`_` のみ。Windows 予約デバイス名不可）へステージングしたうえで、オフライン整合性を確認します。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_release --json
pgextwin verify C:\pgextwin-staging\pg17_x64_release --json
```

## 4. 関連ドキュメント

- **リポジトリ README**: `README_ja.md`
- **コントリビューションガイド**: `CONTRIBUTING_ja.md`
- **変更履歴・バージョニング・非推奨化方針**: `CHANGELOG_ja.md`、`VERSIONING_ja.md`、`DEPRECATION_ja.md`（`#1324`）
- **オフライン検証ガイド**: `verify-ja.md`（`#1326`）
- **ドキュメントハブ**: `docs-hub-ja.md`（`#1374`、公開スラッグ未確定: `{{SITE_BASE_URL}}`）

## 5. ライセンスと第三者通知

`pgextwin` 独自のツールおよび文書には PostgreSQL License（`LICENSE`）を適用します。収録拡張機能・同梱ライブラリ・上流パッチにはそれぞれのライセンスおよび第三者通知が適用されます（`THIRD-PARTY-NOTICES.md`、帰属ポリシーの正本は `#1340`）。
