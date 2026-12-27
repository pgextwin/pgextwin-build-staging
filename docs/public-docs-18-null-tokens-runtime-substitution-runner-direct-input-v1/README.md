# Public Docs 18 Null-Tokens Runtime Substitution & Verification Runner (Direct-Input Bundle v1)

`ready20文書`（`#1470` ready14 + `#1478` 固定値6 + `#1493` 68文書統合）との重複を回避し、未着手・非重複の **公開ドキュメント残り48文書（58書込枠）向け 18種 `null` トークン実行時一括置換＆検証ランナー直接入力束**（`0/1 → 1/1` 件 ready）を提供します。

## 分子の進捗

- **公開ドキュメント 18種 `null` トークン実行時置換ランナー直接入力**: `0/1 → 1/1` 件 ready
- **公開ドキュメント `ready20` パッチ直接入力**: `20/68` 文書（既存 `#1470` 14 + `#1478` 6 参照、重複作成なし）
- **clean 本適用**: `0/68` 文書を維持

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/public-docs-18-null-tokens-runtime-substitution-runner-direct-input-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/public-docs-18-null-tokens-runtime-substitution-runner-direct-input-v1/substitute_18_null_tokens.py --verify-manifest
```
