# Clean Website PG Major Catalog Pre-Check / CLI Placement & PATH / Two-Person Integrity Review Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第39弾（テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜38弾、PR `#1312`〜`#1362`）およびプロジェクト事実を確認した結果、当初依頼された3題材は既存 open ドラフトPRとの重複および未確定の商用チャネル前提（リセラー・OEM・ホワイトラベル）を含むため、未着手の公開面文書テーマへ切り替えました。

- `Partner & Channel Enablement` → **#1342**（第19弾 `distribution-channels-en/ja.md`）および **#1358**（第34弾 `enterprise-procurement-review-en/ja.md`）と重複
- `Reseller & OEM Distribution` → **#1342**（第19弾 `distribution-channels-en/ja.md`）および **#1340**（第17弾 `licensing-en/ja.md`, `third-party-notices-en/ja.md`）と重複
- `White-Label & Rebranding Guidelines` → **#1361**（第37弾 `trademark-brand-usage-en/ja.md`）と重複

切替先テーマ（第1〜38弾 `#1362` までおよび関連PRと重複なし・Website向け EN/JA 計6文書）:

1. **PostgreSQL Major Transition Catalog Pre-Check (15–19)**（`drafts/website/pg-major-catalog-precheck-en.md` / `drafts/website/pg-major-catalog-precheck-ja.md`）
2. **Windows PATH, Executable Placement & Side-by-Side CLI Versions**（`drafts/website/cli-executable-placement-path-en.md` / `drafts/website/cli-executable-placement-path-ja.md`）
3. **Two-Person Integrity Review & Separation of Duties Workflow**（`drafts/website/two-person-integrity-review-en.md` / `drafts/website/two-person-integrity-review-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-precheck-path-review-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/pg-major-catalog-precheck-en.md` / `pg-major-catalog-precheck-ja.md`
- `drafts/website/cli-executable-placement-path-en.md` / `cli-executable-placement-path-ja.md`
- `drafts/website/two-person-integrity-review-en.md` / `two-person-integrity-review-ja.md`
- `test_clean_website_precheck_path_review_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 未確定の公開 URL・サポート窓口・更新日等は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-precheck-path-review-pack-v1/test_clean_website_precheck_path_review_pack.py -v
```
