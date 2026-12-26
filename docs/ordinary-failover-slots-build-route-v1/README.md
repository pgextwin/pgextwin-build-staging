# Four exact ordinary pg_failover_slots private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #882 base. Only the pg_failover_slots four-slot portion of #746 (HEAD `3296903af1112fa7dd8e4f7704bc5ef9b9268f8b`, #592 ordinals106–109) is connected. PG15–18 only, no PG19. Other rows, prior eight draft routes and #856 bridge unchanged. No authorization implied.

## Fixed route and existing Windows adapter

- Exact retained selected private candidate manifest 2263 B / SHA-256 `0b83fa369d20fbd3ea545d92924bc5fa5bffad50ee4c7ae4065df9779d3ed28d` agrees #746 exact manifest pin. Existing adapter 5765 B / `7be39520e083e9c32c5bd4695925b714cd578c1fc4b926f5973b63da3229657f`. `EnterpriseDB/pg_failover_slots` v1.2.1 commit `27b1ef236ddd8488be6707196517fb4f9aa90140`, DLL-only. Selected adapter already validates commit/version, fixed single translation unit, MSVC cl/link/dumpbin via existing runner and owned SDK postgres.lib + libpq.lib, exports Pg_magic_func/_PG_init/pg_failover_slots_main. No adapter/driver/MSVC helper change or new tool original.
- Actual retained LICENSE 1034 B / `29fdf2f40147eee035ba73ac0606849a5da0cd39e8f3a5931f99451319ccddb2`. Actual fixed Git roster verifies source translation unit, LICENSE and README (full README is the declared upstream document) and exact upstream LICENSE matches candidate. Only one DLL and two docs expected; no packaging README is added. No prior binaries substituted.
- Existing selected adapter changes solely the four contiguous literal POSIX include lines by adding `#ifndef WIN32` and `#endif`, then writes the same C unit with Windows CRLF and UTF8-no-BOM. Before adapter start, hash actual pinned source and predict only this exact existing Win32 compatibility postimage. After the actual driver successful completion, re-read actual mutated source, compare postimage bytes hash; this is observation of the existing port step, not a new patch. Actual source content, raw logs and paths stay private. Also record fresh owned SDK absence of installed DLL and exact pre-build import libs; compare unchanged after build and byte-identical newly installed DLL vs returned unsigned package, inspect actual AMD64 PE export table via existing reader and join two docs. No runtime LOAD/server/replication/failover, no formal. Driver/q3c control hash unchanged.
- #864/#867/#869/#872/#874/#875/#879/#882 prepared 39/180 and diagnostic routing 155/296 after actual adoption. This adds 4 → cumulative **43/180; 159/296 diagnostic implementation after actual adoption of all nine**, remaining137 adapter slots requiring individual review. Staging preparation only, not a new execution claim. Next candidate: pg_bigm PG16–19, 4 remaining slots; existing selected direct CMake adapter/source pins already wired for PG15 seq37, no new fetch inside adapter, actual installed/SQL/docs/PE join new ordinary route separately. No PG15 generation comparator change.

The user must specifically authorize the **four named slots'** fixed Git source `https://github.com/EnterpriseDB/pg_failover_slots.git` commit `27b1ef236ddd8488be6707196517fb4f9aa90140` (v1.2.1) and exactly one matching existing pinned SDK in each private Run. This PR itself is not acquisition permission. Until genuine per-slot scope approval, no dispatch. No tools, wheels, WinFlex, curl, provider artifacts, other source, network/runtime tests, or formal output authorized. Required raw existing host SDK receipts (original host Run 51808551945/artifact 17857825772) and actual PGPORT readback (Run 51810712634/artifact 17858506165) may be re-used as the existing prior reference after exact local rehash; the actual SDK is independently verified during the authorized same Run. Run-specific fresh actual preflight and separate genuine approval are mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| pg_failover_slots\|15 | build-final-pg-failover-slots-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| pg_failover_slots\|16 | build-final-pg-failover-slots-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| pg_failover_slots\|17 | build-final-pg-failover-slots-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| pg_failover_slots\|18 | build-final-pg-failover-slots-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |



### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864, then #867, then #869, then #872, then #874, then #875, then #879, then #882, then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest the eight preceding route packs and this native/source fixture, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `pg_failover_slots|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/failover-slots-build-inputs.py source-reference --slot 'pg_failover_slots|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'pg_failover_slots|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'pg_failover_slots|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=pg_failover_slots|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_FAILOVER15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other three majors substitute the matching slot and SDK. 

Actual success: unchanged original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, and new bounded `actualFailoverSlotsBuildObservation` indicates exact declared one native DLL and two documents, exact existing adapter source postimage, actual 3 PE x64 exports and installed/package SHA equality. Keep original artifact and locator privately. Only after actual success/cleanup and confirmed queue0 proceed to the next PG version. Failure or an ambiguous record leaves the slot HOLD; retain bounded readback, correct the actual issue only, respect existing new legitimate HEAD/fresh preflight/genuine approval rules; no rerun of an existing attempt or same-HEAD duplicate dispatch. No formal or runtime claim from build-only output.



Offline tests: `python -B scripts/final-private-prep/test-failover-slots-build-inputs.py`, optionally `--retained-originals /private/pgextwin-pg-failover-slots-old-run50770609220-supply.PRIVATE.zip` for four actual historical DLL/ZIP fixtures (artifact IDs 17425330858/17424437653/17423649915/17424108630), not new build/Run evidence. Synthetic C source and Windows postimage fixtures plus negative missing marker/wrong postimage/changed import lib/packaged-installed DLL disagreement. No actual Windows/MSVC/GET/dispatch/approval/Run here. Formal0/296.