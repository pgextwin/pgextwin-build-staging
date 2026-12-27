# placeholder判断12種 オーナー決定反映パック & 一括切替統合対応表

- **決定基準**: `2026-12-27 20:58 JST` オーナー決定（12種すべて推奨案、段階公開なしの一括切替）
- **基準 PR**: `#1422` / `#1428` / `#1431` / `#1432` / `#1434` / `#1435` / `#1436`
- **分子**: 決定反映直接入力 **`0/12 → 12/12種`**（`ready 14/68`・`clean本適用 0/68` は実適用まで維持）

## 1. 12種の分類内訳（決定済み固定値 6・切替実行時値 4・Phase B実行項目 2）

| # | トークン | 分類 | オーナー決定内容 | 値 / null理由 | 投入時点 |
|---:|---|---|---|---|---|
| 1 | `{{RELEASE_DATE}}` | 切替実行時値 | 正式切替日に統一 | `null`（切替実行日確定待ち） | Stage 2（Phase B切替時） |
| 2 | `{{EFFECTIVE_DATE}}` | 切替実行時値 | 正式切替日に統一 | `null`（切替実行日確定待ち） | Stage 2（Phase B切替時） |
| 3 | `{{REVIEW_DATE}}` | 切替実行時値 | 正式切替日に統一 | `null`（切替実行日確定待ち） | Stage 2（Phase B切替時） |
| 4 | `{{DEPRECATION_NOTICE_WINDOW}}` | **決定済み固定値** | 廃止告知90日（セキュリティ緊急時例外） | EN: `90 days (with exceptions for urgent security issues)` / JA: `90日（セキュリティ緊急時を除く）` | Stage 1（即時展開可） |
| 5 | `{{SECURITY_RESPONSE_SLA}}` | **決定済み固定値** | セキュリティ初回応答7日以内ベストエフォート | EN: `within 7 days (best-effort)` / JA: `7日以内（ベストエフォート）` | Stage 1確定（PVRと同時展開） |
| 6 | `{{SECURITY_CONTACT_EMAIL}}` | **決定済み固定値** | 個人メール非公開・PVR集約表記へ置換 | EN: `GitHub Private Vulnerability Reporting (no personal email published)` / JA: `GitHub Private Vulnerability Reporting（個人メール非公開）` | Stage 1確定（PVRと同時展開） |
| 7 | `{{CONDUCT_CONTACT_EMAIL}}` | **決定済み固定値** | 個人メール非公開・Discussions集約表記へ置換 | EN: `GitHub Discussions (no personal email published)` / JA: `GitHub Discussions（個人メール非公開）` | Stage 1（即時展開可） |
| 8 | `{{PRIVACY_CONTACT_EMAIL}}` | **決定済み固定値** | 個人メール非公開・Discussions集約表記へ置換 | EN: `GitHub Discussions (no personal email published)` / JA: `GitHub Discussions（個人メール非公開）` | Stage 1確定（切替日・GA4と同時展開） |
| 9 | `{{ACCESSIBILITY_CONTACT_EMAIL}}` | **決定済み固定値** | 個人メール非公開・Discussions集約表記へ置換 | EN: `GitHub Discussions (no personal email published)` / JA: `GitHub Discussions（個人メール非公開）` | Stage 1（即時展開可） |
| 10 | `{{GA_ID}}` | 切替実行時値 | GA4有効化（SEO工程で測定ID発行・投入） | `null`（SEO工程 `#1419` Measure 6 での発行待ち） | Stage 5（SEO／告知） |
| 11 | `{{DISCUSSIONS_URL}}` | Phase B実行項目 | Phase B切替時にDiscussions有効化 | `null`（`has_discussions=true`＋HTTP 200実測待ち） | Stage 2（Phase B切替時） |
| 12 | `{{SECURITY_ADVISORY_URL}}` | Phase B実行項目 | Phase B切替時にPVR有効化 | `null`（PVR有効化＋HTTP 200実測待ち） | Stage 2（Phase B切替時） |

## 2. 影響22文書の ready 化判定（実適用までは ready `14/68` 維持）

- **決定済み固定値6種のみで即時 ready 化見込み: 6文書（10書込枠）** → 見込み `14/68 → 20/68`（`+6`）
  - `deprecation-en` / `deprecation-ja`（2文書・4枠）
  - `code-of-conduct-en` / `code-of-conduct-ja`（2文書・4枠）
  - `accessibility-en` / `accessibility-ja`（2文書・2枠）
- **実行時値・Phase B実行項目・非オーナー群待ちで blocked 残存: 16文書**
  - 切替実行時値のみ待ち（4文書）: `terms-en/ja`（`{{EFFECTIVE_DATE}}`）、`privacy-en/ja`（`{{EFFECTIVE_DATE}}`＋`{{GA_ID}}`）
  - Phase B実行項目のみ待ち（4文書）: `troubleshooting-en/ja`（`{{DISCUSSIONS_URL}}`）、`security-en/ja`（`{{SECURITY_ADVISORY_URL}}`）
  - CLI 1.0・署名フィード＋実行時値／Phase B待ち（8文書）: `support-en/ja`, `changelog-en/ja`, `docs-hub-en/ja`, `release-notes-en/ja`
- ※ Phase B切替時の日付・機能有効化と SEO 工程の GA4 発行が揃うと、オーナー判断由来は計 `+14`（見込み `28/68`）、さらに CLI 1.0・署名フィード結合で全68文書が一括完結する。

## 3. 一括切替手順 × 既存直接入力 対応表（新規ゲート追加なし）

| Stage | 一括切替手順 | 対応する既存直接入力 PR | 実行内容 |
|---:|---|---|---|
| 1 | 候補側で揃える | `#1415`, `#1416`, `#1433`（補助: `#1428`, `#1432`, `#1434`, `#1435`, `#1436`） | CLI 1.0・署名フィード・68文書（ready 14＋固定値反映6＋残テンプレート）・非収録29件（既表示8＋`#1433` 21件）を候補側へ整列 |
| 2 | Phase B切替 | `#1417`, `#1416`（補助: `#1431`, `#1432`） | 旧2リポ改名・非公開化→candidate 2リポ改名・Public化、Discussions/PVR有効化、切替日3種・確定URL2種を一括投入 |
| 3 | 公開 | `#1415`, `#1416`, `#1417`, `#1433` | 段階公開なしで全資産を同時公開状態へ移行 |
| 4 | 外部検証 | `#1417`, `#1416`（補助: `#1425`） | リダイレクト・Pages・Actions・保護設定・Discussions/PVR HTTP 200・残存 `{{...}}` 0件を検証 |
| 5 | SEO／告知 | `#1419`, `#1416` | 6外部施策を実行し、発行した本番 GA4 測定IDを `{{GA_ID}}` へ投入して `privacy-en/ja` 完結 |
| 6 | 上流連絡 | `#1418`, `#1420` | 79件一括承認提示（`#1418`）→オーナー承認後にバッチ送信（`#1420`） |
