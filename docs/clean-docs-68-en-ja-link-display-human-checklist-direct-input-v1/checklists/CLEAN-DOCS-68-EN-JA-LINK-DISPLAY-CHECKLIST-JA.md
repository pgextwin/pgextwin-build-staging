# 公開ドキュメント68文書（84配置）EN/JAリンク・表示確認 人間向けチェックリスト（JA）

- **位置づけ**: `#1493` パッチ適用および `#1504` 18種`null`トークン置換後に実施する、全**68文書**（**34テーマ・84配置**）のEN/JA対訳リンク・表示確認向け人間チェックリスト文案（JA版）。
- **基準PR**: `#1455`（`0999480a`）、`#1456`（`890f881e`）、`#1460`（`2cd4c797`）、`#1466`（`ad0d6966`）、`#1493`（`5b112a0f`）、`#1504`（`54f7f9f0`）。
- **進捗分子**: 本チェックリスト直接入力 **`0/1 → 1/1`件 ready**（clean本適用 **`0/68`**・実検証 **`0/1`** 維持）。
- **実行時アンカー（未確定値はすべて `null` 維持）**:
  - 公開 Build リポジトリ: `{{PUBLIC_BUILD_REPO_URL}}`（`null`）
  - 公開 Catalog リポジトリ: `{{PUBLIC_CATALOG_REPO_URL}}`（`null`）
  - 公開 Catalog サイト EN 文書ルート: `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}`（`null`）
  - 公開 Catalog サイト JA 文書ルート: `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}`（`null`）
  - 正式切替日: `{{CUTOVER_RELEASE_DATE}}`（`null`）
  - 適用後 Build コミットSHA: `{{POST_APPLY_BUILD_COMMIT_SHA}}`（`null`）
  - 適用後 Catalog コミットSHA: `{{POST_APPLY_CATALOG_COMMIT_SHA}}`（`null`）
  - 確認者サインオフ: `{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}`（`null`）

## 1. 表示確認対象 3表示面の内訳（84配置＝68文書・34テーマ）

| 表示面 | 対象リポジトリ | 配置数 | EN / JA 内訳 |
| --- | --- | ---: | --- |
| `build_github_markdown` | `pgextwin/build-clean-candidate` -> `{{PUBLIC_BUILD_REPO_URL}}` | 24 | EN 12 / JA 12 |
| `catalog_github_markdown` | `pgextwin/catalog-clean-candidate` -> `{{PUBLIC_CATALOG_REPO_URL}}` | 16 | EN 8 / JA 8 |
| `catalog_website_docs_page` | `pgextwin/catalog-clean-candidate` -> `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}` / `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}` | 44 | EN 22 / JA 22 |
| **合計** | **2リポジトリ** | **84** | **EN 42 / JA 42（68文書・34テーマ）** |

> **クロスリポ相対リンク件数の照合注記**: 初期計画の見積では30箇所と記載されていましたが、`#1460`（`2cd4c797`）および `#1466`（`ad0d6966`）での全件機械実測により、catalog側 `shared-2repo` 8配置における実在箇所は**実測全件 28/28箇所**（未調整残存 0箇所）と確定しています。

## 2. 人間向け表示・リンク確認チェックリスト（`DL-1`〜`DL-7`）

### DL-1: 84配置・68文書・34テーマの網羅確認（重複0・欠落0）
- **確認対象**: 全84配置（build 24配置＋catalog 60配置）、全68文書ID、全34 EN/JAテーマ。
- **手順**: `#1493` の統合マニフェスト（`integrated-68-docs-84-slots-final-direct-input-manifest.json`）および第4節の台帳と実配置ファイルを照合し、重複・欠落がないことを確認する。
- **合格条件**: 84/84配置が所定パスに存在し、68/68文書ID・34/34テーマが完全対応（重複 0・欠落 0）。
- **証跡の残し方**: `#1466` 機械検証ログと、`{{POST_APPLY_BUILD_COMMIT_SHA}}`・`{{POST_APPLY_CATALOG_COMMIT_SHA}}` の `git rev-parse HEAD` 出力を保存する。
- **不合格時の停止条件**: 1配置でも欠落・重複・パス不一致がある場合は公開・マージを即時停止する。

