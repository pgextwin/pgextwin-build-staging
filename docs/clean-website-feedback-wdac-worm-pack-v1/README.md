# Clean Website User Feedback & Pre-Release Testing / WDAC & AppLocker Readiness / Read-Only Media Archival Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第41弾（pack41・一部テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜40弾、PR `#1312`〜`#1364`）を確認した結果、依頼3題材のうち2題材が既存 open ドラフトPRと重複していました。

- `User Feedback & Beta Program Operations` → 未着手（既存PRと重複なしのため、非侵襲 CLI 契約に沿った `User Feedback & Pre-Release Testing Guide` として採用）
- `Community Events, Meetups & Conference Materials` → **#1338**（第16弾 `community-en/ja.md`）および **#1361**（第37弾 `press-media-citation-en/ja.md`）と重複のため切替
- `Localization Vendor & Translation Quality Workflow` → **#1341**（第18弾 `internationalization-en/ja.md`, `localization-en/ja.md`, `translation-en/ja.md`）と重複のため切替

実施テーマ（第1〜40弾 `#1364` までおよび関連PRと重複なし・Website向け EN/JA 計6文書）:

1. **User Feedback & Pre-Release Testing Guide**（`drafts/website/user-feedback-prerelease-testing-en.md` / `drafts/website/user-feedback-prerelease-testing-ja.md`）※採用
2. **WDAC & AppLocker Allowlist Readiness Guide**（`drafts/website/wdac-applocker-readiness-en.md` / `drafts/website/wdac-applocker-readiness-ja.md`）※切替枠
3. **Read-Only Media (ISO / WORM) Archival & Offline Verification Guide**（`drafts/website/readonly-media-worm-archival-en.md` / `drafts/website/readonly-media-worm-archival-ja.md`）※切替枠

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-feedback-wdac-worm-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/user-feedback-prerelease-testing-en.md` / `user-feedback-prerelease-testing-ja.md`
- `drafts/website/wdac-applocker-readiness-en.md` / `wdac-applocker-readiness-ja.md`
- `drafts/website/readonly-media-worm-archival-en.md` / `readonly-media-worm-archival-ja.md`
- `test_clean_website_feedback_wdac_worm_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み CLI 1.0 契約と非捏造方針

- 記載するコマンドは検証済み CLI 1.0 契約（`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`）のみに限定しています。
- 未確定の公開 URL・フィードバック窓口・署名発行元名・証明書サムプリント・更新日等は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-feedback-wdac-worm-pack-v1/test_clean_website_feedback_wdac_worm_pack.py -v
```
