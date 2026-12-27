# 切替前点検 人間向け統合チェックリスト ＋ 未確定 `null` トークン台帳

- **位置づけ**: 切替前点検の人間向け統合チェックリスト＋`null`トークン台帳 直接入力束（**`0/1 → 1/1`件**）。実点検自体は候補完成後のため **`0/1` 維持**。
- **既存機械直接入力・レシート参照（非重複・作り直しなし）**: `#1444`（機械入力ベース）、`#1459`（read-only 実行パス）、`#1464`（read-only 実測）、`#1469`（Build 532-blob 実測）、`#1472`（org外観・設定実測）、`#1477`（ライセンス・履歴・切り戻し現行照合）
- **関連参照**: `#1476`（G1提示パック最新版・Phase B 切り戻し手順）、`#1493`（68文書・84配置統合束）、`#1494`（公開直後外部検証 直接入力束）

> 本束は人間が最終確認・中止判断を行うための統合文書と `null` 台帳であり、既存PRの機械チェックの作り直し・実適用・実切替・マージ・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化は一切実施していません。

---

## 0. placeholder判断12種 決定済み方針（実値はすべて `null` 維持）

- **公開日・施行日・レビュー日**: 正式切替日を採用（実切替日は未確定のため `{{RELEASE_DATE}}` / `{{EFFECTIVE_DATE}}` / `{{REVIEW_DATE}}` は `null` 維持）
- **廃止告知期間**: 90日（セキュリティ緊急時例外あり）
- **セキュリティ初回応答**: 7日以内ベストエフォート
- **個人メール非公開**: `mailto:` 0件、GitHub Private Vulnerability Reporting / Discussions へ集約
- **GA4 有効化**: 測定ID（`{{GA_ID}}`）は W5 SEO 工程で発行・投入（現在 `null` 維持）
- **GitHub 機能有効化**: Discussions / Private Vulnerability Reporting は W3 Phase B 工程で有効化（`{{DISCUSSIONS_URL}}` / `{{SECURITY_ADVISORY_URL}}` は `null` 維持）

---

## 1. 切替前点検 5内訳 統合チェックリスト

### (1) ライセンス・NOTICE（`LICENSE_NOTICE`）
- **既存PR実測済み（`#1444`, `#1459`, `#1464`, `#1477`）**: Build root `LICENSE` 1/1・Catalog license/NOTICE 9/9（計10/10ピン）を現行HEAD（build `7c040213` / catalog `b78fbc61`）で一致確認済み。`#1423` 正式生産 296/296・NOTICE 正式閉包 83/83 との整合維持（再開放なし）。
- **切替直前に人間が確認すること**:
  - [ ] W2 68文書適用（`#1493`）および CLI 1.0 正式ビルド投入後、新規・更新ファイルにライセンス矛盾や第三者NOTICE欠落がないこと。
  - [ ] 配布物 296/296・NOTICE 閉包 83/83 の基準コミットから逸脱がないこと。
- **判定基準**:
  - **合格（PASS）**: 10/10 ピン・NOTICE 83/83 が切替直前HEADで維持、未記載第三者ライセンス混入 0件。
  - **不合格（FAIL）**: ライセンス/NOTICE の欠落・破損・意図しない改変、未閉包バイナリ混入。
  - **要判断（HOLD）**: 法的効力不変の軽微な書式差異はオーナー判断。
- **証跡**: `#1464`/`#1477` レシート＋切替直前HEADのライセンスピン再照合ログ（SHA-256一致記録）。
- **中止・切り戻し判断**: FAIL 1件以上で Phase B 切替を即時中止。修正・再閉包確認 PASS まで再開禁止。

