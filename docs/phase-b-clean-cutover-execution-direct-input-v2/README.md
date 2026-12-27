# clean切替 Phase B 実行直接入力パック v2（`0/2 → 2/2` 直接入力完了・実切替 `0/2` 維持）

## 分子への影響
- **Phase B 実行直接入力**: **`0/2 → 2/2` リポ**（旧 `build`/`catalog` および clean候補 `1512723678`/`1512723737` の最新実測・リポ別チェックリスト・切り戻し手順・`#1416` `phase_b_endpoints` 3トークン対応表を整備）
- **Phase B 実切替**: **`0/2` リポのまま維持**（G1オーナー最終確認後にのみ実行。リポ操作・設定変更は未実施）

## 既存PRとの関係（重複非作成・補完範囲）
- **`#1308`（Phase B 2リポ基本コマンドパック）の補完**: `#1308` 以降の `build-clean-candidate` HEAD更新（`f285ef1c` → `7c0402135dfc`）を反映し、Pages・Actions・ブランチ保護・Rulesets・secret/variable名（値なし）・Webhooks・Environments・Org GitHub Apps 10件の最新実測、リポ別チェックリスト＋切り戻し手順、および `#1416` `phase_b_endpoints` 3トークン確定対応表を補完。
- **`#1412`〜`#1416` との非重複**: 公開ドキュメントや非収録21件パックは複製せず、`#1416` の `phase_b_endpoints` 3トークン参照のみを機械照合で連動。

## 収録ファイル（4ファイル・新規追加のみ）
1. `README.md`: 概要・分子影響・テスト実行手順
2. `PHASE-B-REPO-CHECKLISTS-AND-ENDPOINTS.md`: 4リポ実測表・Build/Catalog リポ別チェックリスト・切り戻し手順・`phase_b_endpoints` 確定対応表
3. `phase-b-4repo-live-audit-and-cutover-input.json`: 機械可読な4リポ実測スナップショット・手順・対応表（secret/variable は名前のみ、endpoint値は `null`）
4. `test_phase_b_execution_direct_input.py`: オフライン整合検証テスト（6件）

## オフライン検証テスト
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/phase-b-clean-cutover-execution-direct-input-v2/test_phase_b_execution_direct_input.py
```
