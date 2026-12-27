# clean 2リポ向け公開ドキュメント第4弾: CODE_OF_CONDUCT・Issue/PRテンプレート（EN/JA）直接入力パック

- **対象ベースライン（実測 2026-12-27）**:
  - `pgextwin/build-clean-candidate`（ID `1512723678`, `public`, `main` HEAD `01b8be6266b5054ec5f5f695828309f8c1e22beb`）— `CODE_OF_CONDUCT` / `ISSUE_TEMPLATE` / `PULL_REQUEST_TEMPLATE` 未存在を確認済み
  - `pgextwin/catalog-clean-candidate`（ID `1512723737`, `private`, `main` HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）— 同未存在を確認済み
- **重複確認**: open PR `#1320` まで照合し重複なしを確認済み（`#1312`・`#1317`・`#1319`・`#1307`・`#1308`・`#1309` は参照のみ）。
- **ready状態・分子**:
  - Muse適用により、公開面文書（`CODE_OF_CONDUCT`・`bug_report`・`feature_request`・`PULL_REQUEST_TEMPLATE`、EN/JA 計8ファイル・両リポ共通適用可能、最低6件以上の公開面文書枠）が新たに ready となります。
  - Phase B 分子は **0/2 維持**（増分0、G1 最終確認後の適用で進みます）。

## 同梱ファイル一覧（8ドラフト＋管理・試験3ファイル＝計11ファイル）

| 文書種別 | EN | JA | 適用先パス例（両cleanリポ） |
|---|---|---|---|
| Code of Conduct | `drafts/CODE_OF_CONDUCT.md` | `drafts/CODE_OF_CONDUCT_ja.md` | `CODE_OF_CONDUCT.md` / `CODE_OF_CONDUCT_ja.md` |
| Bug Report Template | `drafts/ISSUE_TEMPLATE/bug_report_en.md` | `drafts/ISSUE_TEMPLATE/bug_report_ja.md` | `.github/ISSUE_TEMPLATE/bug_report_{en,ja}.md` |
| Feature Request Template | `drafts/ISSUE_TEMPLATE/feature_request_en.md` | `drafts/ISSUE_TEMPLATE/feature_request_ja.md` | `.github/ISSUE_TEMPLATE/feature_request_{en,ja}.md` |
| Pull Request Template | `drafts/PULL_REQUEST_TEMPLATE_en.md` | `drafts/PULL_REQUEST_TEMPLATE_ja.md` | `.github/PULL_REQUEST_TEMPLATE.md`（EN/JA併記または選択） |

## 非捏造・統制ルール
- 未確定の行動規範連絡先メールアドレス（`{{CONDUCT_CONTACT_EMAIL}}`）および CLI 版番号（`{{CLI_VERSION}}`）は `null`/プレースホルダとし捏造していません。
- 正式収録・公開・署名・マージ・dispatch・リポ変更・外部提出・上流実送信・新規ゲート/分母追加は一切行いません。
