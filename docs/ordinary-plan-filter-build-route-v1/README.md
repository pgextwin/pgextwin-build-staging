# Four exact ordinary plan_filter private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #879 base. The smaller four-slot batch precedes a five-slot safeupdate batch. Only the plan_filter portions of #784 (HEAD `aaf37dc86aec733f99ae771b7fe4650459f9ed1e`, PG15–17) and #786 (HEAD `b09fde5b7cc058f17c9221e143106f9301f2dd1d`, PG18) missing diagnostic route are connected. #592 ordinals238–241. PG19 remains unsupported by the selected manifest. No other slots admitted and no authorization implied.

## Fixed route and native build

- PG15→16→17→18, actual selected retained candidate manifest 1884 B / SHA-256 `c8a7ca8d60db953d93c20c456a4561b80214eaf6da3dc2024c13a801b8d47289` exactly matches #784/#786 pins. `pgexperts/pg_plan_filter` v1.0.0 commit `c1afc73dacae8688456bdeef72ed6a3030c500ba`. DLL-only, exact selected adapter 2742 B / SHA-256 `98fe47b3f03e7b86c8ea3ba94028a6554e6c53b5f40b40920fa325a63d81b093`, build-inputs 227 B / SHA-256 `1af1270fe886a6ac26a28a772567f8a430233c088e3b36ccbb15bd9f7b394937` (single plan_filter.c, no SQL bindings, postgres.lib, Pg_magic_func and _PG_init exports). The driver already invokes this actual adapter through the existing isolated private adapter runner, using existing selected MSVC cl/link/dumpbin and exact same-run SDK. No new compiler download or source/tool route, no modifications to native adapter, MSVC helper or driver.
- Candidate LICENSE `licenses/License` (case exact) 1121 B / SHA-256 `25d769a3800ac4f3a29e53c3f14e6a311d37ca284626b68f13cf61a18ad2a428`, packaging README 227 B / SHA-256 `bf9b1748a0358336d12ff2a86d5faa3dc8d31f488e4125fc6381de955c1ea3c0`. Actual fixed source `plan_filter.c`, `License`, `README.md` identity from verified Git roster; package declared one DLL and 3 docs. No source binary or private code published.
- Native build-only attribution: before existing driver, freshly extracted owned SDK has no installed `lib/plan_filter.dll`, and actual `lib/postgres.lib` raw SHA/size observed. After actual existing driver succeeds and exact stage/recipe/SDK checks, before cleanup, reread the same owned SDK import lib unchanged, join newly installed DLL byte-for-byte to actual new unsigned ZIP DLL, and independently read the packaged AMD64 PE export name/ordinal table with the existing repository PE reader used by pg_bigm. Required two named exports must resolve; three docs match actual source/candidate raw facts. No old DLL can serve as new build proof; old originals are fixture-only. No runtime/LOAD, no formal or repeat of other validator hardening. Driver and q3c driver SHA unchanged.
- #864 + #867 + #869 + #872 + #874 + #875 + #879 prepared 35/180; this 4-slot exact native path adds 4/180 → cumulative **39/180; 155/296 diagnostic implementation after real adoption of all eight**; remaining141 adapter slots require individually reviewed routes. No actual private adoption or formal count claim. Next candidate for later review: pg_failover_slots PG15–18 (4 slots); existing fixed direct MSVC adapter and verified source/SDK path, exact POSIX include-block compatibility edit needs its own source/post-edit accounting. Not implemented here.

The user must specifically authorize the **four named slots'** fixed Git source `https://github.com/pgexperts/pg_plan_filter.git` commit `c1afc73dacae8688456bdeef72ed6a3030c500ba` (v1.0.0) and exactly one matching existing pinned SDK in each private Run. This PR itself is not acquisition permission. Until genuine per-slot scope approval, no dispatch. No tools, wheels, WinFlex, curl, provider artifacts, other source, network/runtime tests, or formal output authorized. Required raw existing host SDK receipts (original host Run 51808551945/artifact 17857825772) and actual PGPORT readback (Run 51810712634/artifact 17858506165) may be re-used as the existing prior reference after exact local rehash; the actual SDK is independently verified during the authorized same Run. Run-specific fresh actual preflight and separate genuine approval are mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| plan_filter\|15 | build-final-plan-filter-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| plan_filter\|16 | build-final-plan-filter-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| plan_filter\|17 | build-final-plan-filter-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| plan_filter\|18 | build-final-plan-filter-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |



### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864, then #867, then #869, then #872, then #874, then #875, then #879, then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest all seven preceding narrow route packs and the native fixture, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `plan_filter|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/plan-filter-build-inputs.py source-reference --slot 'plan_filter|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'plan_filter|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'plan_filter|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=plan_filter|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_PLAN_FILTER15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other three majors substitute the matching slot and SDK. 

Actual success: unchanged original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, and new bounded `actualPlanFilterBuildObservation` indicates exact declared one native DLL and 3 documentary member bytes, actual PE x64/export facts and installed/package SHA equality. Keep original artifact and locator privately. Only after actual success/cleanup and confirmed queue0 proceed to the next PG version. Failure or an ambiguous record leaves the slot HOLD; retain bounded readback, correct the actual issue only, respect existing new legitimate HEAD/fresh preflight/genuine approval rules; no rerun of an existing attempt or same-HEAD duplicate dispatch. No formal or runtime claim from build-only output.



Offline tests: `python -B scripts/final-private-prep/test-plan-filter-build-inputs.py`, or `--retained-originals /private/pgextwin-plan_filter-run-50824127167-a1-verified-originals.zip` for all four retained historical actual DLL/ZIP parser fixtures (artifact IDs 17448257172/17446229522/17447374805/17446853348). Both synthetic and retained fixture modes preserve counterexamples and never claim new build proof. No actual new MSVC tool execution/version, Windows, Git/SDK GET, true approval, Run or dispatch; formal0/296.