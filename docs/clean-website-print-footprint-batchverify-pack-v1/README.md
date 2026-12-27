# Clean Website Print & Offline PDF Docs / Zero-Registry Windows Footprint / Batch Multi-Directory Verify Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第43弾（pack43・一部テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜42弾、PR `#1312`〜`#1366`）を確認した結果、例示3題材のうち2題材が既存 open ドラフトPRと重複していました。

- `アンチウイルス誤検知の報告と回避手順` → **#1356**（第32弾 `windows-defender-smartscreen-en/ja.md`）と重複のため切替
- `印刷・PDF化に適したドキュメント利用ガイド` → 未着手（既存PRと重複なしのため採用）
- `フィードバック受付から改善までの公開プロセス` → **#1365**（第41弾 `user-feedback-prerelease-testing-en/ja.md`）・**#1338**（第16弾 `community`/`roadmap`）・**#1317**（第2弾 `CONTRIBUTING`/`SUPPORT`）と重複のため切替

実施テーマ（第1〜42弾 `#1366` までおよび関連PRと重複なし・Website向け EN/JA 計6文書）:

1. **Print-Friendly & Offline PDF Documentation Usage Guide**（`drafts/website/print-pdf-docs-usage-en.md` / `drafts/website/print-pdf-docs-usage-ja.md`）※採用
2. **Zero-Registry, No-Daemon Windows Footprint Guide**（`drafts/website/zero-registry-footprint-en.md` / `drafts/website/zero-registry-footprint-ja.md`）※切替枠
3. **Batch Multi-Directory Offline Verification Sweep Guide**（`drafts/website/batch-multi-dir-verify-en.md` / `drafts/website/batch-multi-dir-verify-ja.md`）※切替枠

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-print-footprint-batchverify-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/print-pdf-docs-usage-en.md` / `print-pdf-docs-usage-ja.md`
- `drafts/website/zero-registry-footprint-en.md` / `zero-registry-footprint-ja.md`
- `drafts/website/batch-multi-dir-verify-en.md` / `batch-multi-dir-verify-ja.md`
- `test_clean_website_print_footprint_batchverify_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 未確定の公開 URL・サポート窓口・更新日等は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-print-footprint-batchverify-pack-v1/test_clean_website_print_footprint_batchverify_pack.py -v
```
