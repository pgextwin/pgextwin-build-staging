# 公開ドキュメント残り4文書（4書込枠）W2候補適用パッチ直接入力束

## 概要

公開ドキュメント全68文書（84書込枠）の最終残り4文書（`dates_and_policy`単独 `terms` EN/JA および `github_features`単独 `troubleshooting` EN/JA、計 **4書込枠**）について、`pgextwin/catalog-clean-candidate` へ即 `git apply --check` できる W2 候補適用パッチ束をまとめた直接入力パッケージです。

- **対象4文書・4書込枠**（すべて `pgextwin/catalog-clean-candidate` / `create` / preimage `ABSENT` 0B）:
  - `#81 terms-en`: `site/en/docs/terms.md`（`dates_and_policy`単独、残存 `null`: `{{EFFECTIVE_DATE}}`）
  - `#82 troubleshooting-en`: `site/en/docs/troubleshooting.md`（`github_features`単独、残存 `null`: `{{DISCUSSIONS_URL}}`）
  - `#83 terms-ja`: `site/ja/docs/terms.md`（`dates_and_policy`単独、残存 `null`: `{{EFFECTIVE_DATE}}`）
  - `#84 troubleshooting-ja`: `site/ja/docs/troubleshooting.md`（`github_features`単独、残存 `null`: `{{DISCUSSIONS_URL}}`）
- **非重複補足**:
  - `deprecation` EN/JA（`dates_and_policy`）は先行パッチ束 `#1478`（固定値6文書・10書込枠）に収録済みのため本束から除外しています。
  - `pgextwin/build-clean-candidate` の全書込枠は先行パッチ束で完了済みのため、本束の `build-clean-candidate` 対象は **0書込枠** です。
- **進捗分子**:
  - 候補適用パッチ直接入力: **`64/68 → 68/68` 文書（全68文書完了）**
  - 書込枠累計: **`80/84 → 84/84` 書込枠（全84枠完了）**
  - clean本適用: **`0/68` 文書維持**
  - ready実測: **`14/68` 文書維持**
- **基準PR**: `#1432` / `#1434` / `#1456` / `#1462` / `#1466`（先行パッチ束 `#1470`, `#1478`, `#1480`, `#1483`, `#1484`, `#1486`, `#1487`, `#1489` および dot 担当PRと非重複）

## 収録ファイル

- `patches/catalog-clean-candidate-remaining-4-slots.patch` — `catalog-clean-candidate` 向け4書込枠（15,127 bytes）
- `remaining-4-w2-candidate-apply-patch-manifest.json` — 配置一覧、preimage/postimage（SHA-256・bytes）、placeholder判断12種決定反映記録、`null` トークン台帳、ガバナンス状態
- `verify_remaining_4_patch.py` — オフライン検証スクリプト（`--self-test-apply-in-temp` 対応）
- `REMAINING-4-W2-CANDIDATE-APPLY-RUNBOOK.md` — 事前点検・適用・検証・切り戻し手順
- `test_remaining_4_patch.py` — オフライン単体試験（6ケース）
- `README.md` — 本書

## 維持されている `null` トークン（本バッチ2種／全68文書台帳18種）

本バッチ対象2種（すべて `UNINJECTED_NULL` / 捏造なし）:
`{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`

## 実行検証

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_remaining_4_patch.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_remaining_4_patch.py --self-test-apply-in-temp
```
