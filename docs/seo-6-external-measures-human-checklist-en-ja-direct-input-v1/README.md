# SEO External Measures (6 Channels) — Human-Executable Checklist (EN/JA Direct-Input Bundle v1)

既存の SEO 直接入力パック（`#1419`）を基準に、正式公開および公開直後外部検証完了後に人間がそのまま実行・記録できる **EN/JA 対訳チェックリスト文案**（Search Console・Bing・Analytics/GA4・winget・Scoop・awesome-postgres の6施策×6必須フィールド完備）を提供する直接入力束です。

## 分子の進捗

- **SEO 人間向けチェックリスト ready**: `0/1 → 1/1` 件（EN/JA 6施策対訳一致、重複 `0`・欠落 `0`）
- **実 SEO 施策**: `0/6` 件を維持

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/seo-6-external-measures-human-checklist-en-ja-direct-input-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/seo-6-external-measures-human-checklist-en-ja-direct-input-v1/verify_seo_6_human_checklist_en_ja.py
```
