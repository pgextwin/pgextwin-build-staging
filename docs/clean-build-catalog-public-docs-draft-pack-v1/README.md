# clean build / clean catalog 公開ドキュメント起草 直接入力パック

## 切替理由（重複確認結果）
- 優先依頼であった Wave1-3不足解消の `packageInfo` 文言は、既存openドラフトPR **`#1291`**（`rehearsal/wave1-3-packageinfo-wording-gap-resolution-v1`, HEAD `ef5755bb`）と重複するため着工せず、指示どおり **公開ドキュメント起草（clean build/catalog 向け README・Website文言・Release Notes下書き）直接入力パック** へ切り替えました。
- 関連する既存open PRは参照のみとし再作成しません：
  - `#1291` (`ef5755bb`): Wave 1-3 `packageInfo` 文言・ライセンス整合
  - `#1123` (`210a6747`): 旧frozen `095ebfc6` 向け Release Notes 草案
  - `#1307` (`c02ecf57`): clean catalog `0d3ccb8b` 向け SEO外部施策6件（`robots.txt` / `sitemap.xml` / OGP / JSON-LD）
  - `#1308` (`c329c6a3`) / `#1309` (`02ce42df`): Phase B 2リポ切替本体および事後検証・ロールバック手順

## 実測ベースライン（2026-12-27）
- `pgextwin/build-clean-candidate`（ID `1512723678`, `main` HEAD `01b8be6266b5054ec5f5f695828309f8c1e22beb`）
  - 現行 `README.md` (`eed508ae4a42`) / `README_ja.md` (`c53083968950`)
- `pgextwin/catalog-clean-candidate`（ID `1512723737`, `main` HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）
  - 現行 `README.md` (`e27f05c2cefb`) / `README_ja.md` (`c7254db50bec` — 冒頭が `# pgextwin · 非公開プレビュー` のまま)
  - 現行 `site/en/index.html` (`0c74bbb33480`) / `site/ja/index.html` (`f0cd3e6f4999` — 非公開プレビュー文言のまま)

## 同梱下書き一覧
- `drafts/clean-build/README.md` / `README_ja.md`: `pgextwin/build` 公開向け README（EN/JA）
- `drafts/clean-catalog/README-header-en.md` / `README-header-ja.md`: `pgextwin/catalog` 公開向け README 冒頭〜利用案内（既存の非収録29件セクションを保持）
- `drafts/website/website-copy-en.md` / `website-copy-ja.md`: Phase B 公開切替時の `site/en/index.html`・`site/ja/index.html` 向け Website 文言（EN/JA）
- `drafts/release-notes/release-notes-en-ja.md`: Phase B 公開時 Release Notes 下書き（EN/JA）

## 非捏造・統制ルール
- 未確定の公開日・リリースタグ・CLI版番号・SHA-256・公開済み確定枠数・本番URLはすべて `null` および `{{...}}` プレースホルダのまま保持し、一切捏造していません。
- 本ドラフトPRは下書き入力パックの作成のみであり、Wave1-3不足解消（3/6維持）・正式収録・公開・署名・マージ・dispatch・リポ変更・外部提出・上流実送信および新規ゲート/分母追加は一切行いません。