### (2) 秘密情報・旧履歴・内部メモ混入（`SECRETS_HISTORY_INTERNAL_MEMO`）
- **既存PR実測済み（`#1444`, `#1459`, `#1469`, `#1477`）**: clean Build 532-blob（対象テキスト 453/453 検証済、マーカー 0/0/0、未検査79件記録済）、clean Catalog 58-blob 検証済（内部表現候補1件は要目視確認として記録）。`#1493` 全84配置で `mailto:` 0件確認済み。
- **切替直前に人間が確認すること**:
  - [ ] `#1477` 記録の Catalog 内部表現候補1件および Build 未検査79ファイルに機密・私的メモが含まれないことを人間が目視確認する。
  - [ ] 最終候補の `git log` に旧開発履歴・トークン・個人メール・staging専用URLが残っていないこと。
  - [ ] 全68文書で計画外（未確定 `null` 以外）の `{{...}}` トークンが残っていないこと。
- **判定基準**:
  - **合格（PASS）**: 秘密鍵・PAT・Webhook URL・`mailto:`・私的マスタメモ混入 0件、不要な旧履歴 0件。
  - **不合格（FAIL）**: 認証情報・個人メール・私的メモ・未公開内部URLが1件でも検出、または旧履歴混入。
  - **要判断（HOLD）**: 偽陽性候補（一般的技術表現）はオーナー目視承認時のみ継続可。
- **証跡**: `#1469`/`#1477` レシート、最終HEADスキャン結果、目視確認サインオフ記録。
- **中止・切り戻し判断**: 機密・個人情報・旧履歴混入が確定した場合は即時中止。履歴再生成・該当シークレット即時失効完了まで再開禁止。

### (3) org外観・設定引継ぎ（`ORG_APPEARANCE_AND_SETTING_INHERITANCE`）
- **既存PR実測済み（`#1444`, `#1464`, `#1472`）**: org公開外観フラグ・`.github` プロファイルblob・4リポID/HEAD は実測済み。管理者権限が必要な5項目（Secrets / Variables / Webhooks・Environments / Org Apps / Rule bypass actors）は未認証のため `null` 維持（`#1472 restrictedOrUnknown`）。
- **切替直前に人間が確認すること**:
  - [ ] オーナー権限で `#1459` の read-only 管理者点検（`--gh-readonly`、名前・件数のみ確認、秘密値は見ない・保存しない）を実施し、5項目の引継ぎ要否を確定する。
  - [ ] orgプロフィール・固定リポ表示が公開後名称と整合し、アーカイブ27件が非接触で保護されていること（`#1476`）。
- **判定基準**:
  - **合格（PASS）**: 管理者5項目の引継ぎ方針がすべて確定、org外観整合、アーカイブ27件保護確認済み。
  - **不合格（FAIL）**: 必須署名鍵・デプロイ設定の引継ぎ漏れ、不要Webhook/App誤引継ぎ、アーカイブ27件への意図しない変更。
  - **要判断（HOLD）**: 管理者5項目が未確認（`null`）のままの場合は HOLD（確認完了まで切替不可）。
- **証跡**: `#1472` レシート＋オーナー権限での名前・件数のみ確認ログ（秘密値除外）。
- **中止・切り戻し判断**: 引継ぎ漏れ・誤設定時は切替中止。切替後発覚時は該当Webhook/Appを即時無効化し、必要に応じ `BR-1..BR-5` / `CR-1..CR-6` へ移行。

### (4) Pages・Actions・branch protection（`PAGES_ACTIONS_BRANCH_PROTECTION`）
- **既存PR実測済み（`#1444`, `#1459`, `#1472`）**: `hasPages` (`false/true/false/false`)、`main protected` (`true/true/false/false`)、required check contexts (`1/1/0/0`)、workflows (`44/22/2/1`) を実測済み。管理者詳細（Pages設定・Actions権限・branch protection全ルール）は 401/404 のため未確定。
- **切替直前に人間が確認すること**:
  - [ ] 切替後の `pgextwin/build` / `pgextwin/catalog` に対する `main` 保護・required checks・Actions最小権限をオーナー権限で確認する。
  - [ ] GitHub Pages 配信ソース（`https://pgextwin.github.io/catalog/`）と、Phase B で有効化する Discussions / Private Vulnerability Reporting の手順を確認する。
