# Five exact ordinary pg_profile private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#906` base (`23378ee9e8779a822d4f0109320f60b7f8699007`). Adds only the five exact `pg_profile` PG15–19 (`otherSlots[86..90]`, `knownAdditionalHOLD: null`) `sql-only` ordinary diagnostic routes. All existing open ordinary draft PRs (`#864`–`#907`, including `#902` `pgtt`, `#903` `pg_wait_sampling`, `#904`, `#905` `vector`, `#906` `pg_qualstats`) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact
- **From Muse's `113/180` baseline** (including `#905` `vector` and `#906` `pg_qualstats`): this PR adds **+5 slots (`pg_profile` PG15, PG16, PG17, PG18, PG19)** → **`118/180`（残 `62/180`）**.
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `2582` B / SHA-256 `ea41f0592704e63f1b738de1ff55c9a2e80c2201502bffe3fc4add57f36add1c`
- Adapter `adapter.ps1`: `3963` B / SHA-256 `78c32a05742245ac6f51f268c3717a5e6326ee2d62800af5c7072f2993127c9d`
- License `licenses/LICENSE`: `1057` B / SHA-256 `c146bace8f9cc66fe2229bbbd4c7bdd56adfe53bcc5837ff28991b427245ccbf`
- Selected fixed Git: `zubkov-andrei/pg_profile` `4.16` commit `0e80bd0251cf1603b72504dc693f78382563495f`, `sql-only` (`pg_profile.control`, `pg_profile--4.16.sql`, `pg_profile--4.15--4.16.sql` with exact psql guards), no compiler/WinFlex/curl/wheels/external GET.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| `pg_profile\|15` | `build-final-pg-profile-pg15-20-private-compare-v1` | `sdk-15.json` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `pg_profile\|16` | `build-final-pg-profile-pg16-16-private-compare-v1` | `sdk-16.json` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `pg_profile\|17` | `build-final-pg-profile-pg17-12-private-compare-v1` | `sdk-17.json` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `pg_profile\|18` | `build-final-pg-profile-pg18-7-private-compare-v1` | `sdk-18.json` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `pg_profile\|19` | `build-final-pg-profile-pg19-0-private-compare-v1` | `sdk-19.json` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Offline verification
- `python -B scripts/final-private-prep/test-pg-profile-build-inputs.py`
- `python -B scripts/final-private-prep/test-pg-qualstats-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgaudit-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgtap-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
