# Five exact ordinary pgtap private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#896` base (`10675aff29c382a12514940354fe245b61078a72`). Adds only the five exact `pgtap` PG15–19 (`otherSlots[177..181]`, `knownAdditionalHOLD: null`) `sql-only` ordinary diagnostic routes. Prior open ordinary route drafts (`#864`–`#892`, dot's `#894` `pg_store_plans` 4 slots, dot's `#895` `safeupdate` 5 slots, and `#896` `pgbouncer_fdw` 5 slots) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact & reconciliation
- **From Muse's `63/180` baseline** (which counted `#894` +4 and `#895` `safeupdate` +5, not yet `#896` `pgbouncer_fdw` +5): this PR adds **+5 slots (`pgtap` PG15, PG16, PG17, PG18, PG19)**.
- **Reconciled cumulative across ALL open non-overlapping ordinary draft PRs**:
  - Through `#892` (`pg_textsearch`): `54/180`
  - `+ #894` (`pg_store_plans` PG15–18, 4 slots): `58/180`
  - `+ #895` (`safeupdate` PG15–19, 5 slots): `63/180`
  - `+ #896` (`pgbouncer_fdw` PG15–19, 5 slots): `68/180`
  - **`+ this PR` (`pgtap` PG15–19, 5 slots): `73/180`（残 `107/180`）**
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `2086` B / SHA-256 `b8867761bc906e02d3807f924ddc648f60d439e9329d485c99699d4f9112d220`
- Adapter `adapter.ps1`: `2270` B / SHA-256 `9ca66af071e099b09e6a056ae2fd4e3d65075cd026750f8f211e5e58455b4636`
- License `licenses/LICENSE`: `975` B / SHA-256 `1b5ec61b5d564672d56bf751c26b6d8084228cb7b552658e59a63b71b71cee27`
- Selected fixed Git: `theory/pgtap` `v1.3.4` commit `968eb53a33114e83042b3bdb0c664b5b80cf8bdf` (`sql-only`, pure SQL/PLpgSQL, no DLL, no MSVC, no MSYS2/pacman, no WinFlex/curl/wheels, no extra external GET).
- Existing `adapter.ps1` deterministically renders `sql/pgtap.sql.in` (`__OS__` → `MSWin32`, `__VERSION__` → `1.3`, UTF-8 without BOM) into `pgtap--1.3.4.sql` alongside `pgtap.control` (`default_version = '1.3.4'`), `LICENSE` (verified against upstream `README.md` from `Copyright (c)`), and `UPSTREAM-README.md`.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| `pgtap\|15` | `build-final-pgtap-pg15-20-private-compare-v1` | `sdk-15.json` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `pgtap\|16` | `build-final-pgtap-pg16-16-private-compare-v1` | `sdk-16.json` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `pgtap\|17` | `build-final-pgtap-pg17-12-private-compare-v1` | `sdk-17.json` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `pgtap\|18` | `build-final-pgtap-pg18-7-private-compare-v1` | `sdk-18.json` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `pgtap\|19` | `build-final-pgtap-pg19-0-private-compare-v1` | `sdk-19.json` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Offline verification
- `python -B scripts/final-private-prep/test-pgtap-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- `python -B scripts/final-private-prep/test-textsearch-build-inputs.py`
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
