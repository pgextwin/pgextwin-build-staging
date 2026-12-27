# Clean Website Cross-Environment Promotion / Downgrade & Rollback / Version Pinning & Reproducible Staging Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第33弾（一部テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜32弾、PR `#1312`〜`#1356`）を確認した結果、依頼3題材のうち1題材が既存 open ドラフトPRと重複していました。

- `Migration & Upgrade Guides` → **#1326**（第7弾 `rehearsal/clean-website-download-verify-upgrade-pack-v1`: `upgrade-uninstall-en.md` / `upgrade-uninstall-ja.md`）および **#1332**（第12弾 `rehearsal/clean-website-migration-interop-deployment-pack-v1`: `migration-en.md` / `migration-ja.md`）と重複
- `Downgrade & Rollback Procedures` → 未着手（既存PRと重複なしのため採用）
- `Version Pinning & Reproducible Installs` → 未着手（既存PRと重複なしのため、`pgextwin` の非侵襲ステージング契約に即した `Version Pinning & Reproducible Staging` として採用）

そのため、重複した1題材のみ未着手の公開面テーマへ切り替え、計3テーマ（EN/JA 6文書）を起草しました。

1. **Cross-Environment Artifact Promotion (Dev / Staging / Production)**（`drafts/website/cross-env-promotion-en.md` / `drafts/website/cross-env-promotion-ja.md`）※切替枠
2. **Downgrade & Rollback Procedures**（`drafts/website/downgrade-rollback-en.md` / `drafts/website/downgrade-rollback-ja.md`）
3. **Version Pinning & Reproducible Staging**（`drafts/website/version-pinning-reproducible-en.md` / `drafts/website/version-pinning-reproducible-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-promotion-rollback-repro-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/cross-env-promotion-en.md` / `cross-env-promotion-ja.md`
- `drafts/website/downgrade-rollback-en.md` / `downgrade-rollback-ja.md`
- `drafts/website/version-pinning-reproducible-en.md` / `version-pinning-reproducible-ja.md`
- `test_clean_website_promotion_rollback_repro_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- `pgextwin` はソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL/DB の変更を行わず、また CLI 1.0 の `download` にはパッケージ版数固定フラグが存在しない点も事実に基づき明記しています。再現性・ロールバックは検証済みステージングディレクトリ（完了レシートと署名付きフィード証跡 `pgextwin.catalog.feed/v1` を含む）の不変保管と `pgextwin verify DIR` によって担保する構成としています。
- 未確定の公開 URL・リリースノート URL・サポート窓口・更新日は推測せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## Muse 適用手順（clean リポジトリ反映時）

1. `website-promotion-rollback-repro-manifest.json` の `placeholders` に定義された全プレースホルダーを確定済みの公開値へ置換する。
2. 6文書（`drafts/website/*.md`）を clean Website リポジトリの対応パスへ配置し、ナビゲーションおよびサイト内リンクへ組み込む。
3. プレースホルダー残存がないことを確認し、clean 切替 Phase B の適用フローへ引き継ぐ。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-promotion-rollback-repro-pack-v1/test_clean_website_promotion_rollback_repro_pack.py -v
```
