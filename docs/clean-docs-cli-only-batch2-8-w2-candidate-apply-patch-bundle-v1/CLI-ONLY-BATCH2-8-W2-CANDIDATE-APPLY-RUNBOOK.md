# 公開ドキュメント `cli_1_0_release`単独28文書 第2バッチ8文書（8書込枠）W2候補適用パッチ束 Runbook

- **基準PR**: `#1442`（`ae53b7a5f51d`）・`#1462`（`b5bd45224960`）・`#1466`（`ad0d6966cb4d`）・`#1470`・`#1478`・`#1480`
- **進捗分子**:
  - `cli_1_0_release`単独 第2バッチ8文書 パッチ直接入力: **`0/8 → 8/8`文書（`8/8`書込枠）ready**（単独28文書累計 **`8/28 → 16/28`文書**）
  - 候補適用パッチ直接入力累計（`#1470` + `#1478` + `#1480` + 本束）: **`28/68 → 36/68`文書（`42/84 → 50/84`書込枠）ready**
  - clean本適用 **`0/68`文書維持** ／ ready実測 **`14/68`文書維持**

## 対象パッチ・8文書 / 8書込枠内訳（全件 `catalog-clean-candidate` `create` / Preimage `ABSENT` 0B）
- **対象4テーマ × EN/JA**: `cli-quick-reference`, `download`, `getting-started`, `quickstart`
- **パッチ**: `patches/catalog-clean-candidate-cli-only-b2-8-slots.patch`（28,993B、基準 `main` HEAD `b78fbc6174011f611ddfffd77baa3bff1e709b8a`）
- **配置一覧**:
  - `site/{en,ja}/docs/cli-quick-reference.md`（`{{CLI_RELEASE_VERSION}}`）
  - `site/{en,ja}/docs/download.md`（`{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}`）
  - `site/{en,ja}/docs/getting-started.md`（`{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}`）
  - `site/{en,ja}/docs/quickstart.md`（`{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}`）

## CLI実値 `null` トークン維持・切り戻し手順
- **本束内保持CLIトークン（`null` / `UNINJECTED_NULL` 維持、捏造禁止）**: `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}`
- **切り戻し**: `git -C "$CATALOG_REPO" apply -R /path/to/patches/catalog-clean-candidate-cli-only-b2-8-slots.patch`
