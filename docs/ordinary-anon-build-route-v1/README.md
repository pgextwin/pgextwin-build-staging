# Five exact ordinary anon private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#911` base (`f800c6b2d42446e0c0552d80d42768308b6b2040`). Adds only the five exact `anon` PG15–19 (`otherSlots[0..4]`, `knownAdditionalHOLD: null`) `pgrx 0.19.5` native `dll-sql` ordinary diagnostic routes. All existing open ordinary draft PRs (`#864`–`#914`, including `#902` `pgtt`, `#903` `pg_wait_sampling`, `#904`, `#905` `vector`, `#906` `pg_qualstats`, `#907`, `#908` `ip4r`, `#909` `pg_profile`, `#910` `pg_incremental`, `#911` `powa`, `#912`, `#913` `credcheck`, `#914` `system_stats`) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact
- **From Muse's `133/180` baseline** (including `#910` `pg_incremental` and `#911` `powa`): this PR adds **+5 slots (`anon` PG15, PG16, PG17, PG18, PG19)** → **`138/180`（残 `42/180`）** (with parallel lane `#913` `credcheck` + `#914` `system_stats` 10 slots, combined `148/180` / 残 `32/180`).
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `4004` B / SHA-256 `911e9ca430d6bb9f54077bfd5b9deaec9d9a5f5d089510436cce61180e4e8077`
- Adapter `adapter.ps1`: `5089` B / SHA-256 `5c0cf9f0743da7eba54c6dc248eb4b5ff56e6329bebb552b0fb5d11f8a004290`
- Patch `patches/win32-msvc-compat.patch`: `1147` B / SHA-256 `0aeef048546b8d80781d34ab918009369476c083f2bd59d623cb2ab19c6f3c1c`
- Patch `patches/fix-pgrx-sql-graph-cycle.patch`: `3689` B / SHA-256 `c14856b65b957867e5dbb62aee35183e29970d45f1ddf331cf3d8c06869835a0`
- License `licenses/LICENSE`: `1032` B / SHA-256 `2d6b71ffa38916cb927a9ef7f90e9bd8bb672e75990e2acf01ab22c89b7f638d`
- Packaging README `README.md`: `400` B / SHA-256 `901af97f87b21a0d0f007692f8919bca7f2c4af7e28412b5b90316556becb4db`
- Selected fixed Git: `https://gitlab.com/dalibo/postgresql_anonymizer.git` `3.4.0` commit `af44448668924dbe4c9b952ef7cc4ccf8b7091b3`, `pgrx 0.19.5` + MSVC (`lib/anon.dll`, `share/extension/anon.control`, `share/extension/anon--3.4.0.sql`, 13 static CSV data files under `share/extension/anon/`), `Pg_magic_func` + `_PG_init` exports, `array_remove_regex` before `SECURITY LABEL FOR _catalog` SQL ordering invariant.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| `anon\|15` | `build-final-anon-pg15-20-private-compare-v1` | `sdk-15.json` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `anon\|16` | `build-final-anon-pg16-16-private-compare-v1` | `sdk-16.json` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `anon\|17` | `build-final-anon-pg17-12-private-compare-v1` | `sdk-17.json` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `anon\|18` | `build-final-anon-pg18-7-private-compare-v1` | `sdk-18.json` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `anon\|19` | `build-final-anon-pg19-0-private-compare-v1` | `sdk-19.json` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Offline verification
- `python -B scripts/final-private-prep/test-anon-build-inputs.py`
- `python -B scripts/final-private-prep/test-powa-build-inputs.py`
- `python -B scripts/final-private-prep/test-pg-profile-build-inputs.py`
- `python -B scripts/final-private-prep/test-pg-qualstats-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgaudit-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgtap-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
