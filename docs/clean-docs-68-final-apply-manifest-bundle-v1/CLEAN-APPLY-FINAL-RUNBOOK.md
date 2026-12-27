# 公開ドキュメント68文書 clean本適用 最終manifest・運用ランブック（v1）

- **生成時刻**: `2026-12-27T22:50:37+09:00`
- **進捗分子**: 公開ドキュメント68文書 clean本適用 最終manifest束 **`0/1 → 1/1`件**
- **統合確定状態**: 改訂ドラフト **68/68文書**・書込配置 **84/84配置**・クロスリポ相対リンク調整 **28/28箇所**・残存相対リンク切れ **0箇所**
- **現状維持**: `ready実測 14/68`・`ready見込み 20/68`・`clean本適用 0/68`（実適用・マージ・公開・署名・正式収録・dispatch・リポ操作・上流送信・外部登録・GitHub機能有効化は未実施）

## 1. 84書込配置・適用フェーズ構成（一括切替厳守・段階公開なし）

| フェーズ | 内容 | 文書数 | 書込配置数 |
| --- | --- | ---: | ---: |
| Phase 1 | `ready` 14文書（`#1415`、残存トークン0） | 14 | 16 |
| Phase 2 | 固定値6文書（`#1439` + `#1460` 4配置、残存トークン0・見込みready +6） | 6 | 10 |
| Phase 3 | `cli_1_0_release` 単独28文書（`#1440`/`#1442`/`#1447`/`#1450` + `#1460` 2配置） | 28 | 36 |
| Phase 4 | blocked複数群16文書（`#1451`/`#1453` + `#1460` 2配置） | 16 | 18 |
| Phase 5 | 単一条件不足4文書補完分（`#1456`：`terms`/`troubleshooting` EN/JA） | 4 | 4 |
| **合計** | **`build-clean-candidate` 24配置 / `catalog-clean-candidate` 60配置** | **68** | **84** |

- **適用アクション内訳**: `overwrite` 2配置 / `create` 82配置（各配置の正確な `rollbackCommand` は `final-68-docs-84-slots-clean-apply-manifest.json` に収録）

## 2. 残存 `null` トークン18種と解消条件（全件 `null` 維持・捏造ゼロ）

- **`cli_1_0_release`（7種）**: `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{RELEASE_TAG}}`
- **`signed_feed_v1`（2種）**: `{{PUBLISHED_COMBINATION_COUNT}}`, `{{SIGNED_CATALOG_SHA256}}`
- **`dates_and_policy` 一括切替実行時値（3種）**: `{{RELEASE_DATE}}`, `{{EFFECTIVE_DATE}}`, `{{REVIEW_DATE}}`
- **`contact_emails_and_ga` SEO工程実行時値（1種）**: `{{GA_ID}}`
- **`github_features` Phase B有効化実測値（2種）**: `{{DISCUSSIONS_URL}}`, `{{SECURITY_ADVISORY_URL}}`
- **`phase_b_endpoints` Phase B公開エンドポイント実測値（3種）**: `{{SIGNED_FEED_ENDPOINT_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{EXIT_CODE_SPEC_URL}}`

## 3. 適用前ゲート・事後検証・切り戻し

1. **適用前ゲート**: G1オーナー正式承認確認 → 18種全トークンの実測値充足確認（1種でも `null` なら中止・段階公開禁止）→ `build` / `catalog` HEADおよびpreimage競合なし確認。
2. **事後機械検証**: 84配置すべての未置換 `{...}` 0件、個人メール（`@`/`mailto:`）0件、相対リンク切れ 0件、34/34テーマEN/JA相互リンク成立、`git diff --name-only` 想定外混入0件を確認。
3. **切り戻し**: 一括切替単位で全84配置を原状復帰（`overwrite` は `git checkout -- <path>`、`create` は `git rm -f <path>`、未マージ作業ブランチは破棄）。
