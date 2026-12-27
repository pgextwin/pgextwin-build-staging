# CLI 1.0 Release Notes (EN/JA) Direct-Input Bundle (v1)

`#1503`（CLI 4コマンド help/error 文案）・`#1498`（CLI残実工程直接入力）・`#1441`（CLI機械的実行入力）を基準とし、実契約のみに基づいて起草した **pgextwin CLI 1.0 GitHub Release Notes 文案（EN/JA）** の直接入力束です。

## 分子の進捗

- **CLI 1.0 Release Notes 文案 直接入力**: `0/1 → 1/1` 件 ready（EN/JA 完備、重複 0・欠落 0）
- **CLI 1.0・署名フィード候補完成**: `0/1` 件を維持
- **clean 本適用**: `0/68` 文書を維持

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/cli-v1-release-notes-en-ja-direct-input-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/cli-v1-release-notes-en-ja-direct-input-v1/verify_cli_v1_release_notes.py
```
