# 公開ドキュメント clean 本適用 68文書 最終照合直接入力パック（`0/68 → 68/68` 適用可能直接入力）

## 目的と分子への影響
- **clean本適用 適用可能直接入力**: **`68/68` 文書分完了**（第1〜12回ドラフトPR `#1396`〜`#1411` および正本マニフェスト v11 `#1395` を最終照合・統合）
- **clean本適用実数・現行公開ページ**: **`0/68` のまま維持**（Phase B プレースホルダ解消およびオーナー承認後の本適用まで変更なし）
- **重複非作成方針**: 既存12バッチPRに収録済みの清書済み70ファイルを個別 `.md` として再複製せず、機械可読な単一最終マニフェスト（`clean-docs-68-final-reconciled-manifest.json`）・オフライン即適用清書本文バンドル（`clean-docs-68-polished-content-bundle.json`）・決定的置換適用スクリプト（`apply_reconciled_68_docs.py`）・全30種プレースホルダ解消ガイド（`PLACEHOLDER-RESOLUTION-GUIDE.md`）へ統合した。

## 最終照合サマリー（68文書・70ファイル・84配置先）
| 項目 | 数値 | 内訳・備考 |
|---|---:|---|
| 対象テーマ数 | 34 | `theme_index` 1〜34（正本マニフェスト v11 `#1395` 準拠、自由テーマ追加なし） |
| 論理文書数 | 68 | 34テーマ × EN/JA（全34テーマでEN/JA対・行数・プレースホルダ集合一致） |
| 清書済みMarkdownファイル数 | 70 | `theme_index` 11 `issue-templates` のみEN/JA各2ファイル（`bug_report` + `feature_request`） |
| ユニーク配置先スロット数 | 84 | `pgextwin/build-clean-candidate` 24件（専用10＋共通14）＋ `pgextwin/catalog-clean-candidate` 60件（専用46＋共通14）、パス重複0件 |
| 未確定プレースホルダ種別 | 30 | 全30種ともMarkdownでは `{{...}}`、JSONでは `null` 維持（捏造0件） |
| 内部情報・私的マスタ混入 | 0 | 候補リポ名・staging PR番号・内部開発パス・私的マスタの混入なし |

## 68文書（34テーマ × EN/JA）最終照合一覧
| # | theme_id | 出典バッチPR | 対象スコープ | EN適用先パス | JA適用先パス | 元ドラフト |
|---:|---|---|---|---|---|---|
| 1 | `repository-readme` | #1396 | `build-clean-candidate` | `README.md` | `README_ja.md` | #1312 |
| 2 | `release-notes` | #1396 | `build-clean-candidate` | `docs/releases/release-notes-en.md` | `docs/releases/release-notes-ja.md` | #1312 |
| 3 | `contributing` | #1396 | `build-clean-candidate` | `CONTRIBUTING.md` | `CONTRIBUTING_ja.md` | #1317 |
| 4 | `website-copy` | #1398 | `catalog-clean-candidate` | `docs/website/website-copy-en.md` | `docs/website/website-copy-ja.md` | #1312 |
| 5 | `security` | #1398 | `build-clean-candidate` | `SECURITY.md` | `SECURITY_ja.md` | #1317 |
| 6 | `support` | #1398 | `build-clean-candidate` | `SUPPORT.md` | `SUPPORT_ja.md` | #1317 |
| 7 | `install` | #1399 | `catalog-clean-candidate` | `site/en/docs/install.md` | `site/ja/docs/install.md` | #1319 |
| 8 | `faq` | #1399 | `catalog-clean-candidate` | `site/en/docs/faq.md` | `site/ja/docs/faq.md` | #1319 |
| 9 | `troubleshooting` | #1399 | `catalog-clean-candidate` | `site/en/docs/troubleshooting.md` | `site/ja/docs/troubleshooting.md` | #1319 |
| 10 | `code-of-conduct` | #1400 | `shared-2repo` | `CODE_OF_CONDUCT.md` | `CODE_OF_CONDUCT_ja.md` | #1321 |
| 11 | `issue-templates` | #1400 | `shared-2repo` | `.github/ISSUE_TEMPLATE/bug_report_en.md`, `.github/ISSUE_TEMPLATE/feature_request_en.md` | `.github/ISSUE_TEMPLATE/bug_report_ja.md`, `.github/ISSUE_TEMPLATE/feature_request_ja.md` | #1321 |
| 12 | `pr-template` | #1400 | `shared-2repo` | `.github/PULL_REQUEST_TEMPLATE.md` | `.github/PULL_REQUEST_TEMPLATE_ja.md` | #1321 |
| 13 | `privacy` | #1402 | `catalog-clean-candidate` | `site/en/docs/privacy.md` | `site/ja/docs/privacy.md` | #1322 |
| 14 | `terms` | #1402 | `catalog-clean-candidate` | `site/en/docs/terms.md` | `site/ja/docs/terms.md` | #1322 |
| 15 | `accessibility` | #1402 | `catalog-clean-candidate` | `site/en/docs/accessibility.md` | `site/ja/docs/accessibility.md` | #1322 |
| 16 | `changelog` | #1403 | `shared-2repo` | `CHANGELOG.md` | `CHANGELOG_ja.md` | #1324 |
| 17 | `versioning` | #1403 | `shared-2repo` | `docs/VERSIONING.md` | `docs/VERSIONING_ja.md` | #1324 |
| 18 | `deprecation` | #1403 | `shared-2repo` | `docs/DEPRECATION.md` | `docs/DEPRECATION_ja.md` | #1324 |
| 19 | `download` | #1405 | `catalog-clean-candidate` | `site/en/docs/download.md` | `site/ja/docs/download.md` | #1326 |
| 20 | `verify` | #1405 | `catalog-clean-candidate` | `site/en/docs/verify.md` | `site/ja/docs/verify.md` | #1326 |
| 21 | `upgrade-uninstall` | #1405 | `catalog-clean-candidate` | `site/en/docs/upgrade-uninstall.md` | `site/ja/docs/upgrade-uninstall.md` | #1326 |
| 22 | `getting-started` | #1406 | `catalog-clean-candidate` | `site/en/docs/getting-started.md` | `site/ja/docs/getting-started.md` | #1327 |
| 23 | `quickstart` | #1406 | `catalog-clean-candidate` | `site/en/docs/quickstart.md` | `site/ja/docs/quickstart.md` | #1327 |
| 24 | `cli-quick-reference` | #1406 | `catalog-clean-candidate` | `site/en/docs/cli-quick-reference.md` | `site/ja/docs/cli-quick-reference.md` | #1327 |
| 25 | `concepts` | #1408 | `catalog-clean-candidate` | `site/en/docs/concepts.md` | `site/ja/docs/concepts.md` | #1328 |
| 26 | `architecture-overview` | #1408 | `catalog-clean-candidate` | `site/en/docs/architecture-overview.md` | `site/ja/docs/architecture-overview.md` | #1328 |
| 27 | `glossary` | #1408 | `catalog-clean-candidate` | `site/en/docs/glossary.md` | `site/ja/docs/glossary.md` | #1328 |
| 28 | `use-cases` | #1409 | `catalog-clean-candidate` | `site/en/docs/use-cases.md` | `site/ja/docs/use-cases.md` | #1329 |
| 29 | `examples` | #1409 | `catalog-clean-candidate` | `site/en/docs/examples.md` | `site/ja/docs/examples.md` | #1329 |
| 30 | `recipes` | #1409 | `catalog-clean-candidate` | `site/en/docs/recipes.md` | `site/ja/docs/recipes.md` | #1329 |
| 31 | `reference-catalog-feed` | #1410 | `catalog-clean-candidate` | `site/en/docs/reference-catalog-feed.md` | `site/ja/docs/reference-catalog-feed.md` | #1331 |
| 32 | `api-json-automation` | #1410 | `catalog-clean-candidate` | `site/en/docs/api-json-automation.md` | `site/ja/docs/api-json-automation.md` | #1331 |
| 33 | `cli-reference` | #1410 | `catalog-clean-candidate` | `site/en/docs/cli-reference.md` | `site/ja/docs/cli-reference.md` | #1331 |
| 34 | `docs-hub` | #1411 | `catalog-clean-candidate` | `site/en/docs/index.md` | `site/ja/docs/index.md` | #1374 |

