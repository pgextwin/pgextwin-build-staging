# plpgsql_check 5-Slot Frozen 095ebfc6 Dispatch Ready Direct Input (0/5 -> 5/5 Ready Direct Input; Formal 0/5 Maintained)

**Draft only · no dispatch · no formal catalog inclusion · no publication · no signing · no merge · no upstream sending · no `#930` NOTICE-bound ready batch restart (`formalPlpgsqlCheckCount = 0`, `formalBindingCount = 0`).**

## Why Priority 3 Was Executed

1. **Priority 1 (`5/6 -> 6/6` true-blocker technical closure):** Cannot genuinely advance without fabrication. PR `#1066` already closed technical blockers through `5/6`; the sole remaining 6th blocker (`HOLD-OWN-01`) requires the actual owner decision in `#844` / `#1069`.
2. **Priority 2 (`NOTICE` SPDX / final-closure remaining `77/83`):** Read-only check confirmed `total_count = 18` runs on `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (12 non-NOTICE bridge/witness + 6 NOTICE already covered in `#1070` and `#1072`). `n = 0` new real ZIPs/receipts exist.
3. **Priority 3 (Non-duplicating missing ready direct input toward `plpgsql_check` formal `0/5` / formal combination `0/296`):** PR `#1071` identified that `plpgsql_check` (ordinals `247`–`251`, PG15–19) had `matchingFrozenRecipes = 0` on frozen candidate `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (prior PR `#880` was pinned to stale HEAD `3525b403`, and `#931`–`#934`/`#936` had `expected_commit = null`). This pack directly supplies all **5/5** frozen `095ebfc6` dispatchable ready direct-input records verified against the exact frozen `effective-recipes.json` (`a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`) and `single-slot-final.yml` (`15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`).

## Numerator Enabled

- **`plpgsql_check` frozen-`095ebfc6` ready direct input:** **0/5 -> 5/5 (+5)** toward `plpgsql_check` formal `0/5` (and ordinals `247`–`251` of formal combination `0/296`).
- **Formal completion NOT claimed:** `formalPlpgsqlCheckCount = 0`, `formalBindingCount = 0`. Fresh per-slot operator approvals, live/SDK preflights, private input envelopes, same-output runtime witnesses, and formal `PACKAGE-INFO.json` (`testedVersion`) remain required at and after dispatch.

## Frozen 095ebfc6 Direct-Input Slots (5/5)

| Ordinal (296) | Slot | PG Version | Planned Scope | Frozen `095ebfc6` Recipe SHA-256 | Superseded `3525b403` Recipe SHA-256 | Expected SDK SHA-256 |
| ---: | --- | --- | --- | --- | --- | --- |
| 247 | `plpgsql_check|15` | `15.20` | `build-final-plpgsql-check-pg15-20-private-compare-v1` | `a65badcec9e9c53b...` | `4b02f6935dfb093d...` | `7a46d3448bc08273...` |
| 248 | `plpgsql_check|16` | `16.16` | `build-final-plpgsql-check-pg16-16-private-compare-v1` | `b17812fd6ed2e9b0...` | `1efe272a40dcc4a7...` | `0e826c1a89861d42...` |
| 249 | `plpgsql_check|17` | `17.12` | `build-final-plpgsql-check-pg17-12-private-compare-v1` | `0bcb24dbc079bd9c...` | `42c1f082a1394868...` | `a8cc32b7b87f849f...` |
| 250 | `plpgsql_check|18` | `18.7` | `build-final-plpgsql-check-pg18-7-private-compare-v1` | `c3ecf9befcd5b391...` | `6de8af48d294575f...` | `c9bf7cec5fc3943b...` |
| 251 | `plpgsql_check|19` | `19.0` | `build-final-plpgsql-check-pg19-0-private-compare-v1` | `254de9cd771ee8ac...` | `105b34491a86ca8d...` | `f46b3a4e94a932a3...` |

## Offline Verification

```sh
PYTHONDONTWRITEBYTECODE=1 python3 docs/plpgsql-check-final-5-frozen-095ebfc6-direct-input-v1/test_plpgsql_check_final_5_frozen_095ebfc6.py
```
