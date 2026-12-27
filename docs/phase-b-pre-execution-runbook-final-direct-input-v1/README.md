# clean切替 Phase B 実行直前 Runbook（最終版）直接入力束

## 概要

既存 `#1417`（Phase B 実行直接入力パック v2）の基本手順を作り直さず参照統合し、`#1495`（切替前点検・`null`台帳）、`#1497`（G1提示最終更新版）、`#1493`（68文書統合）、`#1494`（公開直後外部検証）、`#1496`（告知文案）および placeholder判断12種決定方針の差分を統合した **オーナー向け Phase B 実行直前 Runbook 最終版** です。

- **分子の変化**:
  - Phase B 実行直前 runbook 直接入力: **`0/1 → 1/1` 件 ready**
  - Phase B 実切替: **`0/2` リポ維持**（未実施）
  - 新しい正式ゲート・分母・条件の追加なし

## 収録ファイル

- `PHASE-B-PRE-EXECUTION-RUNBOOK-FINAL.md` — build系統・catalog系統別の人間向け実行直前 Runbook（再実測・改名/非公開化/Public化順序・Pages/Actions/branch protection/Discussions/Private Vulnerability Reporting 設定確認・失敗時停止条件・切り戻し・実行後 readback）
- `phase-b-pre-execution-runbook-final-manifest.json` — 構造化JSONマニフェスト（`#1417` 差分統合記録・18種文書`null`トークン＋5項目管理者未実測枠・ガバナンス状態）
- `verify_phase_b_pre_execution_runbook.py` — オフライン検証スクリプト
- `test_phase_b_pre_execution_runbook.py` — オフライン単体試験（6ケース）
- `README.md` — 本書

## 実行検証

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_phase_b_pre_execution_runbook.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_phase_b_pre_execution_runbook.py
```
