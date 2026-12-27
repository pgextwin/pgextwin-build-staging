# Clean-Apply Ready Bundle: 14 Finalized Public Documents (`14/68` Ready Input, 16 Write-Slots)
# 公開ドキュメント clean 本適用準備完了バンドル：確定済み14文書（適用可能入力 `14/68`・16配置先）

## Summary (EN) / 概要 (JA)
- **Ready-to-apply numerator / 適用可能入力の分子**: **`14/68` documents** (7 themes × EN/JA, **16 unique repo write-slots**; verbatim files with **0 remaining placeholders**). Built directly from `#1414` (`HEAD 1678440a826703d2bd5d0962016d5205454134be`).
- **Excluded blocked documents / 除外した待機文書**: **`54/68` documents** (27 themes × EN/JA) remain blocked by 24 undetermined placeholders and are excluded from `bundles/` (listed only as excluded in `clean-docs-14-apply-manifest.json`).
- **Live status / 実適用状態**: Actual clean-repo application and live public pages remain **`0/68`** unchanged.

## Destination Breakdown (16 Write-Slots) / 適用先別内訳（16配置先）
| Destination / 適用先 | Target Repository | Write-Slots | `overwrite` | `create` | Bundle Directory |
|---|---|---:|---:|---:|---|
| **build** | `pgextwin/build-clean-candidate` | 6 | 2 (`README.md`, `README_ja.md`) | 4 | `bundles/build/` |
| **catalog (repo `.github/`)** | `pgextwin/catalog-clean-candidate` | 2 | 0 | 2 | `bundles/catalog/.github/` |
| **catalog (Website `site/*/docs/`)** | `pgextwin/catalog-clean-candidate` | 8 | 0 | 8 | `bundles/catalog/site/` |
| **Total / 合計** | 2 repositories | **16** | **2** | **14** | `bundles/` |

## Included Write-Slots (16) / 収録配置先一覧（16件）
| # | Bucket | `doc_id` | Destination Path | Action | SHA-256 (prefix) |
|---:|---|---|---|---|---|
| 1 | `build` | `repository-readme-en` | `README.md` | `overwrite` | `0955d1004218` |
| 2 | `build` | `repository-readme-ja` | `README_ja.md` | `overwrite` | `9c0f4d746ded` |
| 3 | `build` | `contributing-en` | `CONTRIBUTING.md` | `create` | `e9f25c3e6548` |
| 4 | `build` | `contributing-ja` | `CONTRIBUTING_ja.md` | `create` | `c07f61c0efca` |
| 5 | `build` | `pr-template-en` | `.github/PULL_REQUEST_TEMPLATE.md` | `create` | `2e48ae8db7be` |
| 6 | `build` | `pr-template-ja` | `.github/PULL_REQUEST_TEMPLATE_ja.md` | `create` | `cf6053c7dbd8` |
| 7 | `catalog_website` | `faq-en` | `site/en/docs/faq.md` | `create` | `0ca16dd0014e` |
| 8 | `catalog_website` | `faq-ja` | `site/ja/docs/faq.md` | `create` | `29cb94107aa1` |
| 9 | `catalog_repo` | `pr-template-en` | `.github/PULL_REQUEST_TEMPLATE.md` | `create` | `2e48ae8db7be` |
| 10 | `catalog_repo` | `pr-template-ja` | `.github/PULL_REQUEST_TEMPLATE_ja.md` | `create` | `cf6053c7dbd8` |
| 11 | `catalog_website` | `verify-en` | `site/en/docs/verify.md` | `create` | `79afddb1ba6a` |
| 12 | `catalog_website` | `verify-ja` | `site/ja/docs/verify.md` | `create` | `4b25cb55bcda` |
| 13 | `catalog_website` | `upgrade-uninstall-en` | `site/en/docs/upgrade-uninstall.md` | `create` | `fde9d9aa870a` |
| 14 | `catalog_website` | `upgrade-uninstall-ja` | `site/ja/docs/upgrade-uninstall.md` | `create` | `54ade79626ab` |
| 15 | `catalog_website` | `concepts-en` | `site/en/docs/concepts.md` | `create` | `553b182b7000` |
| 16 | `catalog_website` | `concepts-ja` | `site/ja/docs/concepts.md` | `create` | `2bf4f6e78fef` |

## Dry-Run Check & Apply Procedure / 事前検証・適用手順
1. **Dry-run / check-only verification (no writes)**:
   ```bash
   python3 docs/clean-docs-14-finalized-apply-bundle-v1/apply_14_finalized_docs.py --check-only
   ```
2. **Apply to approved local clean checkouts (after owner approval)**:
   ```bash
   python3 docs/clean-docs-14-finalized-apply-bundle-v1/apply_14_finalized_docs.py \
     --apply --build-out /path/to/build-checkout --catalog-out /path/to/catalog-checkout
   ```
3. **Run offline verification tests**:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-14-finalized-apply-bundle-v1/test_clean_docs_14_apply_bundle.py
   ```
