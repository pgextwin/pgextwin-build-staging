# 切替日オーナー判断シート文案（EN/JA）直接入力束（v1）

- **進捗分子**: 切替日オーナー判断シート直接入力 **`0/1 → 1/1`件 ready**（G1 実確認 **`0/1`**・Phase B 実切替 **`0/2`**・公開 **`0/1`** 維持）
- **基準PR（非重複・参照統合）**: `#1514`（`c5864ba1`、G1最新証拠差分JSON）、`#1513`（`4d8b0415`、Phase B 切替日チェックリスト `PB-1`〜`PB-6`）、`#1499`（`a03a6acb`）、`#1495`（`edc3ec1e`）、`#1497`（`cd2804ee`）
- **非重複根拠**: `#1514` は機械JSON差分、`#1513` は時系列実行チェックリストであり、切替当日にオーナーが番号付き選択肢（推奨案明記）と判断記録欄で意思決定する EN/JA 判断シート（`OD-1`〜`OD-7`）は未作成の純増差分です。
- **未確定 `null` 維持**: 切替日・判断セッションID・再実測要約2件・管理者5項目要約・選択結果一覧・切り戻し理由・引継ぎ時刻・記録完了時刻・オーナーサインオフの **10項目** をすべて `null` 維持（捏造ゼロ・個人メール非公開）。

## オフライン検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest docs/cutover-day-owner-decision-sheet-en-ja-direct-input-v1/test_cutover_day_owner_decision_sheet.py
PYTHONDONTWRITEBYTECODE=1 python3 docs/cutover-day-owner-decision-sheet-en-ja-direct-input-v1/verify_cutover_day_owner_decision_sheet.py
```
