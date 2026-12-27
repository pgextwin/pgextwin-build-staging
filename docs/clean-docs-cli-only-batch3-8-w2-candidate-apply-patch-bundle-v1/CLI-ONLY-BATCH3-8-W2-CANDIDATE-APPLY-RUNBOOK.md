# 公開ドキュメント `cli_1_0_release`単独28文書 第3バッチ8文書（8書込枠）W2候補適用パッチ束 Runbook

- **基準PR**: `#1447`（`db506f3a6416`）・`#1455`/`#1456`・`#1462`・`#1466`・`#1470`・`#1478`・`#1480`・`#1483`
- **進捗分子**:
  - `cli_1_0_release`単独 第3バッチ8文書 パッチ直接入力: **`0/8 → 8/8`文書（`8/8`書込枠）ready**（単独28文書累計 **`16/28 → 24/28`文書**）
  - 候補適用パッチ直接入力累計（`#1470` + `#1478` + `#1480` + `#1483` + 本束）: **`36/68 → 44/68`文書（`50/84 → 58/84`書込枠）ready**
  - clean本適用 **`0/68`文書維持** ／ ready実測 **`14/68`文書維持**

## 対象パッチ・8文書 / 8書込枠内訳（全件 `catalog-clean-candidate` `create` / Preimage `ABSENT` 0B）
- **対象4テーマ × EN/JA**: `architecture-overview`, `examples`, `glossary`, `use-cases`
- **パッチ**: `patches/catalog-clean-candidate-cli-only-b3-8-slots.patch`（27,019B、基準 `main` HEAD `b78fbc6174011f611ddfffd77baa3bff1e709b8a`、`build-clean-candidate` 対象0枠）
- **配置一覧**:
  - `site/{en,ja}/docs/architecture-overview.md`（`{{CLI_RELEASE_VERSION}}`）
  - `site/{en,ja}/docs/examples.md`（`{{CLI_RELEASE_VERSION}}`）
  - `site/{en,ja}/docs/glossary.md`（`{{CLI_RELEASE_VERSION}}`）
  - `site/{en,ja}/docs/use-cases.md`（`{{CLI_RELEASE_VERSION}}`）

## CLI実値 `null` トークン維持・切り戻し手順
- **本束内保持CLIトークン（`null` / `UNINJECTED_NULL` 維持、捏造禁止）**: `{{CLI_RELEASE_VERSION}}`
- **切り戻し**: `git -C "$CATALOG_REPO" apply -R /path/to/patches/catalog-clean-candidate-cli-only-b3-8-slots.patch`
