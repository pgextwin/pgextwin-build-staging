# Post-Publication External Verification — Human-Executable Checklist (EN/JA Direct-Input Bundle v1)

既存の公開直後外部検証直接入力（`#1494`）および G1 提示パック差分更新（`#1501`）を基準に、公開直後に人間がそのままチェックボックス形式で実行・記録できる **EN/JA 対訳チェックリスト文案**（3内訳15項目×5必須フィールド完備）を提供する直接入力束です。

## 分子の進捗

- **公開直後外部検証の人間向けチェックリスト文案 直接入力**: `0/1 → 1/1` 件 ready（EN/JA 15項目対訳対応、重複 `0`・欠落 `0`）
- **公開直後外部検証（実実施）**: `0/1` 件を維持
- **正式公開**: `0/1` 件を維持

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/post-public-external-verification-human-checklist-en-ja-direct-input-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/post-public-external-verification-human-checklist-en-ja-direct-input-v1/verify_post_public_external_checklist_en_ja.py
```
