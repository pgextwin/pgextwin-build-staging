# Five exact ordinary pgbouncer_fdw private BUILD_COMPARE slots (PG15–19)

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact `#892` base (`9c11689b3eff8ff4dd0635548f45527632ac34d0`). Adds only the five exact `pgbouncer_fdw` PG15–19 (`otherSlots[147..151]`, `knownAdditionalHOLD: null`) `sql-only` ordinary diagnostic routes. Prior prepared route drafts (`#864`–`#892`, plus dot's `#894` `pg_store_plans` PG15–18) are untouched and non-overlapping. No authorization or actual admission implied.

## Numerator impact
- Unimplemented ordinary adapter wiring (counting `#894` `pg_store_plans` 58/180 baseline): **58/180 → 63/180 (+5 slots: `pgbouncer_fdw` PG15, PG16, PG17, PG18, PG19)**; remaining **122/180 → 117/180** (relative to the `#892` branch base alone: `54/180 → 59/180`, `121/180` unreviewed on this branch).
- Formal binding remains `0/296` (`formalBindingCount: 0`).

## Fixed retained selected route (verified byte-for-byte against live `private-prep@3525b403`)
- Manifest `extension.json`: `3372` B / SHA-256 `82cad2515d66261719b2db311168a3d6995959c29969d6a6b1a9775b419cffa4`
- Adapter `adapter.ps1`: `3833` B / SHA-256 `68e780fb3572571cfd77b1fe8ecf188c1db1886b34159a51b068902bb37d3246`
- License `licenses/LICENSE`: `1129` B / SHA-256 `92cc5fe5ebc71f5963019ab88221d8f353b72afad0d1fd73728cee5050387a85`
- Packaging README `README.md`: `406` B / SHA-256 `75b199ccad69d2a548eab1f03d4d5a863595a3a235cab94393afc954e186ff9c`
- Selected fixed Git: `CrunchyData/pgbouncer_fdw` `v1.4.0` commit `89c876a8396c0f2aaa92589dd9a44151421f8777` (`sql-only`, pure SQL/PLpgSQL, no DLL, no MSVC, no WinFlex/curl/wheels, no extra external GET).
- Existing `adapter.ps1` deterministically concatenates `sql/tables/*.sql`, `sql/functions/*.sql`, `sql/views/*.sql` in sorted filename order (LF-normalized, UTF-8 without BOM) into `pgbouncer_fdw--1.4.0.sql` alongside `pgbouncer_fdw.control` (`default_version = '1.4.0'`, `requires = dblink`), 10 `updates/pgbouncer_fdw--*--*.sql` scripts, `LICENSE`, `PGEXTWIN-README.md`, and optional `UPSTREAM-README.md`. Runtime dependency `dblink` is explicitly recorded as `runtimeDependencyClosed: false` (build-only diagnostic).

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| `pgbouncer_fdw\|15` | `build-final-pgbouncer-fdw-pg15-20-private-compare-v1` | `sdk-15.json` | `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` |
| `pgbouncer_fdw\|16` | `build-final-pgbouncer-fdw-pg16-16-private-compare-v1` | `sdk-16.json` | `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` |
| `pgbouncer_fdw\|17` | `build-final-pgbouncer-fdw-pg17-12-private-compare-v1` | `sdk-17.json` | `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` |
| `pgbouncer_fdw\|18` | `build-final-pgbouncer-fdw-pg18-7-private-compare-v1` | `sdk-18.json` | `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` |
| `pgbouncer_fdw\|19` | `build-final-pgbouncer-fdw-pg19-0-private-compare-v1` | `sdk-19.json` | `f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` |

## Dispatch preparation (Muse only, after adoption)
```sh
python scripts/final-private-prep/pgbouncer-fdw-build-inputs.py source-reference --slot 'pgbouncer_fdw|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'pgbouncer_fdw|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'pgbouncer_fdw|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
```

## Offline verification
- `python -B scripts/final-private-prep/test-pgbouncer-fdw-build-inputs.py`
- `python -B scripts/final-private-prep/test-notice-61-eligibility.py` (`unreviewed_hold=121/121`, `ordinary_missing_inputs_hold=59/59` on `#892` base)
- No real Git/SDK GET, Windows/MSVC, genuine approval, actual Run, or dispatch. `formalBindingCount=0`.
