# Five exact ordinary powa private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#909` base (`d92767106a129490d1ef086bd929144a59a459b3`). Adds only the five exact `powa` PG15–19 (`otherSlots[206..210]`, `knownAdditionalHOLD: null`) native `dll-sql` ordinary diagnostic routes. All existing open ordinary draft PRs (`#864`–`#909`, including `#902` `pgtt`, `#903` `pg_wait_sampling`, `#904`, `#905` `vector`, `#906` `pg_qualstats`, `#907`, `#908` `ip4r`, `#909` `pg_profile`) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact
- **From Muse's `123/180` baseline** (including `#908` `ip4r` and `#909` `pg_profile`): this PR adds **+5 slots (`powa` PG15, PG16, PG17, PG18, PG19)** → **`128/180`（残 `52/180`）**.
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `3057` B / SHA-256 `123f0ac7f5e571658eb0c553e04762b89ca5695cdeea888c4ced5e2eaec73e0c`
- Adapter `adapter.ps1`: `6541` B / SHA-256 `851360f0fd7789caf912b3bb90ed9171535bbe110eb6d4034ef2360d326d7696`
- Patch `patches/win32-pgdllexport.patch`: `830` B / SHA-256 `cceb1d199be280da7df3dfe8afd7b4b4a8174d654d31160a4de8e57feccdea6c`
- License `licenses/LICENSE`: `942` B / SHA-256 `506cf153873e7272f208155f82be72a857dd87a51860331116174fdfa2049907`
- Packaging README `README.md`: `396` B / SHA-256 `452279fa7bf4f269c76af35378fe1d9a10f28f312914be8c13e590b77c2eea3d`
- Selected fixed Git: `powa-team/powa-archivist` `REL_5_3_0` (`5.3.0`) commit `1b30dc3a839eec10336f87f4251add7d80836f9b`, single translation unit (`powa.c`), 17 SQL files (`powa--*.sql`) + `powa.control` + `powa.dll`, direct MSVC `cl`/`link`/`dumpbin` against `postgres.lib`, no WinFlex/curl/wheels/external GET.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| `powa\|15` | `build-final-powa-pg15-20-private-compare-v1` | `sdk-15.json` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `powa\|16` | `build-final-powa-pg16-16-private-compare-v1` | `sdk-16.json` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `powa\|17` | `build-final-powa-pg17-12-private-compare-v1` | `sdk-17.json` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `powa\|18` | `build-final-powa-pg18-7-private-compare-v1` | `sdk-18.json` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `powa\|19` | `build-final-powa-pg19-0-private-compare-v1` | `sdk-19.json` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Offline verification
- `python -B scripts/final-private-prep/test-powa-build-inputs.py`
- `python -B scripts/final-private-prep/test-pg-profile-build-inputs.py`
- `python -B scripts/final-private-prep/test-pg-qualstats-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgaudit-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgtap-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
