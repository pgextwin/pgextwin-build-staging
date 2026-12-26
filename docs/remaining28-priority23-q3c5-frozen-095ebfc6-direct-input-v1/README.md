# Remaining 28 Formal-Combination Slots (23 Priority Non-NOTICE + 5 Q3C) Frozen 095ebfc6 Ready Direct Input (268/296 -> 296/296 Ready; Formal 0/296 Maintained)

**Draft only · no dispatch · no formal catalog inclusion · no publication · no signing · no merge · no upstream sending · no `#930` NOTICE-bound ready batch restart (`formalBindingCount = 0`).**

## Why Priority 3 Was Executed

1. **Priority 1 (`5/6 -> 6/6` true-blocker technical closure):** Blocked on `HOLD-OWN-01` (actual owner decision in `#844`/`#1069`), already recorded in `#1066`.
2. **Priority 2 (`NOTICE` SPDX / final-closure remaining `77/83`):** Read-only check confirmed `total_count = 18` runs on `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`n = 0` new real ZIPs/receipts beyond `#1070`/`#1072`).
3. **Priority 3 (Final 28 remaining uncovered formal-combination slots):** Across the 296-slot frozen `095ebfc6` plan, `83` NOTICE slots (`#1068`), `5` `plpgsql_check` slots (`#1075`), and `180` ordinary non-NOTICE slots (`#1076`) already had public per-slot frozen-`095ebfc6` direct-input records (`268/296`). This pack supplies the exact remaining **28** slots (**23** priority non-NOTICE + **5** Q3C), directly verified against frozen `095ebfc6` `effective-recipes.json` (`a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`), `slot-plan.json` (`bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa`), and `single-slot-final.yml` (`15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`).

## Numerator Enabled

- **Public per-slot frozen-`095ebfc6` ready direct input across 296 formal-combination slots:** **268/296 -> 296/296 (+28)** (`0/28 -> 28/28` for this final batch: `23` priority non-NOTICE + `5` Q3C).
- **Ordinals of formal combination `0/296` enabled:** `2, 4, 8, 9, 10, 15, 16, 17, 18, 19, 20, 21, 22, 23, 37, 38, 39, 40, 41, 42, 43, 44, 45, 290, 291, 292, 293, 294`.
- **Formal completion NOT claimed:** `formalBindingCount = 0`. Fresh per-slot operator approvals, live/SDK preflights, private envelopes, bridge provider receipts, Policy A approval (`timeseries`), and reviewed Q3C control lock / corresponding source ZIP remain required at and after dispatch.

## Slot Roster (28 Slots)

| Ordinal (296) | Slot | PG Version | Class | Mode | Frozen `095ebfc6` Recipe SHA-256 |
| ---: | --- | --- | --- | --- | --- |
| 2 | `rum|16` | `16.16` | `priority_build_compare_11` | `build_compare` | `a560fecf8e4ea46f...` |
| 4 | `rum|19` | `19.0` | `priority_build_compare_11` | `build_compare` | `86184f8f99753713...` |
| 8 | `rum|15` | `15.20` | `priority_build_compare_11` | `build_compare` | `b6dfdc0c6e575d2e...` |
| 9 | `rum|17` | `17.12` | `priority_build_compare_11` | `build_compare` | `a3b1f28687f189f7...` |
| 10 | `rum|18` | `18.7` | `priority_build_compare_11` | `build_compare` | `a0a0d969f1f726b5...` |
| 15 | `pg_partman|16` | `16.16` | `priority_build_compare_11` | `build_compare` | `4ab56fd8d909e7f5...` |
| 16 | `pg_partman|15` | `15.20` | `priority_build_compare_11` | `build_compare` | `75954a1d50d48384...` |
| 17 | `pg_partman|17` | `17.12` | `priority_build_compare_11` | `build_compare` | `222c176338aeae61...` |
| 18 | `pg_partman|18` | `18.7` | `priority_build_compare_11` | `build_compare` | `71c633390719985b...` |
| 19 | `pg_partman|19` | `19.0` | `priority_build_compare_11` | `build_compare` | `9e132000c700ce04...` |
| 20 | `pgfr_record|16` | `16.16` | `priority_record_build_4` | `build_compare` | `9d498895969689f1...` |
| 21 | `pgfr_record|15` | `15.20` | `priority_record_build_4` | `build_compare` | `19f031dea54ba616...` |
| 22 | `pgfr_record|17` | `17.12` | `priority_record_build_4` | `build_compare` | `9b5b1d1faac534a1...` |
| 23 | `pgfr_record|18` | `18.7` | `priority_record_build_4` | `build_compare` | `eec8a2a7da75e54a...` |
| 37 | `pg_bigm|15` | `15.20` | `priority_build_compare_11` | `build_compare` | `5a6d8c32ee4362dd...` |
| 38 | `pgfr_analyze|16` | `16.16` | `priority_bridge_witness_8` | `bridge_witness` | `7d365f98c800537e...` |
| 39 | `pgfr_analyze|15` | `15.20` | `priority_bridge_witness_8` | `bridge_witness` | `0ffe42f511286aba...` |
| 40 | `pgfr_analyze|17` | `17.12` | `priority_bridge_witness_8` | `bridge_witness` | `8fc4a55e90a3f0fe...` |
| 41 | `pgfr_analyze|18` | `18.7` | `priority_bridge_witness_8` | `bridge_witness` | `ef5f4002b5777b59...` |
| 42 | `timeseries|16` | `16.16` | `priority_bridge_witness_8` | `bridge_witness` | `59105d3c0e9c32f3...` |
| 43 | `timeseries|15` | `15.20` | `priority_bridge_witness_8` | `bridge_witness` | `6a1cca3fd7ffb0cd...` |
| 44 | `timeseries|17` | `17.12` | `priority_bridge_witness_8` | `bridge_witness` | `48202653f67ad166...` |
| 45 | `timeseries|18` | `18.7` | `priority_bridge_witness_8` | `bridge_witness` | `ade7b93fd7208ec6...` |
| 290 | `q3c|15` | `15.20` | `q3c_5` | `build_compare` | `5c213e59c3cfa33b...` |
| 291 | `q3c|16` | `16.16` | `q3c_5` | `build_compare` | `82c0f1e741a28de3...` |
| 292 | `q3c|17` | `17.12` | `q3c_5` | `build_compare` | `eb93356d5f5dc54c...` |
| 293 | `q3c|18` | `18.7` | `q3c_5` | `build_compare` | `df2e8329a271e86f...` |
| 294 | `q3c|19` | `19.0` | `q3c_5` | `build_compare` | `61bcaaf8509b1626...` |

## Offline Verification

```sh
PYTHONDONTWRITEBYTECODE=1 python3 docs/remaining28-priority23-q3c5-frozen-095ebfc6-direct-input-v1/test_remaining28_frozen_095ebfc6.py
```
