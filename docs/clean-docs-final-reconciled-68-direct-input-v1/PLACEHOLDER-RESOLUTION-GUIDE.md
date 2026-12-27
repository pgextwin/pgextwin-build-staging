# 公開ドキュメント68文書 未確定プレースホルダ解消・置換ガイド（全30種）

全30種のプレースホルダは、現在 Markdown 本文中で `{{UPPER_SNAKE_CASE}}`、JSONマニフェスト中で `null`（`status: "undetermined"`）のまま保持している。推測・捏造による仮埋めは一切行っていない。

## 未確定プレースホルダ一覧（30種）
| トークン | 状態（JSON） | カテゴリ | 確定担当（誰が何を決めるか） | 想定形式 | ファイル数 | 連動グループ |
|---|---|---|---|---|---:|---|
| `{{ACCESSIBILITY_CONTACT_EMAIL}}` | `null`（未確定） | `contact_and_analytics` | Owner (Public contact mailbox setup) | Email address | 2 | — |
| `{{BUILD_ISSUES_URL}}` | `null`（未確定） | `repository_urls` | Owner (Phase B clean build repo public rename) | https://github.com/pgextwin/<build-repo>/issues | 6 | — |
| `{{BUILD_RELEASES_URL}}` | `null`（未確定） | `repository_urls` | Owner (Phase B clean build repo public rename) | https://github.com/pgextwin/<build-repo>/releases | 2 | — |
| `{{BUILD_REPO_URL}}` | `null`（未確定） | `repository_urls` | Owner (Phase B clean build repo public rename) | https://github.com/pgextwin/<build-repo> | 2 | — |
| `{{CATALOG_ISSUES_URL}}` | `null`（未確定） | `repository_urls` | Owner (Phase B clean catalog repo public rename) | https://github.com/pgextwin/<catalog-repo>/issues | 6 | — |
| `{{CATALOG_REPO_URL}}` | `null`（未確定） | `repository_urls` | Owner (Phase B clean catalog repo public rename) | https://github.com/pgextwin/<catalog-repo> | 2 | — |
| `{{CLI_EXE_URL}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal CLI 1.0 release) | https://.../pgextwin.exe | 6 | `co_resolve_cli_download_url` |
| `{{CLI_RELEASE_DOWNLOAD_URL}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal CLI 1.0 release) | https://.../pgextwin.exe | 6 | `co_resolve_cli_download_url` |
| `{{CLI_RELEASE_TAG}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal CLI 1.0 release) | Tag e.g. v1.0.0 | 12 | `co_resolve_release_tag` |
| `{{CLI_RELEASE_VERSION}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal CLI 1.0 release) | SemVer e.g. 1.0.0 | 24 | `co_resolve_cli_version` |
| `{{CLI_SHA256}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal CLI 1.0 release) | 64-hex lowercase SHA-256 | 6 | — |
| `{{CLI_VERSION}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal CLI 1.0 release) | SemVer e.g. 1.0.0 | 4 | `co_resolve_cli_version` |
| `{{CONDUCT_CONTACT_EMAIL}}` | `null`（未確定） | `contact_and_analytics` | Owner (Public contact mailbox setup) | Email address | 2 | — |
| `{{DEPRECATION_NOTICE_WINDOW}}` | `null`（未確定） | `dates_and_policies` | Owner (Lifecycle policy approval) | Duration e.g. 90 days | 2 | — |
| `{{DISCUSSIONS_URL}}` | `null`（未確定） | `repository_urls` | Owner (GitHub Discussions enablement) | https://github.com/pgextwin/.../discussions | 4 | — |
| `{{EFFECTIVE_DATE}}` | `null`（未確定） | `dates_and_policies` | Owner (Policy effective date) | YYYY-MM-DD | 4 | — |
| `{{EXIT_CODE_SPEC_URL}}` | `null`（未確定） | `site_and_endpoints` | Owner / Release Engineering (Phase B docs publish) | https://... | 2 | — |
| `{{GA_ID}}` | `null`（未確定） | `contact_and_analytics` | Owner (Analytics decision / Measurement ID) | G-XXXXXXXXXX or disabled policy | 2 | — |
| `{{JSON_SCHEMA_URL}}` | `null`（未確定） | `site_and_endpoints` | Owner / Release Engineering (Phase B schema publish) | https://.../schema/... | 2 | — |
| `{{PRIVACY_CONTACT_EMAIL}}` | `null`（未確定） | `contact_and_analytics` | Owner (Public contact mailbox setup) | Email address | 2 | — |
| `{{PUBLISHED_COMBINATION_COUNT}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal feed publish) | Positive integer | 2 | — |
| `{{RELEASE_DATE}}` | `null`（未確定） | `dates_and_policies` | Owner / Release Engineering (Publication date) | YYYY-MM-DD | 4 | — |
| `{{RELEASE_TAG}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal CLI 1.0 release) | Tag e.g. v1.0.0 | 4 | `co_resolve_release_tag` |
| `{{REVIEW_DATE}}` | `null`（未確定） | `dates_and_policies` | Owner / Docs Maintainer (Docs Hub review) | YYYY-MM-DD | 2 | — |
| `{{SECURITY_ADVISORY_URL}}` | `null`（未確定） | `repository_urls` | Owner (GitHub Security Advisories enablement) | https://github.com/pgextwin/.../security/advisories/new | 2 | — |
| `{{SECURITY_CONTACT_EMAIL}}` | `null`（未確定） | `contact_and_analytics` | Owner (Public contact mailbox setup) | Email address | 2 | — |
| `{{SECURITY_RESPONSE_SLA}}` | `null`（未確定） | `dates_and_policies` | Owner (Security response policy approval) | Duration e.g. 5 business days | 2 | — |
| `{{SIGNED_CATALOG_SHA256}}` | `null`（未確定） | `cli_release_artifacts` | Release Engineering (Formal feed publish) | 64-hex lowercase SHA-256 | 2 | — |
| `{{SIGNED_FEED_ENDPOINT_URL}}` | `null`（未確定） | `site_and_endpoints` | Owner / Release Engineering (Phase B feed publish) | https://.../feed.json | 2 | — |
| `{{SITE_BASE_URL}}` | `null`（未確定） | `site_and_endpoints` | Owner (Phase B public domain/Pages cutover) | https://... | 70 | — |