- **判定基準**:
  - **合格（PASS）**: `main` 保護・Actions権限・Pages設定が設計通り適用可能、旧 `*-dev` 側のPages公開停止手順が確認済み。
  - **不合格（FAIL）**: `main` 無保護、過剰なActions書込権限、Pages配信先衝突。
  - **要判断（HOLD）**: 管理者詳細が 401/404 のまま未確認の場合は HOLD。
- **証跡**: `#1472` レシート＋オーナー権限での read-only 設定確認記録。
- **中止・切り戻し判断**: 保護欠落やPages配信異常時は切替中止（または即時非公開化・`BR-1..BR-5` / `CR-1..CR-6` 実行）。

### (5) 切り戻し手順（`ROLLBACK_PROCEDURE`）
- **既存PR実測済み（`#1444`, `#1476`, `#1477`, `#1493`）**: `#1309` 手順および `#1476` Phase B 切り戻し（`BR-1..BR-5` / `CR-1..CR-6`）を現行HEAD（`#1477`）と照合済み。68文書統合パッチ（`#1493`）の `git apply -R` 完全復元も検証済み。
- **切替直前に人間が確認すること**:
  - [ ] 旧4リポID・現行HEAD（build `7c040213` / catalog `b78fbc61`）の手元スナップショットと、切り戻し発動判断者（オーナー）の連絡経路を確認する。
  - [ ] アーカイブ27件を誤って削除・変更しないガードが全手順に明記されていること。
- **判定基準**:
  - **合格（PASS）**: 切り戻し手順・対象ID・HEAD・判断者・発動条件がすべて確定し即実行可能。
  - **不合格（FAIL）**: 対象ID/HEAD不明確、または承認経路未確保。
  - **要判断（HOLD）**: 切替直前にHEADが更新された場合は最新HEAD再記録まで HOLD。
- **証跡**: 切替直前4リポID・HEADスナップショットおよび判断者確認記録。
- **中止・切り戻し判断**: 不備がある場合は Phase B 切替を開始しない。

---

## 2. 未確定 `null` トークン台帳（全18種・すべて `UNINJECTED_NULL` 維持）

