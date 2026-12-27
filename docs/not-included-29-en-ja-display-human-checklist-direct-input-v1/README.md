# Non-Included 29 Items — Human-Executable EN/JA Display Verification Checklist (Direct-Input Bundle v1)

既存の非収録21件候補反映パッチ束（`#1500`）および切替適用ドラフト（`#1433`）・`#1468`・`#1474` を基準に、非収録全29件（既表示8件＋新規21件）の EN/JA 表示確認を人間がそのまま実行・照合できる **EN/JA 対訳チェックリスト文案** の直接入力束です。

## 分子の進捗

- **非収録 EN/JA 表示確認チェックリスト直接入力**: `0/1 → 1/1` 件 ready（EN/JA 6確認群・29 ID 完全照合、重複 `0`・欠落 `0`）
- **非収録 実表示**: `8/29` 件を維持
- **非収録 実ページ切替**: `0/21` 件を維持

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/not-included-29-en-ja-display-human-checklist-direct-input-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-29-en-ja-display-human-checklist-direct-input-v1/verify_not_included_29_human_checklist.py
```
