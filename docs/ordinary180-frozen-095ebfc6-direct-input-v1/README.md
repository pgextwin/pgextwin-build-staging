# Ordinary Non-NOTICE 180-Slot Frozen 095ebfc6 Ready Direct Input (0/180 -> 180/180 Ready; Formal 0/296 Maintained)

**Draft only · no dispatch · no formal catalog inclusion · no publication · no signing · no merge · no upstream sending · no `#930` NOTICE-bound ready batch restart (`formalBindingCount = 0`).**

## Why Priority 3 Was Executed

1. **Priority 1 (`5/6 -> 6/6` true-blocker technical closure):** Blocked on `HOLD-OWN-01` (actual owner decision in `#844`/`#1069`), already recorded in `#1066`.
2. **Priority 2 (`NOTICE` SPDX / final-closure remaining `77/83`):** Read-only check confirmed `total_count = 18` runs on `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`n = 0` new real ZIPs/receipts beyond `#1070`/`#1072`).
3. **Priority 3 (Largest uncovered formal-combination batch):** PR `#1074` left all **180** ordinary non-NOTICE slots (`noRoute = 180`, 0/180 offline frames) without per-slot frozen-`095ebfc6` ready direct-input records, and `#1075` covered `plpgsql_check` (ordinals 247–251). This pack supplies all **180/180** frozen-`095ebfc6` ready direct-input records directly verified against `pgextwin/private-prep` HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`effective-recipes.json` SHA-256 `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`, `slot-plan.json` SHA-256 `bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa`, `single-slot-final.yml` SHA-256 `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`).

## Numerator Enabled

- **Ordinary non-NOTICE 180-slot frozen-`095ebfc6` ready direct input:** **0/180 -> 180/180 (+180)**
- **Ordinals of formal combination `0/296` enabled:** `46-60, 71-80, 91-99, 101-146, 162-202, 218-241, 252-261, 267-289, 295-296` (**180** ordinals across **40** extensions; PG15: 35, PG16: 38, PG17: 37, PG18: 38, PG19: 32).
- **Zero duplication:** Zero overlap with priority-45, NOTICE-83 (`#1068`), `plpgsql_check`-5 (`#1075`), Q3C-5, or `#1074`'s 104 offline frames.
- **Formal completion NOT claimed:** `formalBindingCount = 0`. Fresh per-slot approvals, live/SDK preflights, and private envelopes remain `null` (`fabricated = false`) until authorized dispatch.

## Extension Breakdown (40 Extensions, 180 Slots)

| Extension | Slots | PG Majors | Ordinals in 296 Plan |
| --- | ---: | --- | --- |
| `anon` | 5 | PG15, PG16, PG17, PG18, PG19 | 46-50 |
| `credcheck` | 5 | PG15, PG16, PG17, PG18, PG19 | 51-55 |
| `duckdb_fdw` | 5 | PG15, PG16, PG17, PG18, PG19 | 56-60 |
| `index_advisor` | 5 | PG15, PG16, PG17, PG18, PG19 | 71-75 |
| `ip4r` | 5 | PG15, PG16, PG17, PG18, PG19 | 76-80 |
| `pg_background` | 5 | PG15, PG16, PG17, PG18, PG19 | 91-95 |
| `pg_bigm` | 4 | PG16, PG17, PG18, PG19 | 96-99 |
| `pg_bulkload` | 1 | PG18 | 296 |
| `pg_dbms_metadata` | 5 | PG15, PG16, PG17, PG18, PG19 | 101-105 |
| `pg_failover_slots` | 4 | PG15, PG16, PG17, PG18 | 106-109 |
| `pg_hint_plan` | 2 | PG15, PG16 | 110-111 |
| `pg_incremental` | 5 | PG15, PG16, PG17, PG18, PG19 | 112-116 |
| `pg_ivm` | 5 | PG15, PG16, PG17, PG18, PG19 | 117-121 |
| `pg_jobmon` | 5 | PG15, PG16, PG17, PG18, PG19 | 122-126 |
| `pg_permissions` | 5 | PG15, PG16, PG17, PG18, PG19 | 127-131 |
| `pg_profile` | 5 | PG15, PG16, PG17, PG18, PG19 | 132-136 |
| `pg_qualstats` | 5 | PG15, PG16, PG17, PG18, PG19 | 137-141 |
| `pg_repack` | 5 | PG15, PG16, PG17, PG18, PG19 | 142-146 |
| `pg_statviz` | 5 | PG15, PG16, PG17, PG18, PG19 | 162-166 |
| `pg_store_plans` | 4 | PG15, PG16, PG17, PG18 | 167-170 |
| `pg_textsearch` | 3 | PG17, PG18, PG19 | 171-173 |
| `pg_track_settings` | 5 | PG15, PG16, PG17, PG18, PG19 | 174-178 |
| `pg_variables` | 4 | PG15, PG16, PG17, PG18 | 179-182 |
| `pg_wait_sampling` | 5 | PG15, PG16, PG17, PG18, PG19 | 183-187 |
| `pgaudit` | 5 | PG15, PG16, PG17, PG18, PG19 | 188-192 |
| `pgbouncer_fdw` | 5 | PG15, PG16, PG17, PG18, PG19 | 193-197 |
| `pgfaceting` | 5 | PG15, PG16, PG17, PG18, PG19 | 198-202 |
| `pgsentinel` | 5 | PG15, PG16, PG17, PG18, PG19 | 218-222 |
| `pgtap` | 5 | PG15, PG16, PG17, PG18, PG19 | 223-227 |
| `pgtt` | 5 | PG15, PG16, PG17, PG18, PG19 | 228-232 |
| `pguint` | 5 | PG15, PG16, PG17, PG18, PG19 | 233-237 |
| `plan_filter` | 4 | PG15, PG16, PG17, PG18 | 238-241 |
| `pllua` | 1 | PG16 | 295 |
| `powa` | 5 | PG15, PG16, PG17, PG18, PG19 | 252-256 |
| `safeupdate` | 5 | PG15, PG16, PG17, PG18, PG19 | 257-261 |
| `system_stats` | 5 | PG15, PG16, PG17, PG18, PG19 | 267-271 |
| `tdigest` | 5 | PG15, PG16, PG17, PG18, PG19 | 272-276 |
| `timescaledb` | 3 | PG16, PG17, PG18 | 277-279 |
| `vector` | 5 | PG15, PG16, PG17, PG18, PG19 | 280-284 |
| `wal2json` | 5 | PG15, PG16, PG17, PG18, PG19 | 285-289 |

## Offline Verification

```sh
PYTHONDONTWRITEBYTECODE=1 python3 docs/ordinary180-frozen-095ebfc6-direct-input-v1/test_ordinary180_frozen_095ebfc6.py
```
