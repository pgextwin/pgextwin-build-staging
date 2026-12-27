# 公開ドキュメント第6弾: Changelog / Versioning / Deprecation Policy（EN/JA）直接入力パック

## 重複確認・切替根拠
- Privacy / Terms / Accessibility（EN/JA）はドラフトPR `#1322`（HEAD `24f02d6a4896837b47d606140575ad9cde220025`）で完了済みのため重複着工せず、指示された切替先 **Changelog / Versioning / Deprecation Policy（EN/JA）** を対象としました。
- open PR `#1322` まで照合し、clean 2リポ向け `CHANGELOG` / `VERSIONING` / `DEPRECATION` ポリシー文書の重複PRが存在しないことを確認済みです（`#1123` `210a6747` は旧frozen `095ebfc6` 296枠リリースノートデータ、`#1312`・`#1317`・`#1319`・`#1321`・`#1322` は各既完了公開ドキュメントパックとして参照のみ）。
- `pgextwin/build-clean-candidate`（`01b8be6266b5054ec5f5f695828309f8c1e22beb`）および `pgextwin/catalog-clean-candidate`（`0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）ともに現行リポ内に `CHANGELOG` / `VERSIONING` / `DEPRECATION` が未存在であることを実測確認済みです。

## 同梱ファイル一覧（6ドラフト＋管理・試験3ファイル＝計9ファイル）

| 文書種別 | EN | JA |
|---|---|---|
| Changelog | `drafts/CHANGELOG_en.md` | `drafts/CHANGELOG_ja.md` |
| Versioning Policy | `drafts/VERSIONING_en.md` | `drafts/VERSIONING_ja.md` |
| Deprecation Policy | `drafts/DEPRECATION_en.md` | `drafts/DEPRECATION_ja.md` |

## ready状態・分子・統制
- Muse適用により、公開面文書が新たに **6件**（`Changelog` / `Versioning` / `Deprecation` × EN/JA）ready となります。
- Phase B 分子は **0/2 維持**（増分0）であり、G1最終確認後の適用・切替で **0/2 → 2/2** へ進む直接入力が揃います。
- 未確定の公開日・リリースタグ・CLI版番号・非推奨猶予期間等はすべて `null` / `{{...}}` プレースホルダとし捏造していません。新規ゲート・新分母追加および外部操作は一切行いません。
