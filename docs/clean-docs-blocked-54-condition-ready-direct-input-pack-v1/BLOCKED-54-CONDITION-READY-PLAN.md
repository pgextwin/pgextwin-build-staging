# 公開ドキュメント blocked 54文書 解消条件別 ready化 直接入力パック（`0/54 → 54/54`）

**ステータス: 解消条件別ready化直接入力 `54/54`文書（68書込枠）完了 / `ready 14/68`・`blocked 54/68`・`clean本適用 0/68`・全24未確定値 `null` 維持。正本: `#1416`（HEAD `975c090b`）。**

## 1. 54文書の群別内訳（`#1416` 正本完全一致）

| 区分 | 該当文書数 (EN/JA) | 適用順レンジ | 適用ゲート |
|---|---:|---|---|
| `cli_1_0_release` 単独 | **28** (14/14) | 1–28 | CLI 1.0正式リリース＋配布物URL/SHA-256確定で即ready化 |
| `dates_and_policy` 単独 | **4** (2/2) | 29–32 | オーナー日付・ポリシー確定（`#1422`）で即ready化 |
| `contact_emails_and_ga` 単独 | **4** (2/2) | 33–36 | オーナー連絡先確定（`#1422`）で即ready化 |
| `github_features` 単独 | **2** (1/1) | 37–38 | GitHub Discussions有効化確認（`#1422`）で即ready化 |
| **複数群**（2〜3群複合） | **16** (8/8) | 39–54 | **所属する全条件群が充足した後のみ** ready化・適用（単独群充足だけでは適用不可） |
| **合計** | **54** (27/27) | **1–54（68書込枠）** | **重複 `0` / 欠落 `0` / 全24値 `null` 維持** |

## 2. 解消条件6群の確認材料・確認手順・差し込み形式（値は全 `null` 維持）

### 群 1: `cli_1_0_release`（7トークン）
- **確認材料**: pgextwin/build（正式cleanリポ）のCLI 1.0正式GitHub Releaseページおよび公開タグ（cli-v1.0.x） / 公開配布物 pgextwin.exe の実ダウンロードURL（anonymous HTTP 200）および公式SHA-256チェックサム
- **確認手順**: GitHub Release API/画面で正式リリース公開を確認し、pgextwin.exeのHTTP 200とSHA-256（64桁小文字hex）を実測照合する
- **差し込み手順**: #1416の resolve_and_apply_54_blocked_docs.py へ渡すJSON入力の該当トークンキーに実測確定値を設定し、対象スロットのテンプレート内の {{TOKEN}} を厳密文字列置換する（現在値はすべてnull維持）
- **対象トークン（全 `null` 維持）**: `{{CLI_RELEASE_VERSION}}`, `{{CLI_VERSION}}`, `{{CLI_RELEASE_TAG}}`, `{{RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_SHA256}}`

### 群 2: `dates_and_policy`（5トークン）
- **確認材料**: オーナー判断記録（#1422判断提示パックに対する正式承認・確定値指定） / 正式公開日・規約施行日・Docs Hubレビュー日（YYYY-MM-DD）および非推奨告知期間・セキュリティ初回応答SLAの承認文言
- **確認手順**: オーナーの明示承認ログで5種の確定値（日付はYYYY-MM-DD形式、ポリシー文言はEN/JA整合）を確認する
- **差し込み手順**: #1416テンプレートの該当 {{TOKEN}} へオーナー承認済み確定値を厳密置換する（現在値はすべてnull維持）
- **対象トークン（全 `null` 維持）**: `{{RELEASE_DATE}}`, `{{EFFECTIVE_DATE}}`, `{{REVIEW_DATE}}`, `{{DEPRECATION_NOTICE_WINDOW}}`, `{{SECURITY_RESPONSE_SLA}}`

### 群 3: `contact_emails_and_ga`（5トークン）
- **確認材料**: オーナー判断記録（#1422判断提示パックに対する公開用連絡先メールアドレス実値指定、または窓口一本化改訂指示） / GA4有効化時はオーナー発行の本番Webデータストリーム測定ID（G-形式）、無効化時はPrivacy文書のGA記載削除指示
- **確認手順**: オーナー承認ログで公開可と確認された連絡先アドレス/GA4方針を確認し、私的メールアドレス混入がないことを検査する
- **差し込み手順**: #1416テンプレートの該当 {{TOKEN}} へオーナー指定値のみを置換する（GA4無効化時はPrivacy文書の該当節削除パッチで適用、現在値はすべてnull維持）
- **対象トークン（全 `null` 維持）**: `{{SECURITY_CONTACT_EMAIL}}`, `{{CONDUCT_CONTACT_EMAIL}}`, `{{PRIVACY_CONTACT_EMAIL}}`, `{{ACCESSIBILITY_CONTACT_EMAIL}}`, `{{GA_ID}}`

