# 公開ドキュメント `cli_1_0_release`単独28文書 第1バッチ8文書（16書込枠）W2候補適用パッチ束 Runbook

- **基準PR**: `#1440`（`a93dca01ba08`）・`#1460`（`2cd4c79728e9` — catalog側 `docs/VERSIONING{,_ja}.md` 2配置のクロスリポリンク調整済み最新版を採用）・`#1462`（`b5bd45224960`）・`#1466`（`ad0d6966cb4d`）・`#1470`（`574b0f336757`）・`#1478`（`0eea27d40049`）
- **進捗分子**:
  - `cli_1_0_release`単独 第1バッチ8文書 パッチ直接入力: **`0/8 → 8/8`文書（`16/16`書込枠）ready**
  - 候補適用パッチ直接入力累計（`#1470` + `#1478` + 本束）: **`28/68`文書（`42/84`書込枠）ready**
  - clean本適用実績: **`0/68`文書維持** ／ ready実測 **`14/68`**・見込み **`20/68`** 維持（水増しなし）

## 1. 対象パッチファイルと基準HEAD

| 対象リポジトリ | 基準 `main` HEAD（read-only確認済） | 配置数 | 内訳 | パッチファイル | bytes |
| --- | --- | ---: | --- | --- | ---: |
| `pgextwin/build-clean-candidate` | `7c0402135dfc4930f88bd1c49566ca4c1f482d02` | 6 | create 6 / overwrite 0 | `patches/build-clean-candidate-cli-only-b1-6-slots.patch` | 12,523 |
| `pgextwin/catalog-clean-candidate` | `b78fbc6174011f611ddfffd77baa3bff1e709b8a` | 10 | create 10 / overwrite 0 | `patches/catalog-clean-candidate-cli-only-b1-10-slots.patch` | 24,666 |

## 2. 8文書・16書込枠内訳（全件 `create` / Preimage `ABSENT` 0B）

- **対象4テーマ × EN/JA**: `website-copy`, `install`, `issue-templates`, `versioning`
- **`pgextwin/build-clean-candidate`（6配置）**:
  - `.github/ISSUE_TEMPLATE/bug_report_en.md`（`{{CLI_RELEASE_TAG}}`）
  - `.github/ISSUE_TEMPLATE/bug_report_ja.md`（`{{CLI_RELEASE_TAG}}`）
  - `.github/ISSUE_TEMPLATE/feature_request_en.md`（トークン0）
  - `.github/ISSUE_TEMPLATE/feature_request_ja.md`（トークン0）
  - `docs/VERSIONING.md`（`{{CLI_VERSION}}`）
  - `docs/VERSIONING_ja.md`（`{{CLI_VERSION}}`）
- **`pgextwin/catalog-clean-candidate`（10配置）**:
  - `.github/ISSUE_TEMPLATE/bug_report_en.md`（`{{CLI_RELEASE_TAG}}`）
  - `.github/ISSUE_TEMPLATE/bug_report_ja.md`（`{{CLI_RELEASE_TAG}}`）
  - `.github/ISSUE_TEMPLATE/feature_request_en.md`（トークン0）
  - `.github/ISSUE_TEMPLATE/feature_request_ja.md`（トークン0）
  - `docs/VERSIONING.md`（`#1460`クロスリポリンク調整済、`{{CLI_VERSION}}`）
  - `docs/VERSIONING_ja.md`（`#1460`クロスリポリンク調整済、`{{CLI_VERSION}}`）
  - `docs/website/website-copy-en.md`（`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`）
  - `docs/website/website-copy-ja.md`（`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`）
  - `site/en/docs/install.md`（`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`）
  - `site/ja/docs/install.md`（`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`）

## 3. CLI実値 `null` トークン維持・切り戻し手順
- **本束内で保持する4種のCLI未確定トークン（全件 `null` / `UNINJECTED_NULL` 維持、捏造禁止）**: `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`
- **切り戻し**:
  ```bash
  git -C "$BUILD_REPO" apply -R /path/to/patches/build-clean-candidate-cli-only-b1-6-slots.patch
  git -C "$CATALOG_REPO" apply -R /path/to/patches/catalog-clean-candidate-cli-only-b1-10-slots.patch
  ```
- **非重複・禁止事項**: dot担当のCLI 1.0/切替前点検作業とは非重複。実適用・マージ・正式収録・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化・SEO/告知前倒しは未実施。
