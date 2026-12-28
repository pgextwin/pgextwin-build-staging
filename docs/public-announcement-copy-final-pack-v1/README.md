# 公開告知文面 最終清書パック（EN/JA 計 4 本）

一括切替後の外部検証が完了した時点でそのまま投稿できる公開告知文面 4 本（GitHub Discussion 投稿用 EN/JA 各 1 本、短文告知用 EN/JA 各 1 本）の最終清書パックです。

- **整合正本**: 公開ドキュメント群および SEO 提出文面（PR `#1663`・`#1665`）
- **使用した検証済み事実のみ**: 63 拡張・296 枠、PostgreSQL 15〜19、非侵襲 CLI（`list` / `download` / `verify`）、署名付きフィード（`pgextwin.catalog.feed/v1`）、非収録 29 件の理由・公式リンク公開
- **分子への効果**: 告知文面 ready **0/4本 → 4/4本**（正式公開・上流送信・外部登録は未実施）

## 収録文面（4 本）

| ファイル | 用途 | 言語 |
| --- | --- | --- |
| `DISCUSSION-EN.md` | GitHub Discussion 投稿用 | EN |
| `DISCUSSION-JA.md` | GitHub Discussion 投稿用 | JA |
| `SHORT-EN.md` | 短文告知用（SNS・リリース告知向け） | EN |
| `SHORT-JA.md` | 短文告知用（SNS・リリース告知向け） | JA |

## 未確定プレースホルダ（捏造禁止・投稿前に実値へ置換）

| プレースホルダ | 内容 | 扱い |
| --- | --- | --- |
| `{{OFFICIAL_RELEASE_URL}}` | 正式 Release URL | 4 本すべてに明示保持 |
| `{{CUTOVER_DATE}}` | 正式切替日 | 4 本すべてに明示保持 |
| `{{GA_MEASUREMENT_ID}}` | GA4 測定 ID | 未発行のため告知文面には記載・捏造せず、PR `#1665`（SEO batch2）および Wave B プライバシー方針側で管理 |
