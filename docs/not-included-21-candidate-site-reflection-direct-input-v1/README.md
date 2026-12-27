# 非収録未表示21件 候補サイト反映 直接入力束（v1）

- **進捗分子**: 非収録候補反映 直接入力 **`0/21 → 21/21`件 ready**（実表示 `8/29` 維持）
- **収録ファイル**:
  - `candidate-site-reflection-21-direct-input-manifest.json`: 21件×4面（84ペア）・5 preimage・反映手順・EN/JA表示確認基準・切り戻し
  - `verify_non_included_21_candidate_site_reflection.py`: 候補サイト反映後のオフライン機械検証スクリプト
  - `CANDIDATE-SITE-REFLECTION-21-RUNBOOK.md`: 日本語運用ランブック
  - `test_non_included_21_candidate_site_reflection.py`: オフライン機械試験

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-21-candidate-site-reflection-direct-input-v1/test_non_included_21_candidate_site_reflection.py
```
