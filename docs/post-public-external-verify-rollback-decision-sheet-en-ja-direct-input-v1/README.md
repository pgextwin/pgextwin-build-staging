# 公開直後外部検証 切り戻し判断シート文案（EN/JA）直接入力束（v1）

- **進捗分子**: 公開直後外部検証の切り戻し判断シート直接入力 **`0/1 → 1/1`件 ready**（実検証 **`0/1`**・Phase B **`0/2`**・上流承認 **`0/79`**・実送信 **`0/79`** 維持）
- **基準・非重複参照PR**: `#1507`（`c2173a5a`、公開直後外部検証チェックリスト）、`#1517`（`387fbee4`、切替日オーナー判断シート）、`#1518`（`e227148f`、上流送信日チェックリスト）、`#1499`（`a03a6acb`、`BR-1..BR-5`/`CR-1..CR-6`）、`#1493`（`5b112a0f`、`git apply -R`）
- **非重複根拠**: `#1507` は検証手順、`#1517` は切替日Go/No-Go判断シート、`#1518` は上流送信日チェックリストであり、**外部検証異常時の切り戻し判断基準（`RB-1`〜`RB-4`）・判断者・手順（`RS-1`〜`RS-5`）・連絡文案（`RC-1`〜`RC-3`）**を EN/JA で揃える純増差分です。
- **未確定 `null` 維持**: 切替日・公開URL 3件・GA4測定ID・不合格項目ID・重大度判定・判断者・検証担当者・最終サインオフの **10項目** をすべて `null` 維持（捏造ゼロ・個人メール非公開）。

## オフライン検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest docs/post-public-external-verify-rollback-decision-sheet-en-ja-direct-input-v1/test_post_public_rollback_decision_sheet.py
PYTHONDONTWRITEBYTECODE=1 python3 docs/post-public-external-verify-rollback-decision-sheet-en-ja-direct-input-v1/verify_post_public_rollback_decision_sheet.py
```
