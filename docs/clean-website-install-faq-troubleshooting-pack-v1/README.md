# clean 2リポ向け公開ドキュメント第3弾: Website向け Install / FAQ / Troubleshooting（EN/JA）直接入力パック

- **対象ベースライン（実測 2026-12-27）**:
  - `pgextwin/catalog-clean-candidate`（ID `1512723737`, `private`, `main` HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）
  - CLI 1.0 契約正本: `tools/registry-v1/README.md`（git SHA `74edabec2c13`）
  - `pgextwin/build-clean-candidate`（ID `1512723678`, `public`, `main` HEAD `01b8be6266b5054ec5f5f695828309f8c1e22beb`）
- **重複確認**: open PR `#1318` まで照合し、Website 向け Install / FAQ / Troubleshooting（EN/JA）の重複PRが存在しないことを確認済み。`#1312`（README・Website導入文・Release Notes）、`#1317`（CONTRIBUTING・SECURITY・SUPPORT）、`#1307`（SEO 6経路）、`#1308`・`#1309`（Phase B切替・事後検証）は参照のみとします。
- **ready状態・分子**:
  - Museが本パックを適用することで、公開面文書 **6件**（`Install` / `FAQ` / `Troubleshooting` × EN/JA）が新たに ready となります。
  - Phase B 分子自体は G1 最終確認後のため **0/2 維持**（増分0）であり、G1 後の適用・切替実行で進みます。

## 同梱ファイル一覧（6ドラフト＋管理・試験3ファイル＝計9ファイル）

| ページ種別 | EN | JA |
|---|---|---|
| Install Guide | `drafts/website/install-en.md` | `drafts/website/install-ja.md` |
| FAQ | `drafts/website/faq-en.md` | `drafts/website/faq-ja.md` |
| Troubleshooting | `drafts/website/troubleshooting-en.md` | `drafts/website/troubleshooting-ja.md` |

## 契約整合・非捏造ルール
- `tools/registry-v1/README.md`（`74edabec2c13`）の実測契約に基づき、`pgextwin list` / `pgextwin download` / `pgextwin verify DIR` のコマンド仕様および「CLI 自体は自動インストールやDB変更を行わず、検証済みアーカイブの取得・検証に専念する」方針を正確に反映しています。
- 未確定のURL・CLI版番号・SHA-256・連絡先等はすべて `null` / `{{...}}` プレースホルダとし捏造していません。
