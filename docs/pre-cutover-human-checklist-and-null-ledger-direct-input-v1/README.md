# 切替前点検 人間向け統合チェックリスト ＋ `null` トークン台帳 直接入力束

## 概要

既存ドラフトPR群（`#1444`, `#1459`, `#1464`, `#1469`, `#1472`, `#1477`）の機械的直接入力・read-only実測レシートを作り直さずに参照統合し、**人間が最終判断を行うための日本語統合チェックリスト（5内訳）** と **未確定 `null` トークン台帳（文書18種＋管理者read-only実測待ち5項目）** を1つにまとめた直接入力束です。

- **分子の進捗**:
  - 切替前点検 人間向け統合チェックリスト＋`null`台帳 直接入力: **`0/1 → 1/1` 件**（機械直接入力 `#1444`〜`#1477` と合わせ切替前点検の直接入力が人間向け統合分まで含めて `1/1` に完結）
  - 実点検: **`0/1` 維持**（候補完成後のため未実施）
  - clean本適用: **`0/68` 文書維持**／Phase B実切替: **`0/2` 維持**

## 収録ファイル

- `PRE-CUTOVER-HUMAN-INTEGRATED-CHECKLIST.md` — 人間向け日本語統合チェックリスト（5内訳：既存実測・直前確認・合否基準・証跡・中止/切り戻し判断＋`null`台帳表）
- `pre-cutover-human-checklist-and-null-ledger-manifest.json` — 5内訳・18種文書`null`トークン台帳・5項目管理者未確定枠・placeholder12種決定反映・ガバナンス状態の構造化JSON
- `verify_pre_cutover_human_checklist.py` — オフライン検証スクリプト
- `test_pre_cutover_human_checklist.py` — オフライン単体試験（6ケース）
- `README.md` — 本書

## 実行検証

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_pre_cutover_human_checklist.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_pre_cutover_human_checklist.py
```
