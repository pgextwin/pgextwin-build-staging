# Generation-Diff 29 Slots — Actual Offline Final Comparison Results (29/29 Recorded)

- **Offline Comparison Numerator**: **29/29** (`0/29` → `29/29`; missing artifacts: `0`)
- **Comparator**: PR `#660` `scripts/compare-final-install-roster.py` (unmodified, SHA-256 `68f192c4cd26e065...`) vs `retained-install-lock.json` (SHA-256 `a5ef5122bc7d4f71...`)
- **Slot List Reference**: PR `#721` (29 slots)
- **Live `candidate/final-296-v1` HEAD at measurement**: `dbef3fc6094943228dc7e1dfe91631107deabdc3`
- **Formal Binding Count**: `0` (offline comparison only; no release admission, signing, or merge)

## Aggregate Finding
- **All 29/29 slots** completed offline comparison cleanly (`rc=2`, `comparison=INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED`).
- **Non-DLL install members**: **822/851** members are **100% byte-identical** (`added=0`, `missing=0`, `unmodeled_runtime_paths=0` across all 29 slots).
- **Sole changed install member in all 29/29 slots**: the compiled extension `.dll` itself (`1` member per slot, `29` total).

## Per-Slot Comparison Table (29/29)

| Seq | Slot | Run ID | Run Commit | Unchanged / Total | Changed Member (DLL) | Retained → Candidate Bytes (Delta) | Comparison |
|---:|---|---:|---|---|---|---|---|
| 1 | `pg_tle|17` | `51821159116` | `903325c3` | 16/17 (add 0, mis 0) | `lib/pg_tle.dll` | 114688 → 114176 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 2 | `rum|16` | `51821829707` | `c7d9c8d8` | 5/6 (add 0, mis 0) | `lib/rum.dll` | 161792 → 161792 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 3 | `pg_tle|19` | `51822115375` | `c7d9c8d8` | 16/17 (add 0, mis 0) | `lib/pg_tle.dll` | 114176 → 113664 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 4 | `rum|19` | `51822554584` | `c7d9c8d8` | 5/6 (add 0, mis 0) | `lib/rum.dll` | 158208 → 158208 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 5 | `pg_tle|15` | `51822819668` | `c7d9c8d8` | 16/17 (add 0, mis 0) | `lib/pg_tle.dll` | 114176 → 113664 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 6 | `pg_tle|16` | `51824406802` | `ddd12e63` | 16/17 (add 0, mis 0) | `lib/pg_tle.dll` | 114688 → 114176 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 7 | `pg_tle|18` | `51824663732` | `ddd12e63` | 16/17 (add 0, mis 0) | `lib/pg_tle.dll` | 114688 → 114176 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 8 | `rum|15` | `51825136870` | `ddd12e63` | 5/6 (add 0, mis 0) | `lib/rum.dll` | 180736 → 180736 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 9 | `rum|17` | `51825407405` | `ddd12e63` | 5/6 (add 0, mis 0) | `lib/rum.dll` | 161280 → 161280 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 10 | `rum|18` | `51825578052` | `ddd12e63` | 5/6 (add 0, mis 0) | `lib/rum.dll` | 161280 → 161280 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 15 | `pg_partman|16` | `51831527929` | `8b529f2d` | 103/104 (add 0, mis 0) | `lib/pg_partman_bgw.dll` | 22016 → 22528 (+512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 16 | `pg_partman|15` | `51831679227` | `8b529f2d` | 103/104 (add 0, mis 0) | `lib/pg_partman_bgw.dll` | 22016 → 22528 (+512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 17 | `pg_partman|17` | `51831836441` | `8b529f2d` | 103/104 (add 0, mis 0) | `lib/pg_partman_bgw.dll` | 22016 → 22528 (+512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 18 | `pg_partman|18` | `51832030131` | `8b529f2d` | 103/104 (add 0, mis 0) | `lib/pg_partman_bgw.dll` | 22016 → 22528 (+512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 19 | `pg_partman|19` | `51832187788` | `8b529f2d` | 103/104 (add 0, mis 0) | `lib/pg_partman_bgw.dll` | 22016 → 22528 (+512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 24 | `roaringbitmap|16` | `51840268739` | `07845715` | 11/12 (add 0, mis 0) | `lib/roaringbitmap.dll` | 266240 → 266240 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 25 | `roaringbitmap|15` | `51840450218` | `07845715` | 11/12 (add 0, mis 0) | `lib/roaringbitmap.dll` | 266752 → 266240 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 26 | `roaringbitmap|17` | `51840623925` | `07845715` | 11/12 (add 0, mis 0) | `lib/roaringbitmap.dll` | 266752 → 266240 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 27 | `roaringbitmap|18` | `51840795676` | `07845715` | 11/12 (add 0, mis 0) | `lib/roaringbitmap.dll` | 266752 → 266240 (-512) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 28 | `roaringbitmap|19` | `51840979332` | `07845715` | 11/12 (add 0, mis 0) | `lib/roaringbitmap.dll` | 266752 → 266752 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 29 | `http|16` | `51851881085` | `1e463549` | 9/10 (add 0, mis 0) | `lib/http.dll` | 566784 → 561152 (-5632) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 30 | `http|15` | `51852560551` | `1e463549` | 9/10 (add 0, mis 0) | `lib/http.dll` | 567808 → 562176 (-5632) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 31 | `http|17` | `51852925980` | `1e463549` | 9/10 (add 0, mis 0) | `lib/http.dll` | 567296 → 561152 (-6144) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 32 | `http|18` | `51853190675` | `1e463549` | 9/10 (add 0, mis 0) | `lib/http.dll` | 567296 → 561664 (-5632) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 33 | `http|19` | `51853437762` | `1e463549` | 9/10 (add 0, mis 0) | `lib/http.dll` | 567808 → 561664 (-6144) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 34 | `pg_hint_plan|17` | `51853965589` | `082a8c40` | 31/32 (add 0, mis 0) | `lib/pg_hint_plan.dll` | 80896 → 80896 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 35 | `pg_hint_plan|18` | `51854180479` | `082a8c40` | 33/34 (add 0, mis 0) | `lib/pg_hint_plan.dll` | 82944 → 84480 (+1536) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 36 | `pg_hint_plan|19` | `51854802092` | `082a8c40` | 34/35 (add 0, mis 0) | `lib/pg_hint_plan.dll` | 70656 → 71680 (+1024) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |
| 37 | `pg_bigm|15` | `51859183345` | `f84d8728` | 4/5 (add 0, mis 0) | `lib/pg_bigm.dll` | 21504 → 21504 (+0) | `INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED` |

## Missing Inputs
- **Offline comparison missing inputs**: **None (0/29 missing)** — all 29/29 slots had downloadable `BUILD_COMPARE` `unsigned-inner.zip` + `readback.json` artifacts.
- **Downstream inputs required because all 29/29 DLLs differ in bytes from retained diagnostic DLLs**:
  1. `BOUNDED_RUNTIME_WITNESS` loaded-module DLL attestation per slot (`dot` driver + Muse dispatch).
  2. Per-slot `NOTICE` sidecar review receipt bound to `candidate_noninstall_member_roster_sha256` (Muse / owner).
  3. `effective_recipe_sdk_dependency_binding` confirmation (or unified final-HEAD re-run if required by policy; Muse).
  4. Owner final admission & signing sign-off (`formal_binding_count=0`).
