# clean 2リポ向け公開ドキュメント第2弾（CONTRIBUTING / SECURITY / SUPPORT, EN/JA）直接入力パック

- **対象リポジトリ（実測ベースライン 2026-12-27）**:
  - `pgextwin/build-clean-candidate`（ID `1512723678`, `public`, `main` HEAD `01b8be6266b5054ec5f5f695828309f8c1e22beb`）— 現行 `CONTRIBUTING` / `SECURITY` / `SUPPORT` 未存在を確認済み
  - `pgextwin/catalog-clean-candidate`（ID `1512723737`, `private`, `main` HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）— 現行 `CONTRIBUTING` / `SECURITY` / `SUPPORT` 未存在を確認済み
- **重複確認**: open PR `#1315` まで照合し、重複PRが存在しないことを確認済み。`#1312`（README・Website・Release Notes下書き）、`#1307`（SEO 6経路）、`#1308`・`#1309`（Phase B切替・事後検証）は参照のみとします。
- **分子・ready状態**:
  - 本パックにより、Museが clean 2リポへそのまま適用できる公開面コミュニティ文書 **6種（2リポ×3種、EN/JA 計12ファイル）** が ready になります。
  - Phase B 分子自体は G1最終確認後のため **0/2 維持**（増分0）であり、切替実行時に公開面が揃った状態で `0/2 → 2/2` へ進められます。

## 同梱ファイル一覧（12ドラフト＋管理・試験3ファイル＝計15ファイル）

| 対象リポ | EN | JA |
|---|---|---|
| `clean-build` (`pgextwin/build`) | `drafts/clean-build/CONTRIBUTING.md` | `drafts/clean-build/CONTRIBUTING_ja.md` |
| `clean-build` (`pgextwin/build`) | `drafts/clean-build/SECURITY.md` | `drafts/clean-build/SECURITY_ja.md` |
| `clean-build` (`pgextwin/build`) | `drafts/clean-build/SUPPORT.md` | `drafts/clean-build/SUPPORT_ja.md` |
| `clean-catalog` (`pgextwin/catalog`) | `drafts/clean-catalog/CONTRIBUTING.md` | `drafts/clean-catalog/CONTRIBUTING_ja.md` |
| `clean-catalog` (`pgextwin/catalog`) | `drafts/clean-catalog/SECURITY.md` | `drafts/clean-catalog/SECURITY_ja.md` |
| `clean-catalog` (`pgextwin/catalog`) | `drafts/clean-catalog/SUPPORT.md` | `drafts/clean-catalog/SUPPORT_ja.md` |

## 非捏造・統制ルール
- 未確定の連絡先メールアドレス・Security Advisory URL・Discussions/Issues URL・本番サイトURL・SLA・CLI版番号はすべて `null` および `{{...}}` プレースホルダとし、一切捏造していません。
- 正式収録・公開・署名・マージ・dispatch・リポ変更・外部提出・上流実送信・新規ゲート/分母追加は一切行いません。