### 群 4: `github_features`（2トークン）
- **確認材料**: 対象cleanリポのGitHub設定で has_discussions=true および Private Vulnerability Reporting enabled=true が実測確認されたこと（または無効維持による文書改訂承認）
- **確認手順**: gh apiで対象リポの has_discussions と security_and_analysis / private_vulnerability_reporting の有効化および対象URLのHTTP 200を確認する
- **差し込み手順**: #1416テンプレートの {{DISCUSSIONS_URL}} / {{SECURITY_ADVISORY_URL}} へ有効化済み公式HTTPS URLを置換する（現在値はすべてnull維持）
- **対象トークン（全 `null` 維持）**: `{{DISCUSSIONS_URL}}`, `{{SECURITY_ADVISORY_URL}}`

### 群 5: `phase_b_endpoints`（3トークン）
- **確認材料**: clean切替 Phase B（#1417）完了後の正式公開リポ・GitHub Pages上の実URL（anonymous HTTP 200）
- **確認手順**: #1417 Phase B切替事後確認で3エンドポイント（署名フィード・JSONスキーマ・終了コード仕様）のanonymous HTTP 200を実測確認する
- **差し込み手順**: #1416テンプレートの3トークンへPhase B実測URLを置換する（現在値はすべてnull維持）
- **対象トークン（全 `null` 維持）**: `{{SIGNED_FEED_ENDPOINT_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{EXIT_CODE_SPEC_URL}}`

### 群 6: `signed_feed_v1`（2トークン）
- **確認材料**: 正式署名済みカタログフィードの生成完了と公式SHA-256・公開組合せ件数の実測値
- **確認手順**: 正式署名カタログファイルのSHA-256（64桁hex）および収録組合せ件数をカタログ生成物から実測照合する
- **差し込み手順**: #1416テンプレートの2トークンへ正式署名フィード実測値を置換する（現在値はすべてnull維持）
- **対象トークン（全 `null` 維持）**: `{{SIGNED_CATALOG_SHA256}}`, `{{PUBLISHED_COMBINATION_COUNT}}`

## 3. 共通 適用後検証・途中停止条件・切り戻し手順

- **適用後検証**: (a) 全適用スロットで `{{` / `}}` 残存0件、(b) EN/JA対訳リンク・相互リンク整合、(c) `git diff --name-only` で条件未充足の他blocked文書混入0件、(d) `#1416` オフラインテスト再実行PASS。
- **途中停止条件**: 所属条件群のうち1群でも未充足／確認材料不足、残存placeholder検出、対象リポpreimage競合、未解消文書の誤混入が1件でもあれば即時停止。
- **切り戻し手順**: `overwrite`枠は適用直前コミットから `git checkout <pre_apply_sha> -- <path>` で原状復帰、`create`枠は `git rm <path>`（未コミット時は削除）で撤去。

## 4. blocked 54文書（68書込枠）一覧表

