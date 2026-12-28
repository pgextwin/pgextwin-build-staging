# 上流連絡 ready 24 件 パイロット送信台帳（ready24パイロット送信入力 1/1）

オーナー決定（2026-12-28 20:41 JST）を反映し、**Day 1 パイロット 3 件 → 反応確認 → 問題なければ Day 2 翌日 20 件**の中間案と、**`percona/pg_stat_monitor`（`CONTRIBUTION-14`）1 件の保留（宛先選択未確定）**を明示した実行台帳です（実送信・上流投稿は未実施）。

## 収録ファイル
- `UPSTREAM-READY24-PILOT-PLAN-LEDGER.md`: パイロット 3 件の選定理由、反応確認の観測項目、停止条件、翌日 20 件の送信順序、`pg_stat_monitor` 保留 1 件、PR `#1722` 無改変の最終英文全文
- `upstream-ready24-pilot-plan-ledger.json`: 機械実行用の構造化台帳（`entries` 23 件＋`held_entries` 1 件、全件 `approved: false`, `sent: false`）
- `test_upstream_ready24_pilot_plan_ledger.py`: 3 + 20 + 1 = 24 件整合、最終英文 PR `#1722` 100% 一致、`pg_stat_monitor` 保留明示、禁止主張 0・プレースホルダ 0・対象外漏えい 0 を検証する自動テスト

## テスト実行
```bash
python3 -m unittest discover -s docs/upstream-ready24-pilot-plan-v2 -p 'test_*.py' -v
```
