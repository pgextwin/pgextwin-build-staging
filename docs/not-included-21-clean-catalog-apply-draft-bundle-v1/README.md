# 非収録 未表示21件 clean catalog 適用ドラフト束

**DRAFT PR ONLY — 切替適用ドラフト `0/21 → 21/21`件完了 / 実表示 `8/29`件維持（マージ・公開化・改名・削除・正式収録・署名・dispatch・上流送信・外部登録なし）。**

## 適用先判定
- **本ドラフトPR配置先**: `pgextwin/pgextwin-build-staging`（`catalog-clean-candidate@0d3ccb8b` が現在 `noindex` 非公開プレビュー骨格であり、`scripts/build_pages.py`・HTML `<table>` テンプレート未配置のため、無理に直接PRせず preimage 照合付き適用ドラフト束として staging へ整備）。
- **最終適用対象**: `pgextwin/catalog-clean-candidate`（`site/data/not-included.json`, `site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`）
- **正本参照**: `#1412`（HEAD `62e276921e963f03b38ce3160e256f737526f454`、重複コピーなし）

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-21-clean-catalog-apply-draft-bundle-v1/test_not_included_21_apply_bundle.py
```