### DL-2: 18種`null`トークン置換完了・個人メール非公開（`mailto:` 0件）確認
- **確認対象**: `#1504` 置換ランナー実行後の全84配置における18種トークン（`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{GA_ID}}`, `{{JSON_SCHEMA_URL}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{REVIEW_DATE}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SIGNED_CATALOG_SHA256}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`）および連絡先表記。
- **手順**: `#1504` 置換後検証を実行し、全84配置に対して `{{`・`}}`・`mailto:` を全件検索する。さらにGitHub／Pages表示上で未置換プレースホルダが残っていないか目視確認する。
- **合格条件**: 全84配置で未置換 `{{...}}` が **0件**、個人メールおよび `mailto:` が **0件**。
- **証跡の残し方**: `#1504` 置換検証レポートと 0件一致の検索ログを保存する。
- **不合格時の停止条件**: 未置換トークンまたは個人メール露出が1件でも検出された場合は公開を即時中止する。

### DL-3: 全34テーマ・84配置のEN/JA対訳相互リンク到達確認
- **確認対象**: 全34テーマ（EN 42配置 <-> JA 42配置）の言語切替相互リンク。
- **手順**: `#1466` 機械検証を実行したうえで、3表示面の代表ページ（build README/SECURITY、catalog CHANGELOG/DEPRECATION、Webサイト `index.md`/`install.md`/`troubleshooting.md`）でEN <-> JAリンクを手動クリック確認する。
- **合格条件**: 84/84配置で同一リポ／サイト内の対訳ファイルへ相互到達し、HTTP 200・リンク切れ 0件・アンカー破損 0件。
- **証跡の残し方**: 機械検証PASSログおよび手動クリック確認記録を `{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}` 付きで保存する。
- **不合格時の停止条件**: 対訳リンクの404・誤遷移・循環リンクが1件でもあれば公開を停止し、修正・再検証する。

### DL-4: クロスリポリンク確認（catalog側 `shared-2repo` 8配置・実測28/28箇所）
- **確認対象**: catalog側 `shared-2repo` 8配置に含まれる、build側参照の絶対URL **実測全件 28/28箇所**（`https://github.com/pgextwin/build/blob/main/...`、初期見積30箇所との差分は `#1460` で実測確定済）。
- **手順**: 下表8ファイル内に未調整のクロスリポ相対リンクが残っていないことを機械確認し、切替後は匿名ブラウザで28箇所が実在buildパスへHTTP 200到達することを確認する。
- **合格条件**: 28/28箇所が匿名アクセスでHTTP 200到達し、未調整のクロスリポ相対リンク残存が **0箇所**。
- **証跡の残し方**: `#1466` クロスリポURL照合ログと匿名確認結果を保存する。
- **不合格時の停止条件**: 28箇所のうち1件でも404または別ブランチ参照となった場合は告知・公開を停止して即時修正する。

| Catalog 配置パス（`shared-2repo`） | 文書ID | 言語 | 実測クロスリポURL数 |
| --- | --- | --- | ---: |
| `CODE_OF_CONDUCT.md` | `code-of-conduct-en` | EN | 1 |
| `CODE_OF_CONDUCT_ja.md` | `code-of-conduct-ja` | JA | 1 |
| `docs/DEPRECATION.md` | `deprecation-en` | EN | 5 |
| `docs/DEPRECATION_ja.md` | `deprecation-ja` | JA | 5 |
| `docs/VERSIONING.md` | `versioning-en` | EN | 4 |
| `docs/VERSIONING_ja.md` | `versioning-ja` | JA | 4 |
| `CHANGELOG.md` | `changelog-en` | EN | 4 |
| `CHANGELOG_ja.md` | `changelog-ja` | JA | 4 |

