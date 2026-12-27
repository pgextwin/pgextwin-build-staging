# Clean Website Press & Citation / Sponsorship & Sustainability / Trademark & Brand Usage Guides (EN/JA) Direct-Input Pack v1

公開ドキュメント第37弾（一部テーマ切替）として、pgextwin 公開 Website 向けの以下3テーマ（英語版・日本語版 計6文書）を clean リポジトリへそのまま適用できる直接入力パックとして整備しました。

## 重複確認とテーマ切替の根拠

着工前に `pgextwin/pgextwin-build-staging` の既存公開ドキュメントパック（第1〜36弾、PR `#1312`〜`#1360`）を確認した結果、依頼3題材のうち1題材が既存 open ドラフトPRと重複していました。

- `Open Source Governance & Maintainer Roles` → **#1338**（第16弾 `rehearsal/clean-website-roadmap-governance-community-pack-v1`: `governance-en.md` / `governance-ja.md`）と重複のため切替
- `Sponsorship, Funding & Sustainability` → 未着手（既存PRと重複なしのため採用）
- `Trademark & Brand Usage Guidelines` → 未着手（既存PRと重複なしのため採用。なお `#1349` は文体・トーンの `Documentation Style & Brand Voice`、`#1340` は OSS ライセンス・帰属表記であり、商標・ブランド利用ガイドとは別領域）

そのため、重複した1題材のみ未着手の公開面テーマへ切り替え、計3テーマ（EN/JA 6文書）を起草しました。

1. **Press, Media Kit & Citation Guidelines**（`drafts/website/press-media-citation-en.md` / `drafts/website/press-media-citation-ja.md`）※切替枠
2. **Sponsorship, Funding & Sustainability**（`drafts/website/sponsorship-funding-sustainability-en.md` / `drafts/website/sponsorship-funding-sustainability-ja.md`）
3. **Trademark & Brand Usage Guidelines**（`drafts/website/trademark-brand-usage-en.md` / `drafts/website/trademark-brand-usage-ja.md`）

## 同梱ファイル（9ファイル）

- `README.md`（本ファイル：適用手順・制約・重複確認記録）
- `website-press-funding-trademark-manifest.json`（文書メタデータ・テーマ切替記録・未確定プレースホルダー一覧）
- `drafts/website/press-media-citation-en.md` / `press-media-citation-ja.md`
- `drafts/website/sponsorship-funding-sustainability-en.md` / `sponsorship-funding-sustainability-ja.md`
- `drafts/website/trademark-brand-usage-en.md` / `trademark-brand-usage-ja.md`
- `test_clean_website_press_funding_trademark_pack.py`（オフライン検証ユニットテスト 5件）

## 検証済み事実と非捏造方針

- `pgextwin` の機能記述は検証済み CLI 1.0 契約（`list`, `download`, `verify`, `COMMAND --help`, `--version` および `pgextwin.catalog.feed/v1`、非侵襲設計）のみに基づいています。
- 未確定のスポンサー窓口・資金プラットフォーム URL・法人/財政ホスト名・商標登録状況・ブランドアセット URL・報道窓口・ライセンスページ URL・更新日は一切捏造せず、マニフェスト内で `null` としてプレースホルダー管理しています。

## Muse 適用手順（clean リポジトリ反映時）

1. `website-press-funding-trademark-manifest.json` の `placeholders` に定義された全プレースホルダーを確定済みの公開値へ置換する。
2. 6文書（`drafts/website/*.md`）を clean Website リポジトリの対応パスへ配置し、ナビゲーションおよびサイト内リンクへ組み込む。
3. プレースホルダー残存がないことを確認し、clean 切替 Phase B の適用フローへ引き継ぐ。

## ローカル検証

```bash
python3 -m unittest docs/clean-website-press-funding-trademark-pack-v1/test_clean_website_press_funding_trademark_pack.py -v
```
