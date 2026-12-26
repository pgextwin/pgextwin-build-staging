# Five exact ordinary pg_qualstats private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#901` base (`b02c3288288d1dc14c16ceaf6fa10442a4e9660f`). Adds only the five exact `pg_qualstats` PG15–19 (`otherSlots[91..95]`, `knownAdditionalHOLD: null`) native `dll-sql` ordinary diagnostic routes. All existing open ordinary draft PRs (`#864`–`#903`, including `#899` `tdigest`, `#900` `pg_background`, `#901` `pgaudit`, `#902` `pgtt`, `#903` `pg_wait_sampling`) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact
- **From Muse's `103/180` baseline** (including `#902` `pgtt` and `#903` `pg_wait_sampling`): this PR adds **+5 slots (`pg_qualstats` PG15, PG16, PG17, PG18, PG19)** → **`108/180`（残 `72/180`）**.
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `2625` B / SHA-256 `d828544577413fd3cddb0e0024ad7ec7112a353b78464340dd72610fcd86e0f0`
- Adapter `adapter.ps1`: `7050` B / SHA-256 `23e2259a6ab05135909a23f4fd19e547d90e3ef5ef62a133d1c86f3c08d42dbd`
- License `licenses/LICENSE`: `1003` B / SHA-256 `5f62e727ca4ba80b1b8a75493533daa32c4ab028ad24af904552546e6ada11ee`
- Selected fixed Git: `powa-team/pg_qualstats` `2.1.4` commit `ef98c7ec061301301c1cd92a0806cf8606bae3aa`, single translation unit (`pg_qualstats.c`), 11 SQL files (`pg_qualstats--*.sql`) + `pg_qualstats.control` + `pg_qualstats.dll`, direct MSVC `cl`/`link`/`dumpbin` against `postgres.lib` + `libintl.lib`, no WinFlex/curl/wheels/external GET.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| `pg_qualstats\|15` | `build-final-pg-qualstats-pg15-20-private-compare-v1` | `sdk-15.json` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `pg_qualstats\|16` | `build-final-pg-qualstats-pg16-16-private-compare-v1` | `sdk-16.json` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `pg_qualstats\|17` | `build-final-pg-qualstats-pg17-12-private-compare-v1` | `sdk-17.json` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `pg_qualstats\|18` | `build-final-pg-qualstats-pg18-7-private-compare-v1` | `sdk-18.json` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `pg_qualstats\|19` | `build-final-pg-qualstats-pg19-0-private-compare-v1` | `sdk-19.json` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Offline verification
- `python -B scripts/final-private-prep/test-pg-qualstats-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgaudit-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgtap-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
