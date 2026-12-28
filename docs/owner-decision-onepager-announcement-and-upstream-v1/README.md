# オーナー提示用 承認サマリー入力（公開告知 ＋ 上流連絡 79 件 ＋ 残工程）

オーナーが 1 枚で「公開告知（PR `#1731`）の投稿可否・順序」「上流連絡 79 件（PR `#1728`）の承認選択肢 A–D」「現在の残工程」を判断できる平易な日本語サマリー入力です（オーナー提示サマリー入力 `1/1 件`）。

## 収録ファイル
- `OWNER-DECISION-ONEPAGER.md`: オーナー提示用 1 枚物承認サマリー本文
- `test_owner_decision_onepager.py`: 数値・選択肢 A–D・禁止表現 0・非公開情報混入 0・プレースホルダ 0・URL 実在性を検証する自動テスト

## テスト実行
```bash
python3 -m unittest discover -s docs/owner-decision-onepager-announcement-and-upstream-v1 -p 'test_*.py' -v
```
