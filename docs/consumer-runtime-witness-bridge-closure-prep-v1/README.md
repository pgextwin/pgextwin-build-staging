# Consumer Runtime Witness & Bridge Closure Preparation Pack (28 Edges)

## Scope
Materializes the exact inputs, missing private/runtime receipts, and existing verification runbook for **all 28 dependency bridge edges** (`20` central provider-consumer edges + `8` selected SDK member edges) using only existing public records and draft PR assets (`#586`, `#590`, `#592`, `#595`, `#598`, `#603`, `#604`, `#617`, `#622`, `#636`, `#684`).

## Files
- `bridge-closure-inputs-28.json`: 28 edges, 20 unique extension slots (`12` provider + `12` consumer, overlap `pgfr_record|15..18`), 4 selected SDKs (`sdk:15..18`), 10 SHA-pinned public donor files, and PR #636 entrypoint pin (`11ba5110a1`).
- `bridge-closure-missing-inputs.json`: Separated inventory of missing private/runtime inputs (`0/4` host SDK intakes, `0/12` actual provider tuples, `0/12` actual consumer runtime witness tuples, `8/20` historical `timeseries` map omissions, `0/4` `pg_cron` NOTICE-83 final ZIPs).
- `VERIFICATION-RUNBOOK.md`: Step-by-step execution and verification commands using existing PR #636 / #592 / #617 scripts only.

## Verification (Existing Checks Only)
- 10/10 SHA-pinned public donor files verified live from git commits (`#586`, `#590`, `#592`, `#598`, `#603`, `#622`).
- Existing PR #636 `scripts/review-dependency-bridge-batch.py --mode final` executed against the 10-file reviewed-inputs directory with an empty private map: loaded all 10 SHA-pinned donor files cleanly and returned expected `HOLD` (`0/28` closed, non-zero exit).
- `python3 -m json.tool` syntax check on generated JSONs: **PASS**.
