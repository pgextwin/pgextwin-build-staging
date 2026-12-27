# 公開ドキュメント blocked複数群16文書 第1バッチ8文書（8書込枠）W2候補適用パッチ束 Runbook

- **基準PR**: `#1451`（`5754bc4c07cb`）・`#1455`/`#1456`・`#1462`・`#1466`・`#1470`・`#1478`・`#1480`・`#1483`・`#1484`・`#1486`
- **進捗分子**:
  - blocked複数群 第1バッチ8文書 パッチ直接入力: **`0/8 → 8/8`文書（`8/8`書込枠）ready**（複数群16文書累計 **`0/16 → 8/16`文書**）
  - 候補適用パッチ直接入力累計: **`48/68 → 56/68`文書（`62/84 → 70/84`書込枠）ready**
  - clean本適用 **`0/68`文書維持** ／ ready実測 **`14/68`文書維持**

## 対象パッチ・8文書 / 8書込枠内訳（全件 `create` / Preimage `ABSENT` 0B）
- **`pgextwin/build-clean-candidate`（6枠）**: `patches/build-clean-candidate-multi-group-b1-6-slots.patch`（14,763B）
  - `SECURITY.md`, `SECURITY_ja.md`（`{{SECURITY_ADVISORY_URL}}`）
  - `SUPPORT.md`, `SUPPORT_ja.md`（`{{CLI_RELEASE_TAG}}`, `{{DISCUSSIONS_URL}}`）
  - `docs/releases/release-notes-{en,ja}.md`（`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{SIGNED_CATALOG_SHA256}}`）
- **`pgextwin/catalog-clean-candidate`（2枠）**: `patches/catalog-clean-candidate-multi-group-b1-2-slots.patch`（7,272B）
  - `site/{en,ja}/docs/privacy.md`（`{{EFFECTIVE_DATE}}`, `{{GA_ID}}`）

## 切り戻し・`null` 維持
- **切り戻し**:
  ```bash
  git -C "$BUILD_REPO" apply -R /path/to/patches/build-clean-candidate-multi-group-b1-6-slots.patch
  git -C "$CATALOG_REPO" apply -R /path/to/patches/catalog-clean-candidate-multi-group-b1-2-slots.patch
  ```
- **本束内 `null` 維持トークン（11種・すべて `UNINJECTED_NULL` 維持、捏造禁止）**: `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`, `{{GA_ID}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SIGNED_CATALOG_SHA256}}`