## 対象文書一覧（トークン別）
- `{{ACCESSIBILITY_CONTACT_EMAIL}}`（2ファイル）: `accessibility-en`, `accessibility-ja`
- `{{BUILD_ISSUES_URL}}`（6ファイル）: `contributing-en`, `contributing-ja`, `support-en`, `support-ja`, `troubleshooting-en`, `troubleshooting-ja`
- `{{BUILD_RELEASES_URL}}`（2ファイル）: `repository-readme-en`, `repository-readme-ja`
- `{{BUILD_REPO_URL}}`（2ファイル）: `architecture-overview-en`, `architecture-overview-ja`
- `{{CATALOG_ISSUES_URL}}`（6ファイル）: `accessibility-en`, `accessibility-ja`, `support-en`, `support-ja`, `troubleshooting-en`, `troubleshooting-ja`
- `{{CATALOG_REPO_URL}}`（2ファイル）: `architecture-overview-en`, `architecture-overview-ja`
- `{{CLI_EXE_URL}}`（6ファイル）: `install-en`, `install-ja`, `release-notes-en`, `release-notes-ja`, `website-copy-en`, `website-copy-ja`
- `{{CLI_RELEASE_DOWNLOAD_URL}}`（6ファイル）: `download-en`, `download-ja`, `getting-started-en`, `getting-started-ja`, `quickstart-en`, `quickstart-ja`
- `{{CLI_RELEASE_TAG}}`（12ファイル）: `docs-hub-en`, `docs-hub-ja`, `install-en`, `install-ja`, `issue-templates-en`, `issue-templates-ja`, `release-notes-en`, `release-notes-ja`, `support-en`, `support-ja`, `website-copy-en`, `website-copy-ja`
- `{{CLI_RELEASE_VERSION}}`（24ファイル）: `api-json-automation-en`, `api-json-automation-ja`, `architecture-overview-en`, `architecture-overview-ja`, `cli-quick-reference-en`, `cli-quick-reference-ja`, `cli-reference-en`, `cli-reference-ja`, `download-en`, `download-ja`, `examples-en`, `examples-ja`, `getting-started-en`, `getting-started-ja`, `glossary-en`, `glossary-ja`, `quickstart-en`, `quickstart-ja`, `recipes-en`, `recipes-ja`, `reference-catalog-feed-en`, `reference-catalog-feed-ja`, `use-cases-en`, `use-cases-ja`
- `{{CLI_SHA256}}`（6ファイル）: `install-en`, `install-ja`, `release-notes-en`, `release-notes-ja`, `website-copy-en`, `website-copy-ja`
- `{{CLI_VERSION}}`（4ファイル）: `changelog-en`, `changelog-ja`, `versioning-en`, `versioning-ja`
- `{{CONDUCT_CONTACT_EMAIL}}`（2ファイル）: `code-of-conduct-en`, `code-of-conduct-ja`
- `{{DEPRECATION_NOTICE_WINDOW}}`（2ファイル）: `deprecation-en`, `deprecation-ja`
- `{{DISCUSSIONS_URL}}`（4ファイル）: `support-en`, `support-ja`, `troubleshooting-en`, `troubleshooting-ja`
- `{{EFFECTIVE_DATE}}`（4ファイル）: `privacy-en`, `privacy-ja`, `terms-en`, `terms-ja`
- `{{EXIT_CODE_SPEC_URL}}`（2ファイル）: `api-json-automation-en`, `api-json-automation-ja`
- `{{GA_ID}}`（2ファイル）: `privacy-en`, `privacy-ja`
- `{{JSON_SCHEMA_URL}}`（2ファイル）: `api-json-automation-en`, `api-json-automation-ja`
- `{{PRIVACY_CONTACT_EMAIL}}`（2ファイル）: `privacy-en`, `privacy-ja`
- `{{PUBLISHED_COMBINATION_COUNT}}`（2ファイル）: `release-notes-en`, `release-notes-ja`
- `{{RELEASE_DATE}}`（4ファイル）: `changelog-en`, `changelog-ja`, `release-notes-en`, `release-notes-ja`
- `{{RELEASE_TAG}}`（4ファイル）: `changelog-en`, `changelog-ja`, `release-notes-en`, `release-notes-ja`
- `{{REVIEW_DATE}}`（2ファイル）: `docs-hub-en`, `docs-hub-ja`
- `{{SECURITY_ADVISORY_URL}}`（2ファイル）: `security-en`, `security-ja`
- `{{SECURITY_CONTACT_EMAIL}}`（2ファイル）: `security-en`, `security-ja`
- `{{SECURITY_RESPONSE_SLA}}`（2ファイル）: `security-en`, `security-ja`
- `{{SIGNED_CATALOG_SHA256}}`（2ファイル）: `release-notes-en`, `release-notes-ja`
- `{{SIGNED_FEED_ENDPOINT_URL}}`（2ファイル）: `reference-catalog-feed-en`, `reference-catalog-feed-ja`
- `{{SITE_BASE_URL}}`（70ファイル）: `accessibility-en`, `accessibility-ja`, `api-json-automation-en`, `api-json-automation-ja`, `architecture-overview-en`, `architecture-overview-ja`, `changelog-en`, `changelog-ja`, `cli-quick-reference-en`, `cli-quick-reference-ja`, `cli-reference-en`, `cli-reference-ja`, `code-of-conduct-en`, `code-of-conduct-ja`, `concepts-en`, `concepts-ja`, `contributing-en`, `contributing-ja`, `deprecation-en`, `deprecation-ja`, `docs-hub-en`, `docs-hub-ja`, `download-en`, `download-ja`, `examples-en`, `examples-ja`, `faq-en`, `faq-ja`, `getting-started-en`, `getting-started-ja`, `glossary-en`, `glossary-ja`, `install-en`, `install-ja`, `issue-templates-en`, `issue-templates-ja`, `pr-template-en`, `pr-template-ja`, `privacy-en`, `privacy-ja`, `quickstart-en`, `quickstart-ja`, `recipes-en`, `recipes-ja`, `reference-catalog-feed-en`, `reference-catalog-feed-ja`, `release-notes-en`, `release-notes-ja`, `repository-readme-en`, `repository-readme-ja`, `security-en`, `security-ja`, `support-en`, `support-ja`, `terms-en`, `terms-ja`, `troubleshooting-en`, `troubleshooting-ja`, `upgrade-uninstall-en`, `upgrade-uninstall-ja`, `use-cases-en`, `use-cases-ja`, `verify-en`, `verify-ja`, `versioning-en`, `versioning-ja`, `website-copy-en`, `website-copy-ja`

