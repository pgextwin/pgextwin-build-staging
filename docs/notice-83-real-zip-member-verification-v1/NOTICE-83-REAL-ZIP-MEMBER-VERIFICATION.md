# NOTICE-83 Real-ZIP Member Verification Results (22/83 Verified)

- **Real-ZIP NOTICE Member Verification Numerator**: **`0/83` → `22/83`** (+22 slots)
- **Full Deterministic NOTICE Slice Exact Match (`MATCH_EXACT_PINNED_REFERENCE_SLICE_BYTES`)**: **`0/22`**
- **Delta NOTICE Members Exact Match**: **`22/22`**
- **Remaining Slots Without `BUILD_COMPARE` `unsigned-inner.zip`**: **`61/83`**
- **References**: PR `#601` `input-lock.json`, PR `#664` `slot-results-83.json` & `scripts/verify-notice-final-closure.py` (unmodified), PR `#713` (61 ordinary), PR `#720` (12 consumer)
- **Formal Binding Count**: `0` (sidecars `.zip.sha256` / `.spdx.json` and final-producer provenance remain required before `final-closure`)

## Verified Real-ZIP Slots (22/83)

| Slot | Run ID | Run Commit | NOTICE Members | Delta Members | Full NOTICE Slice Match | Observed Slice SHA-256 (12) |
|---|---:|---|---:|---:|---|---|
| `http|15` | `51852560551` | `1e463549` | 6/6 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `edba3d813c3b` |
| `http|16` | `51851881085` | `1e463549` | 6/6 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `edba3d813c3b` |
| `http|17` | `51852925980` | `1e463549` | 6/6 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `edba3d813c3b` |
| `http|18` | `51853190675` | `1e463549` | 6/6 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `edba3d813c3b` |
| `http|19` | `51853437762` | `1e463549` | 6/6 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `edba3d813c3b` |
| `pg_cron|15` | `51829857526` | `a43b5aba` | 5/5 | 3/3 | `DELTA_EXACT_NON_SLICE_DIFF` | `22276fd59193` |
| `pg_cron|16` | `51828331539` | `a7a9b2f9` | 5/5 | 3/3 | `DELTA_EXACT_NON_SLICE_DIFF` | `22276fd59193` |
| `pg_cron|17` | `51830025571` | `a43b5aba` | 5/5 | 3/3 | `DELTA_EXACT_NON_SLICE_DIFF` | `22276fd59193` |
| `pg_cron|18` | `51830167802` | `a43b5aba` | 5/5 | 3/3 | `DELTA_EXACT_NON_SLICE_DIFF` | `22276fd59193` |
| `pg_tle|15` | `51822819668` | `c7d9c8d8` | 8/8 | 4/4 | `DELTA_EXACT_NON_SLICE_DIFF` | `27ea60263688` |
| `pg_tle|16` | `51824406802` | `ddd12e63` | 8/8 | 4/4 | `DELTA_EXACT_NON_SLICE_DIFF` | `27ea60263688` |
| `pg_tle|17` | `51821159116` | `903325c3` | 8/8 | 4/4 | `DELTA_EXACT_NON_SLICE_DIFF` | `27ea60263688` |
| `pg_tle|18` | `51824663732` | `ddd12e63` | 8/8 | 4/4 | `DELTA_EXACT_NON_SLICE_DIFF` | `27ea60263688` |
| `pg_tle|19` | `51822115375` | `c7d9c8d8` | 8/8 | 4/4 | `DELTA_EXACT_NON_SLICE_DIFF` | `27ea60263688` |
| `roaringbitmap|15` | `51840450218` | `07845715` | 5/5 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `db4ef3d7b611` |
| `roaringbitmap|16` | `51840268739` | `07845715` | 5/5 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `db4ef3d7b611` |
| `roaringbitmap|17` | `51840623925` | `07845715` | 5/5 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `db4ef3d7b611` |
| `roaringbitmap|18` | `51840795676` | `07845715` | 5/5 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `db4ef3d7b611` |
| `roaringbitmap|19` | `51840979332` | `07845715` | 5/5 | 2/2 | `DELTA_EXACT_NON_SLICE_DIFF` | `db4ef3d7b611` |
| `pg_hint_plan|17` | `51853965589` | `082a8c40` | 4/4 | 1/1 | `DELTA_EXACT_NON_SLICE_DIFF` | `07d15652290a` |
| `pg_hint_plan|18` | `51854180479` | `082a8c40` | 4/4 | 1/1 | `DELTA_EXACT_NON_SLICE_DIFF` | `c7b04116b9e3` |
| `pg_hint_plan|19` | `51854802092` | `082a8c40` | 4/4 | 1/1 | `DELTA_EXACT_NON_SLICE_DIFF` | `d262f303f489` |

## Missing Inputs Summary
1. **61/83 slots missing `BUILD_COMPARE` `unsigned-inner.zip` + `readback.json`**: `h3` (PG 15,16,17,18,19), `hypopg` (PG 15,16,17,18,19), `odbc_fdw` (PG 15,16,17,18,19), `orafce` (PG 15,16,17,18,19), `pg_cron` (PG 19), `pg_show_plans` (PG 15,16,17,18,19), `pg_squeeze` (PG 15,16,17,18,19), `pg_stat_monitor` (PG 15,16,17,18,19), `pglogical` (PG 15,16,17,18,19), `pgmq` (PG 15,16,17,18,19), `pgq` (PG 15,16,17,18,19), `pldebugger` (PG 15,16,17,18,19), `set_user` (PG 15,16,17,18,19)
2. **22/22 verified slots missing outer-package sidecars (Claude supply request)**: per-slot `<ext>-pg<major>.zip.sha256` and linked `<ext>-pg<major>.spdx.json` bound to final outer ZIP SHA-256.
3. **83/83 slots**: actual final-producer provenance and owner final admission sign-off (`formal_binding_count=0`).