### DL-5: GitHub Markdown表示面確認（build 24配置＋catalog 16配置＝計40配置）
- **確認対象**: GitHub上で描画される全40配置（`build` 24配置、`catalog` 16配置、`.github/` テンプレート含む）。
- **手順**: 匿名（シークレット）ブラウザで表示し、H1見出し・Markdown表・コードブロック（```` ``` ````）・相対リンク・ポリシー表記が崩れず描画されることを確認する。
- **合格条件**: 40/40配置でH1見出し正常、コードブロック開閉整合、表崩れ・生Markdown露出なし。
- **証跡の残し方**: 匿名ブラウザ目視確認ログ（異常確認時はスクリーンショット）を保存する。
- **不合格時の停止条件**: 主要文書で表崩れ・コードブロック破損・判読不能箇所がある場合は切替を停止する。

### DL-6: カタログWebサイト文書ページ表示確認（`site/{en,ja}/docs/*.md`＝44配置）
- **確認対象**: `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}` および `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}` 配下の全44ページ（EN 22＋JA 22）。
- **手順**: 匿名ブラウザでEN/JAドキュメント一覧および主要ガイドを開き、ナビゲーション・EN/JA切替・見出し・表・内部リンクがPC／モバイル幅で正常描画されることを確認する。
- **合格条件**: 44/44ページがHTTP 200で表示され、ナビゲーション正常・frontmatter生露出なし・内部リンク切れ 0件。
- **証跡の残し方**: `{{CUTOVER_RELEASE_DATE}}` 時点のHTTP 200確認ログとEN/JA描画確認メモを保存する。
- **不合格時の停止条件**: 1ページでも404、サイトビルド破損、日英レイアウト破綻があれば告知を中止する。

### DL-7: 機械検証との突合・不合格時の停止／切り戻し確認
- **確認対象**: `#1466` 機械検証＋`#1504` トークン検証＋人間確認 `DL-1`〜`DL-6` の総合結果。
- **手順**: 機械検証結果と人間目視結果に矛盾がないことを確認し、異常時の原状復帰手順（`#1493` の `git apply -R`、`overwrite` 2配置の `git checkout --`、`create` 82配置の `git rm -f`）が即実行可能であることを確認する。
- **合格条件**: `DL-1`〜`DL-6` が全項目PASS、未解決FAIL 0件、`{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}` 記入完了。
- **証跡の残し方**: サインオフ済みチェックリストと機械検証ログを切替証跡束へ保管する。
- **不合格時の停止条件**: `DL-1`〜`DL-6` で1件でもFAILが出た場合は即時中止し、84配置を一括切り戻しする。

## 3. 本チェックリスト内の未確定 `null` トークン一覧（8件）

| トークン名 | 現在値 | 解消条件 |
| --- | --- | --- |
| `{{PUBLIC_BUILD_REPO_URL}}` | `null` | Phase B 切替後の pgextwin/build 公開URL確定（匿名 HTTP 200）。 |
| `{{PUBLIC_CATALOG_REPO_URL}}` | `null` | Phase B 切替後の pgextwin/catalog 公開URL確定（匿名 HTTP 200）。 |
| `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}` | `null` | Phase B 切替後の GitHub Pages 公開 EN ドキュメントルートURL確定。 |
| `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}` | `null` | Phase B 切替後の GitHub Pages 公開 JA ドキュメントルートURL確定。 |
| `{{CUTOVER_RELEASE_DATE}}` | `null` | Phase B 実行時に確定する正式一括切替日（YYYY-MM-DD）。 |
| `{{POST_APPLY_BUILD_COMMIT_SHA}}` | `null` | #1493 パッチ適用＋#1504 トークン置換完了後の build リポ 40桁コミットSHA。 |
| `{{POST_APPLY_CATALOG_COMMIT_SHA}}` | `null` | #1493 パッチ適用＋#1504 トークン置換完了後の catalog リポ 40桁コミットSHA。 |
| `{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}` | `null` | DL-1〜DL-7 完了時に記録する確認者ハンドルと UTC 完了時刻。 |

## 4. 基準 34テーマ・68文書 EN/JA 台帳（84配置・重複0・欠落0）

| # | テーマID | EN 文書ID | JA 文書ID | 配置数 | 表示面 |
| --- | --- | --- | --- | ---: | --- |
| 01 | `accessibility` | `accessibility-en` | `accessibility-ja` | 2 | catalog_website_docs_page |
| 02 | `api-json-automation` | `api-json-automation-en` | `api-json-automation-ja` | 2 | catalog_website_docs_page |
| 03 | `architecture-overview` | `architecture-overview-en` | `architecture-overview-ja` | 2 | catalog_website_docs_page |
| 04 | `changelog` | `changelog-en` | `changelog-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 05 | `cli-quick-reference` | `cli-quick-reference-en` | `cli-quick-reference-ja` | 2 | catalog_website_docs_page |
| 06 | `cli-reference` | `cli-reference-en` | `cli-reference-ja` | 2 | catalog_website_docs_page |
| 07 | `code-of-conduct` | `code-of-conduct-en` | `code-of-conduct-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 08 | `concepts` | `concepts-en` | `concepts-ja` | 2 | catalog_website_docs_page |
| 09 | `contributing` | `contributing-en` | `contributing-ja` | 2 | build_github_markdown |
| 10 | `deprecation` | `deprecation-en` | `deprecation-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 11 | `docs-hub` | `docs-hub-en` | `docs-hub-ja` | 2 | catalog_website_docs_page |
| 12 | `download` | `download-en` | `download-ja` | 2 | catalog_website_docs_page |
| 13 | `examples` | `examples-en` | `examples-ja` | 2 | catalog_website_docs_page |
| 14 | `faq` | `faq-en` | `faq-ja` | 2 | catalog_website_docs_page |
| 15 | `getting-started` | `getting-started-en` | `getting-started-ja` | 2 | catalog_website_docs_page |
| 16 | `glossary` | `glossary-en` | `glossary-ja` | 2 | catalog_website_docs_page |
| 17 | `install` | `install-en` | `install-ja` | 2 | catalog_website_docs_page |
| 18 | `issue-templates` | `issue-templates-en` | `issue-templates-ja` | 8 | build_github_markdown, catalog_github_markdown |
| 19 | `pr-template` | `pr-template-en` | `pr-template-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 20 | `privacy` | `privacy-en` | `privacy-ja` | 2 | catalog_website_docs_page |
| 21 | `quickstart` | `quickstart-en` | `quickstart-ja` | 2 | catalog_website_docs_page |
| 22 | `recipes` | `recipes-en` | `recipes-ja` | 2 | catalog_website_docs_page |
| 23 | `reference-catalog-feed` | `reference-catalog-feed-en` | `reference-catalog-feed-ja` | 2 | catalog_website_docs_page |
| 24 | `release-notes` | `release-notes-en` | `release-notes-ja` | 2 | build_github_markdown |
| 25 | `repository-readme` | `repository-readme-en` | `repository-readme-ja` | 2 | build_github_markdown |
| 26 | `security` | `security-en` | `security-ja` | 2 | build_github_markdown |
| 27 | `support` | `support-en` | `support-ja` | 2 | build_github_markdown |
| 28 | `terms` | `terms-en` | `terms-ja` | 2 | catalog_website_docs_page |
| 29 | `troubleshooting` | `troubleshooting-en` | `troubleshooting-ja` | 2 | catalog_website_docs_page |
| 30 | `upgrade-uninstall` | `upgrade-uninstall-en` | `upgrade-uninstall-ja` | 2 | catalog_website_docs_page |
| 31 | `use-cases` | `use-cases-en` | `use-cases-ja` | 2 | catalog_website_docs_page |
| 32 | `verify` | `verify-en` | `verify-ja` | 2 | catalog_website_docs_page |
| 33 | `versioning` | `versioning-en` | `versioning-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 34 | `website-copy` | `website-copy-en` | `website-copy-ja` | 2 | catalog_github_markdown |
