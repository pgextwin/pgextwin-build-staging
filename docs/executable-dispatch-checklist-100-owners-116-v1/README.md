# 実行可能dispatchチェックリスト直接入力（owner 100/100・全116/116カバー）

PR `#891`（HEAD `f3ef2018018c821933f97bbdd8e301f9bc71654c`）の116件統合パックに対し、Museが1行1実行単位でそのまま `gh workflow run` を実行できる **owner実行単位 100件（`dispatchThisRow=true`、shared 16件を含む計116件全件カバー）** の実行可能チェックリスト直接入力です。

- **分子進捗**: チェックリスト直接入力 `0/116 → 116/116`（`+116件分`、owner実行単位 `0/100 → 100/100`、shared `16`）
- **formal 維持**: formal NOTICE `0/83`・formal bridge `0/28`・formal `plpgsql_check` `0/5`・正式結合 `0/296`
- **親PR参照（本体複製なし）**: `#891` (`f3ef2018018c821933f97bbdd8e301f9bc71654c`), `#888` (`02004f335488172203d457cbbd4b1d224769f537`), `#889` (`6bbe38d7724e5a9697b126990bf377828b95db6a`)

## 実行順序と前提条件

| 実行順 | Phase | owner単位 | カバー件数 (shared) | 前提条件・依存ゲート |
|---|---|---:|---:|---|
| 1..5 | `PHASE_1_PLPGSQL_CHECK_5` | 5 | 5 (0) | live HEAD `3525b403ee04f0a4150b42670fbd0a0f23b75715` 即時実行可（tool wheels approval 5枠） |
| 6..27 | `PHASE_2A_NOTICE_PRIORITY_45` | 22 | 22 (0) | Phase 1後・live HEAD `3525b403ee04f0a4150b42670fbd0a0f23b75715` 即時実行可（curl 5枠・winflex 3枠含む） |
| 28..88 | `PHASE_2B_NOTICE_61` | 61 | 61 (0) | Phase 2A後・live HEAD `3525b403ee04f0a4150b42670fbd0a0f23b75715` 即時実行可（winflex 5枠・meson/ninja 10枠・h3-core 5枠含む） |
| 89..92 | `PHASE_3A_BRIDGE_RECORD` | 4 | 8 (4) | `#847`＋`#850` candidate適用＋producer rollover後 |
| 93..96 | `PHASE_3B_BRIDGE_ANALYZE` | 4 | 12 (8) | `#847`＋`#850` candidate適用＋producer rollover＋同一PGのPhase 3A `pgfr_record` PASS後 |
| 97..100 | `PHASE_3C_BRIDGE_TIMESERIES` | 4 | 8 (4) | `#847`＋`#850` candidate適用＋`pg_cron`/`pg_partman`/`timeseries` producer rollover後 |
| **計** | **6 Phases** | **100** | **116 (16)** | **不足 0 / 重複 0 / 二重dispatchなし** |

## 動的入力の扱い（未捏造）
各行の `localDynamicInputsRequired` には、Museがdispatch直前にローカル生成する動的入力（`live-preflight.json`, `sdk-receipt.json`, `isolation-receipt.json`, 枠別`approval.json`, `curl-receipt.json` 5枠, `winflex-receipt.json` 8枠, externalFetch 15枠, `plpgsql-tool-wheels-receipt.json` 5枠, `producer-rollover-receipt.json` 12枠, パック済み `sdk_preflight` / `private_input_envelope`）について、プレースホルダと生成条件のみを記載しています。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/executable-dispatch-checklist-100-owners-116-v1/test_executable_dispatch_checklist.py
```
