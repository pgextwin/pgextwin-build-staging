# Five exact ordinary pgaudit private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#898` base (`92d5ca695a898d637fdafba5510d4c0b4b9ffef3`). Adds only the five exact `pgaudit` PG15–19 (`otherSlots[142..146]`, `knownAdditionalHOLD: null`) native `dll-sql` ordinary diagnostic routes. All existing open ordinary draft PRs (`#864`–`#899`, including `#897` `wal2json`, `#898` `pgtap`, and `#899` `tdigest`) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact
- **From Muse's `78/180` baseline** (including `#897` `wal2json` +5 and `#898` `pgtap` +5): this PR adds **+5 slots (`pgaudit` PG15, PG16, PG17, PG18, PG19)** → **`83/180`（残 `97/180`）**.
- **Including parallel lane `#899` (`tdigest` PG15–19, +5 slots, open draft)**: cumulative across all non-overlapping open ordinary draft PRs becomes **`88/180`（残 `92/180`）**.
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `5303` B / SHA-256 `e90b711f5d9d415c602e335da1d270fd43a7e93a6035f68afe99911baca1cb4d`
- Adapter `adapter.ps1`: `2861` B / SHA-256 `d5dc93d0d402fe4db8205dd7536ea818a83baeaab8b57010b168cd036ad731c4`
- License `licenses/LICENSE`: `171` B / SHA-256 `c745a77476e6196a048f4d1e0c7bd75d3d59fcf2264427315a8aeb2f41fdf9e8`
- Selected fixed Git: `pgaudit/pgaudit` per-PostgreSQL releases (`1.7.2`, `16.2`, `17.2`, `18.1`, `19.0`), single translation unit `pgaudit.c`, direct MSVC `cl`/`link` against `postgres.lib` + `libintl.lib`, no WinFlex/curl/wheels/external GET.

| Slot | Ref | Source Commit | SQL Count | Scope | SDK SHA-256 |
|---|---|---|---:|---|---|
| `pgaudit\|15` | `1.7.2` | `aa1b7f37869564fb3a51d281ebd5666da940dcd5` | 3 | `build-final-pgaudit-pg15-20-private-compare-v1` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `pgaudit\|16` | `16.2` | `25c56a8c778e63f320bb0ff813197dbb7a0eb8fa` | 3 | `build-final-pgaudit-pg16-16-private-compare-v1` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `pgaudit\|17` | `17.2` | `0ba8e31123ee511850c78ab678de7f7706ba79dd` | 3 | `build-final-pgaudit-pg17-12-private-compare-v1` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `pgaudit\|18` | `18.1` | `91b7db030d44c1b5585f851de1923eeec1b2d625` | 2 | `build-final-pgaudit-pg18-7-private-compare-v1` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `pgaudit\|19` | `19.0` | `ee057ae20ec67997746aa10771d696c6406d7270` | 1 | `build-final-pgaudit-pg19-0-private-compare-v1` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Offline verification
- `python -B scripts/final-private-prep/test-pgaudit-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgtap-build-inputs.py`
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- `python -B scripts/final-private-prep/test-textsearch-build-inputs.py`
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