## 未確定・オーナー確認待ち事項
1. **全30種プレースホルダの確定（Phase B）**: 詳細は `PLACEHOLDER-RESOLUTION-GUIDE.md` を参照。すべての値が確定するまで `apply_reconciled_68_docs.py` はフェイルセーフで適用を停止する。
2. **同義プレースホルダ3組の連動確定**: 既存12バッチPRの本文を改変せずに統合したため、以下の3組は同一の確定値を同時投入するルールをマニフェスト `co_resolution_groups` に定義済み。
   - CLIバージョン: `{{CLI_RELEASE_VERSION}}`（24ファイル）＋ `{{CLI_VERSION}}`（4ファイル）
   - リリースタグ: `{{CLI_RELEASE_TAG}}`（12ファイル）＋ `{{RELEASE_TAG}}`（4ファイル）
   - CLIバイナリURL: `{{CLI_EXE_URL}}`（6ファイル）＋ `{{CLI_RELEASE_DOWNLOAD_URL}}`（6ファイル）
3. **GA計測ID（`{{GA_ID}}`）の採否**: 公開サイトでGoogle Analyticsを使用しない場合は、プライバシー文書（EN/JA）の該当箇所を削除・無効化するオーナー判断が必要。
4. **cleanリポ本適用・公開・署名・マージ**: すべてオーナー承認後の別フェーズで実施。本PRは staging での直接入力整備のみ。

## 収録ファイル（6ファイル・新規追加のみ）
1. `README.md`: 全体サマリー・68文書照合一覧・未確定事項
2. `PLACEHOLDER-RESOLUTION-GUIDE.md`: 全30種プレースホルダ一覧・確定担当・置換手順・置換後検証手順
3. `clean-docs-68-final-reconciled-manifest.json`: 34テーマ・68論理文書・70ファイル・84ユニーク配置先・30プレースホルダの最終照合マニフェスト
4. `clean-docs-68-polished-content-bundle.json`: 清書済み70ファイル（EN/JA）のSHA-256検証済み本文バンドル
5. `apply_reconciled_68_docs.py`: プレースホルダ解決JSONを用いた84配置先への決定的適用・検証スクリプト
6. `test_clean_docs_final_reconciled_68.py`: オフライン検証テスト（8件）

## オフライン検証コマンド
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-final-reconciled-68-direct-input-v1/test_clean_docs_final_reconciled_68.py
```
