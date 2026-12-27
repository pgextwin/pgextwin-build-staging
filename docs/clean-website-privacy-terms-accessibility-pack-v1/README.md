# 公開ドキュメント第5弾: Website向け Privacy / Terms / Accessibility（EN/JA）直接入力パック

## 重複確認と切替根拠
- 優先依頼であった Extensions一覧 / Compatibility（対応表）は、既存openドラフトPR **`#1120`**（`rehearsal/formal296-public-catalog-pages-direct-input-v1`, HEAD `bf577c1c`, `"frozen 095ebfc6 296-slot public catalog web-page & support-matrix direct-input pack"`）および `#1224`（`muse/site92`）と領域が重複するため着工せず、指示どおり **Website向け Privacy / Terms / Accessibility（EN/JA）起草・適用直接入力パック** へ切り替えました。
- 既存open PR（`#1321` まで）に Website 向け Privacy / Terms / Accessibility パックの重複がないことを確認済みです（`#1307`・`#1308`・`#1309`・`#1312`・`#1317`・`#1319`・`#1321` は参照のみ）。

## 対象ベースライン（実測 2026-12-27）
- `pgextwin/catalog-clean-candidate`（ID `1512723737`, `private`, `main` HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）
- `pgextwin/build-clean-candidate`（ID `1512723678`, `public`, `main` HEAD `01b8be6266b5054ec5f5f695828309f8c1e22beb`）

## 同梱ファイル一覧（6ドラフト＋管理・試験3ファイル＝計9ファイル）

| ページ種別 | EN | JA |
|---|---|---|
| Privacy Policy | `drafts/website/privacy-en.md` | `drafts/website/privacy-ja.md` |
| Terms of Use | `drafts/website/terms-en.md` | `drafts/website/terms-ja.md` |
| Accessibility Statement | `drafts/website/accessibility-en.md` | `drafts/website/accessibility-ja.md` |

## ready状態・分子・統制
- Muse適用により、公開面文書が新たに **6件**（`Privacy` / `Terms` / `Accessibility` × EN/JA）ready となります。
- Phase B 分子は **0/2 維持**（増分0、G1 最終確認後の切替で 2/2 へ進みます）。
- 未確定の連絡先メール・発効日・URL・GA4計測ID等はすべて `null` / `{{...}}` プレースホルダとし捏造していません。新規ゲート・新分母追加および外部操作は一切行いません。
