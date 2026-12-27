# Non-Included 21 Items — `catalog-clean-candidate` Candidate Reflection Patch Bundle (v1)

非収録未表示21件について、既存ドラフト PR `#1433`・`#1468`・`#1474` を参照統合し、`pgextwin/catalog-clean-candidate` へそのまま適用できる EN/JA 4サーフェス向け候補反映パッチ束を収録しています。

## 分子の進捗

- **非収録候補反映パッチ ready**: `0/21 → 21/21` 件（EN/JA 4サーフェス・84反映枠、重複 0・欠落 0）
- **非収録候補反映 直接入力**: `21/21` 件（`#1468` 参照）
- **非収録 EN/JA 表示確認 直接入力**: `1/1` 件（`#1474` 参照）
- **実表示**: `8/29` 件を維持（変更なし）
- **実ページ切替**: `0/21` 件を維持（変更なし）

## 同梱ファイル

- `patches/catalog-clean-candidate-not-included-21-en-ja-4surfaces.patch`: `pgextwin/catalog-clean-candidate`（`b78fbc61`）の 4 サーフェス（`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`）へ 21 件の公開可能な `lastReviewedOn` を反映する統一 git パッチ
- `not-included-21-catalog-clean-candidate-patch-manifest.json`: 21 件の公開フィールド・preimage/postimage SHA-256・バイト数・参照 PR・`null` 維持ルール・ガバナンス台帳
- `verify_not_included_21_catalog_patch.py`: オフライン整合性検証および `preimage` / `postapply` 検証スクリプト
- `NOT-INCLUDED-21-CATALOG-PATCH-RUNBOOK.md`: 適用・検証・中止条件・切り戻し手順書
- `test_not_included_21_catalog_patch.py`: オフライン自動テスト（6 ケース）

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/not-included-21-catalog-clean-candidate-apply-patch-bundle-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-21-catalog-clean-candidate-apply-patch-bundle-v1/verify_not_included_21_catalog_patch.py
```