| 順 | 文書ID | EN/JA | 区分 | 所属解消条件群 | 未確定トークン（全 `null`） | 書込枠（リポ:パス / action） |
|---:|---|---|---|---|---|---|
| 1 | `website-copy-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}` | `pgextwin/catalog-clean-candidate:docs/website/website-copy-en.md` (create) |
| 2 | `website-copy-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}` | `pgextwin/catalog-clean-candidate:docs/website/website-copy-ja.md` (create) |
| 3 | `install-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}` | `pgextwin/catalog-clean-candidate:site/en/docs/install.md` (create) |
| 4 | `install-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/install.md` (create) |
| 5 | `issue-templates-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_TAG}}` | `pgextwin/build-clean-candidate:.github/ISSUE_TEMPLATE/bug_report_en.md` (create)<br>`pgextwin/build-clean-candidate:.github/ISSUE_TEMPLATE/feature_request_en.md` (create)<br>`pgextwin/catalog-clean-candidate:.github/ISSUE_TEMPLATE/bug_report_en.md` (create)<br>`pgextwin/catalog-clean-candidate:.github/ISSUE_TEMPLATE/feature_request_en.md` (create) |
| 6 | `issue-templates-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_TAG}}` | `pgextwin/build-clean-candidate:.github/ISSUE_TEMPLATE/bug_report_ja.md` (create)<br>`pgextwin/build-clean-candidate:.github/ISSUE_TEMPLATE/feature_request_ja.md` (create)<br>`pgextwin/catalog-clean-candidate:.github/ISSUE_TEMPLATE/bug_report_ja.md` (create)<br>`pgextwin/catalog-clean-candidate:.github/ISSUE_TEMPLATE/feature_request_ja.md` (create) |
| 7 | `versioning-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_VERSION}}` | `pgextwin/build-clean-candidate:docs/VERSIONING.md` (create)<br>`pgextwin/catalog-clean-candidate:docs/VERSIONING.md` (create) |
| 8 | `versioning-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_VERSION}}` | `pgextwin/build-clean-candidate:docs/VERSIONING_ja.md` (create)<br>`pgextwin/catalog-clean-candidate:docs/VERSIONING_ja.md` (create) |
| 9 | `download-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/download.md` (create) |
| 10 | `download-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/download.md` (create) |
| 11 | `getting-started-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/getting-started.md` (create) |
| 12 | `getting-started-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/getting-started.md` (create) |
| 13 | `quickstart-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/quickstart.md` (create) |
| 14 | `quickstart-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/quickstart.md` (create) |
| 15 | `cli-quick-reference-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/cli-quick-reference.md` (create) |
| 16 | `cli-quick-reference-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/cli-quick-reference.md` (create) |
| 17 | `architecture-overview-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/architecture-overview.md` (create) |
| 18 | `architecture-overview-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/architecture-overview.md` (create) |
| 19 | `glossary-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/glossary.md` (create) |
| 20 | `glossary-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/glossary.md` (create) |
| 21 | `use-cases-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/use-cases.md` (create) |
| 22 | `use-cases-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/use-cases.md` (create) |
| 23 | `examples-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/examples.md` (create) |
| 24 | `examples-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/examples.md` (create) |
| 25 | `recipes-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/recipes.md` (create) |
| 26 | `recipes-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/recipes.md` (create) |
| 27 | `cli-reference-en` | `en` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/en/docs/cli-reference.md` (create) |
| 28 | `cli-reference-ja` | `ja` | `cli_1_0_release` | `cli_1_0_release` | `{{CLI_RELEASE_VERSION}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/cli-reference.md` (create) |
| 29 | `terms-en` | `en` | `dates_and_policy` | `dates_and_policy` | `{{EFFECTIVE_DATE}}` | `pgextwin/catalog-clean-candidate:site/en/docs/terms.md` (create) |
| 30 | `terms-ja` | `ja` | `dates_and_policy` | `dates_and_policy` | `{{EFFECTIVE_DATE}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/terms.md` (create) |
| 31 | `deprecation-en` | `en` | `dates_and_policy` | `dates_and_policy` | `{{DEPRECATION_NOTICE_WINDOW}}` | `pgextwin/build-clean-candidate:docs/DEPRECATION.md` (create)<br>`pgextwin/catalog-clean-candidate:docs/DEPRECATION.md` (create) |
| 32 | `deprecation-ja` | `ja` | `dates_and_policy` | `dates_and_policy` | `{{DEPRECATION_NOTICE_WINDOW}}` | `pgextwin/build-clean-candidate:docs/DEPRECATION_ja.md` (create)<br>`pgextwin/catalog-clean-candidate:docs/DEPRECATION_ja.md` (create) |
| 33 | `code-of-conduct-en` | `en` | `contact_emails_and_ga` | `contact_emails_and_ga` | `{{CONDUCT_CONTACT_EMAIL}}` | `pgextwin/build-clean-candidate:CODE_OF_CONDUCT.md` (create)<br>`pgextwin/catalog-clean-candidate:CODE_OF_CONDUCT.md` (create) |
| 34 | `code-of-conduct-ja` | `ja` | `contact_emails_and_ga` | `contact_emails_and_ga` | `{{CONDUCT_CONTACT_EMAIL}}` | `pgextwin/build-clean-candidate:CODE_OF_CONDUCT_ja.md` (create)<br>`pgextwin/catalog-clean-candidate:CODE_OF_CONDUCT_ja.md` (create) |
| 35 | `accessibility-en` | `en` | `contact_emails_and_ga` | `contact_emails_and_ga` | `{{ACCESSIBILITY_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate:site/en/docs/accessibility.md` (create) |
| 36 | `accessibility-ja` | `ja` | `contact_emails_and_ga` | `contact_emails_and_ga` | `{{ACCESSIBILITY_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/accessibility.md` (create) |
| 37 | `troubleshooting-en` | `en` | `github_features` | `github_features` | `{{DISCUSSIONS_URL}}` | `pgextwin/catalog-clean-candidate:site/en/docs/troubleshooting.md` (create) |
| 38 | `troubleshooting-ja` | `ja` | `github_features` | `github_features` | `{{DISCUSSIONS_URL}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/troubleshooting.md` (create) |
| 39 | `release-notes-en` | `en` | `multi_group` | `cli_1_0_release`, `dates_and_policy`, `signed_feed_v1` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{SIGNED_CATALOG_SHA256}}` | `pgextwin/build-clean-candidate:docs/releases/release-notes-en.md` (create) |
| 40 | `release-notes-ja` | `ja` | `multi_group` | `cli_1_0_release`, `dates_and_policy`, `signed_feed_v1` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{SIGNED_CATALOG_SHA256}}` | `pgextwin/build-clean-candidate:docs/releases/release-notes-ja.md` (create) |
| 41 | `security-en` | `en` | `multi_group` | `contact_emails_and_ga`, `dates_and_policy`, `github_features` | `{{SECURITY_ADVISORY_URL}}`, `{{SECURITY_CONTACT_EMAIL}}`, `{{SECURITY_RESPONSE_SLA}}` | `pgextwin/build-clean-candidate:SECURITY.md` (create) |
| 42 | `security-ja` | `ja` | `multi_group` | `contact_emails_and_ga`, `dates_and_policy`, `github_features` | `{{SECURITY_ADVISORY_URL}}`, `{{SECURITY_CONTACT_EMAIL}}`, `{{SECURITY_RESPONSE_SLA}}` | `pgextwin/build-clean-candidate:SECURITY_ja.md` (create) |
| 43 | `support-en` | `en` | `multi_group` | `cli_1_0_release`, `github_features` | `{{CLI_RELEASE_TAG}}`, `{{DISCUSSIONS_URL}}` | `pgextwin/build-clean-candidate:SUPPORT.md` (create) |
| 44 | `support-ja` | `ja` | `multi_group` | `cli_1_0_release`, `github_features` | `{{CLI_RELEASE_TAG}}`, `{{DISCUSSIONS_URL}}` | `pgextwin/build-clean-candidate:SUPPORT_ja.md` (create) |
| 45 | `privacy-en` | `en` | `multi_group` | `contact_emails_and_ga`, `dates_and_policy` | `{{EFFECTIVE_DATE}}`, `{{GA_ID}}`, `{{PRIVACY_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate:site/en/docs/privacy.md` (create) |
| 46 | `privacy-ja` | `ja` | `multi_group` | `contact_emails_and_ga`, `dates_and_policy` | `{{EFFECTIVE_DATE}}`, `{{GA_ID}}`, `{{PRIVACY_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/privacy.md` (create) |
| 47 | `changelog-en` | `en` | `multi_group` | `cli_1_0_release`, `dates_and_policy` | `{{CLI_VERSION}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}` | `pgextwin/build-clean-candidate:CHANGELOG.md` (create)<br>`pgextwin/catalog-clean-candidate:CHANGELOG.md` (create) |
| 48 | `changelog-ja` | `ja` | `multi_group` | `cli_1_0_release`, `dates_and_policy` | `{{CLI_VERSION}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}` | `pgextwin/build-clean-candidate:CHANGELOG_ja.md` (create)<br>`pgextwin/catalog-clean-candidate:CHANGELOG_ja.md` (create) |
| 49 | `reference-catalog-feed-en` | `en` | `multi_group` | `cli_1_0_release`, `phase_b_endpoints` | `{{CLI_RELEASE_VERSION}}`, `{{SIGNED_FEED_ENDPOINT_URL}}` | `pgextwin/catalog-clean-candidate:site/en/docs/reference-catalog-feed.md` (create) |
| 50 | `reference-catalog-feed-ja` | `ja` | `multi_group` | `cli_1_0_release`, `phase_b_endpoints` | `{{CLI_RELEASE_VERSION}}`, `{{SIGNED_FEED_ENDPOINT_URL}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/reference-catalog-feed.md` (create) |
| 51 | `api-json-automation-en` | `en` | `multi_group` | `cli_1_0_release`, `phase_b_endpoints` | `{{CLI_RELEASE_VERSION}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{JSON_SCHEMA_URL}}` | `pgextwin/catalog-clean-candidate:site/en/docs/api-json-automation.md` (create) |
| 52 | `api-json-automation-ja` | `ja` | `multi_group` | `cli_1_0_release`, `phase_b_endpoints` | `{{CLI_RELEASE_VERSION}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{JSON_SCHEMA_URL}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/api-json-automation.md` (create) |
| 53 | `docs-hub-en` | `en` | `multi_group` | `cli_1_0_release`, `dates_and_policy` | `{{CLI_RELEASE_TAG}}`, `{{REVIEW_DATE}}` | `pgextwin/catalog-clean-candidate:site/en/docs/index.md` (create) |
| 54 | `docs-hub-ja` | `ja` | `multi_group` | `cli_1_0_release`, `dates_and_policy` | `{{CLI_RELEASE_TAG}}`, `{{REVIEW_DATE}}` | `pgextwin/catalog-clean-candidate:site/ja/docs/index.md` (create) |