| トークン名 | 影響文書数 | 影響書込枠 | 区分 | 解消条件 | 解消工程 |
|---|---:|---:|---|---|---|
| `{{CLI_EXE_URL}}` | 6 | 6 | `cli_1_0_release` | CLI 1.0 公開 `pgextwin.exe` 匿名 HTTP 200 実URL確定 | 残工程#1: CLI 1.0 正式ビルド |
| `{{CLI_RELEASE_DOWNLOAD_URL}}` | 6 | 6 | `cli_1_0_release` | CLI 1.0 正式 GitHub Release ダウンロードURL確定 | 残工程#1: CLI 1.0 正式ビルド |
| `{{CLI_RELEASE_TAG}}` | 12 | 14 | `cli_1_0_release` | CLI 1.0 正式タグ（`cli-vX.Y.Z`）確定 | 残工程#1: CLI 1.0 正式ビルド |
| `{{CLI_RELEASE_VERSION}}` | 24 | 24 | `cli_1_0_release` | CLI 1.0 正式セマンティックバージョン（`X.Y.Z`）確定 | 残工程#1: CLI 1.0 正式ビルド |
| `{{CLI_SHA256}}` | 6 | 6 | `cli_1_0_release` | CLI 1.0 `pgextwin.exe` 実測 SHA-256（小文字）確定 | 残工程#1: CLI 1.0 正式ビルド |
| `{{CLI_VERSION}}` | 4 | 8 | `cli_1_0_release` | CLI 1.0 正式バージョン表記確定 | 残工程#1: CLI 1.0 正式ビルド |
| `{{RELEASE_TAG}}` | 4 | 6 | `cli_1_0_release` | 初回公開リリース正式タグ確定 | 残工程#1: CLI 1.0 正式ビルド |
| `{{PUBLISHED_COMBINATION_COUNT}}` | 2 | 2 | `signed_feed_v1` | 署名カタログフィード v1 実公開組合せ件数確定 | 残工程#1: 署名フィード v1 確定 |
| `{{SIGNED_CATALOG_SHA256}}` | 2 | 2 | `signed_feed_v1` | 署名カタログフィード v1 実測 SHA-256 確定 | 残工程#1: 署名フィード v1 確定 |
| `{{EFFECTIVE_DATE}}` | 4 | 4 | `dates_and_policy` | 正式一括切替日（`YYYY-MM-DD`）確定 | 残工程#6: W3 Phase B 正式切替 |
| `{{RELEASE_DATE}}` | 4 | 6 | `dates_and_policy` | 正式一括切替日（`YYYY-MM-DD`）確定 | 残工程#6: W3 Phase B 正式切替 |
| `{{REVIEW_DATE}}` | 2 | 2 | `dates_and_policy` | 正式一括切替日（`YYYY-MM-DD`）確定 | 残工程#6: W3 Phase B 正式切替 |
| `{{DISCUSSIONS_URL}}` | 4 | 4 | `github_features` | Phase B で GitHub Discussions 有効化・HTTP 200 実URL確定 | 残工程#6: W3 Phase B 機能有効化 |
| `{{SECURITY_ADVISORY_URL}}` | 2 | 2 | `github_features` | Phase B で Private Vulnerability Reporting 有効化・実URL確定 | 残工程#6: W3 Phase B 機能有効化 |
| `{{EXIT_CODE_SPEC_URL}}` | 2 | 2 | `phase_b_endpoints` | Phase B 完了後の公開終了コード仕様 URL HTTP 200 確定 | 残工程#6: W3 Phase B 公開URL確定 |
| `{{JSON_SCHEMA_URL}}` | 2 | 2 | `phase_b_endpoints` | Phase B 完了後の公開 JSON スキーマ URL HTTP 200 確定 | 残工程#6: W3 Phase B 公開URL確定 |
| `{{SIGNED_FEED_ENDPOINT_URL}}` | 2 | 2 | `phase_b_endpoints` | Phase B 完了後の公開署名フィードURL HTTP 200 確定 | 残工程#6: W3 Phase B 公開URL確定 |
| `{{GA_ID}}` | 2 | 2 | `contact_emails_and_ga` | W5 SEO 工程で GA4 測定ID（`G-XXXXXXXXXX`）発行・投入 | 残工程#8: W5 SEO 外部6施策 |

## 3. 切替前点検 管理者 read-only 実測待ち項目（5項目・`#1472 restrictedOrUnknown` 由来、すべて `null` 維持）

| 項目名 | 影響文書数 | 解消条件 | 解消工程 |
|---|---:|---|---|
| `liveSecretPresenceOrNames` | 0 | オーナー権限で名前・件数のみ read-only 確認（秘密値は非保存） | 残工程#2: 切替直前 管理者read-only点検 |
| `liveVariablePresenceOrNames` | 0 | オーナー権限で名前・件数のみ read-only 確認（値は非保存） | 残工程#2: 切替直前 管理者read-only点検 |
| `liveWebhookOrEnvironmentSettingReadback` | 0 | オーナー権限で設定有無・引継ぎ要否を read-only 確認 | 残工程#2: 切替直前 管理者read-only点検 |
| `liveOrgAppAssignmentMembership` | 0 | オーナー権限で GitHub App 割当範囲を read-only 確認 | 残工程#2: 切替直前 管理者read-only点検 |
| `currentRuleBypassActors` | 0 | オーナー権限で branch protection / ruleset バイパス権限者を read-only 確認 | 残工程#2: 切替直前 管理者read-only点検 |
