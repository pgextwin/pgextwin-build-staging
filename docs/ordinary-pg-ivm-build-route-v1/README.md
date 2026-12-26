# Five exact ordinary pg_ivm private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#915` base (`23c07dbc5db242cd083cd2147c4e9ce790f5a45a`). Adds only the five exact `pg_ivm` PG15–19 (`otherSlots[71..75]`, `knownAdditionalHOLD: null`) native `dll-sql` ordinary diagnostic routes. All existing open ordinary draft PRs (`#864`–`#916`, including `#902` `pgtt`, `#903` `pg_wait_sampling`, `#904`, `#905` `vector`, `#906` `pg_qualstats`, `#907`, `#908` `ip4r`, `#909` `pg_profile`, `#910` `pg_incremental`, `#911` `powa`, `#912`, `#913` `credcheck`, `#914` `system_stats`, `#915` `anon`, `#916` `pgsentinel`) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact
- **From Muse's `148/180` baseline** (including `#913` `credcheck`, `#914` `system_stats`, `#915` `anon`): this PR adds **+5 slots (`pg_ivm` PG15, PG16, PG17, PG18, PG19)** → **`153/180`（残 `27/180`）** (with parallel lane `#916` `pgsentinel` 4 slots, combined `157/180` / 残 `23/180`).
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `2687` B / SHA-256 `cc596e24d78eb086c771fd22e7b98cd2e4be4f52ed9ed19500410d670a8f394f`
- Adapter `adapter.ps1`: `19374` B / SHA-256 `3cbf9fcd92bbf2d473514e10af37105060cf19d1911528303906a24ecc553500`
- License `licenses/LICENSE`: `1015` B / SHA-256 `f395253af7c50689bdfcd7df4ea247dc2fc39fa0627100699f006639df406d2b`
- Selected fixed Git: `sraoss/pg_ivm` `v1.17` (`1.17`) commit `678c37861080aa221b859cefaca98725646dbf7c`, 19 SQL files (`pg_ivm--*.sql`) + `pg_ivm.control` + `pg_ivm.dll`, exact 18 audited exports (`Pg_magic_func`, `_PG_init`, 8 `PG_FUNCTION_INFO_V1` pairs), Meson/Ninja + MSVC x64, no WinFlex/curl/wheels/external GET.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| `pg_ivm\|15` | `build-final-pg-ivm-pg15-20-private-compare-v1` | `sdk-15.json` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `pg_ivm\|16` | `build-final-pg-ivm-pg16-16-private-compare-v1` | `sdk-16.json` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `pg_ivm\|17` | `build-final-pg-ivm-pg17-12-private-compare-v1` | `sdk-17.json` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `pg_ivm\|18` | `build-final-pg-ivm-pg18-7-private-compare-v1` | `sdk-18.json` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `pg_ivm\|19` | `build-final-pg-ivm-pg19-0-private-compare-v1` | `sdk-19.json` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Offline verification
- `python -B scripts/final-private-prep/test-pg-ivm-build-inputs.py`
- `python -B scripts/final-private-prep/test-anon-build-inputs.py`
- `python -B scripts/final-private-prep/test-powa-build-inputs.py`
- `python -B scripts/final-private-prep/test-pg-profile-build-inputs.py`
- `python -B scripts/final-private-prep/test-pg-qualstats-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgaudit-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgtap-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