## 置換手順（Phase B プレースホルダ解消後に実行）
1. `clean-docs-68-final-reconciled-manifest.json` の `placeholders` に記載された全30トークンについて、`{"{{SITE_BASE_URL}}": "...", ...}` 形式の解決済み値JSONを作成する（3組の `co_resolution_groups` は必ず同一値を設定）。
2. まず事前検証モード（書き込みなし）を実行し、未確定 `null` や形式不備がないことを確認する。
   ```bash
   python3 docs/clean-docs-final-reconciled-68-direct-input-v1/apply_reconciled_68_docs.py \
     --values /path/to/resolved-placeholders.json --check-only
   ```
3. オーナー承認済みの出力先ディレクトリ（`build` / `catalog` 各ローカル作業コピー）を指定して84配置先を生成する。
   ```bash
   python3 docs/clean-docs-final-reconciled-68-direct-input-v1/apply_reconciled_68_docs.py \
     --values /path/to/resolved-placeholders.json \
     --build-out /path/to/clean-build-checkout \
     --catalog-out /path/to/clean-catalog-checkout
   ```

## 置換後の検証方法
1. **残存プレースホルダ0件確認**: `apply_reconciled_68_docs.py` が全84出力ファイルに対し `\{\{[A-Z0-9_]+\}\}` が0件であることを自動検証する（1件でも残存すれば非0終了）。
2. **ファイル数・配置先一致確認**: `build` 側 24ファイル、`catalog` 側 60ファイル（計84配置先）が欠落・重複なく生成されていることを確認する。
3. **公開可能情報・リンク整合確認**: 内部候補リポ名・staging PR番号・内部開発パスが0件であること、およびEN/JA対訳リンク・相互リンクが公開URLと一致することを確認する。
