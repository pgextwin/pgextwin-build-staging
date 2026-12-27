# 公開ドキュメント `cli_1_0_release`単独28文書 最終第4バッチ4文書（4書込枠）W2候補適用パッチ束 Runbook

- **基準PR**: `#1450`（`bbdb5f9141f2`）・`#1455`/`#1456`・`#1462`・`#1466`・`#1470`・`#1478`・`#1480`・`#1483`・`#1484`
- **進捗分子**:
  - `cli_1_0_release`単独 最終第4バッチ4文書 パッチ直接入力: **`0/4 → 4/4`文書（`4/4`書込枠）ready**（単独28文書累計 **`24/28 → 28/28`文書完了**）
  - 候補適用パッチ直接入力累計（`#1470` + `#1478` + `#1480` + `#1483` + `#1484` + 本束）: **`44/68 → 48/68`文書（`58/84 → 62/84`書込枠）ready**
  - clean本適用 **`0/68`文書維持** ／ ready実測 **`14/68`文書維持**

## 対象パッチ・4文書 / 4書込枠内訳（全件 `catalog-clean-candidate` `create` / Preimage `ABSENT` 0B）
- **対象2テーマ × EN/JA**: `cli-reference`, `recipes`
- **パッチ**: `patches/catalog-clean-candidate-cli-only-b4-4-slots.patch`（14,649B、基準 `main` HEAD `b78fbc6174011f611ddfffd77baa3bff1e709b8a`、`build-clean-candidate` 対象0枠）
- **配置一覧**:
  - `site/{en,ja}/docs/cli-reference.md`（`{{CLI_RELEASE_VERSION}}`）
  - `site/{en,ja}/docs/recipes.md`（`{{CLI_RELEASE_VERSION}}`）

## CLI実値 `null` トークン維持・切り戻し手順
- **本束内保持CLIトークン（`null` / `UNINJECTED_NULL` 維持、捏造禁止）**: `{{CLI_RELEASE_VERSION}}`
- **切り戻し**: `git -C "$CATALOG_REPO" apply -R /path/to/patches/catalog-clean-candidate-cli-only-b4-4-slots.patch`
