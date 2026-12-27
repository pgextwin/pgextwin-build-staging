# Phase B 切替日 人間向け実行チェックリスト文案（EN/JA）直接入力束（v1）

- **進捗分子**: Phase B 切替日 人間向け実行チェックリスト文案（EN/JA）直接入力 **`0/1 → 1/1`件 ready**（Phase B 実切替 **`0/2` リポ**・G1 実確認 **`0/1`** 維持）
- **基準PR（参照統合・非重複）**: `#1499`（`a03a6acb`、Phase B 実行直前 runbook）、`#1497`（`cd2804ee`）・`#1501`（`383a162d`、G1提示パック）、`#1495`（`edc3ec1e`、切替前点検）、`#1511`（`e1ad8853`、公開68文書チェックリスト）、`#1512`（`0d582e8e`、CLI 1.0 Windows E2Eチェックリスト）
- **既存 `#1499`・`#1496` との非重複根拠**: `#1499` は `#1501`/`#1511`/`#1512` 以前の日本語単独 runbook であり、本PRは切替当日の時系列手順（`PB-1`〜`PB-6`）を EN/JA 対訳の人間向け実行チェックリストとして整備する純増差分です（なお代替候補の告知文案 EN/JA は `#1496` `c4bae761` で完了済み）。
- **未確定 `null` 維持**: 切替当日の実リポ名・実数値ID・実HEAD・切替日・確認者サインオフの **12項目** をすべて `null` 維持（捏造ゼロ）。

## オフライン検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest docs/phase-b-cutover-day-human-execution-checklist-en-ja-direct-input-v1/test_phase_b_cutover_day_human_checklist.py
PYTHONDONTWRITEBYTECODE=1 python3 docs/phase-b-cutover-day-human-execution-checklist-en-ja-direct-input-v1/verify_phase_b_cutover_day_human_checklist.py
```
