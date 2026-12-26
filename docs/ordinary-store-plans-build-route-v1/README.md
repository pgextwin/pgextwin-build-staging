# Four exact ordinary pg_store_plans private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #892 base. Only pg_store_plans portion of #762 (HEAD `407b1a1b35a3936c5424ce8e9943a18c1a5abedd`), #592 ordinary ordinals167–170. PG19 outside selected scope. Previous twelve route drafts, priority PG15 bigm, #856 bridge and all other worksheets preserved.

## Fixed retained selected route

- Actual retained manifest2495 B / SHA-256 `47304a65930e231dea150948dccb745984717a314743731809afd913cb8292c9`, adapter10909 B / `d5796cfe697128ea4e0f9a13e39e298f19017ebf6436a707b925caf52c5ac6f1`, LICENSE1628 B / `7f08bc81d4dee16f4e7f32fb344564f833aea3de5970b3579e160dd58d870679`, packaging README399 B / `5db5e8cf5a2af16e29240996d45ed2bbadffa2467c5f234c5b75cedac74681a8`, existing packaging/pg14-15-token-compat.h1074 B / `61feb177539afa17a397b2f3804d431f402951f044e8400f565d147dc53238f5`. Selected fixed Git `ossc-db/pg_store_plans` 1.10 commit `e802804d4d2763ad3b32fc8fcf9f218c61cc475f`. Existing direct MSVC adapter, no additional external GET inside it.
- Existing adapter removes dlfcn include, changes unistd include, prepends PGDLLEXPORT to the ten expected declarations in pg_store_plans.c and replaces parser/gram.h include in pgsp_json.c. Existing local token header copied byte-for-byte (compiled on PG15; no core source/header fetch). New helper models those exact existing regex edits and Windows Set-Content scalar CRLF output, then after driver success reads actual postimage bytes and actual copied header. Four source translation units, two patched + one copied header; three install members (DLL, SQL, control), LICENSE and packaging README required, upstream README only if present in verified fixed Git roster, per existing manifest. 30 required exports (14 function / pg_finfo pairs + Pg_magic_func and _PG_init), AMD64 PE, actual fresh owned SDK install before/after, actual postgres.lib unchanged. No source changes beyond those already selected, no new adapter/driver/MSVC/q3c hash change. This is BUILD_COMPARE only, never a runtime, full upstream suite, historical restoration, or formal claim.
- Fixed prior package artifact17434117188 (PG16, original inner36041 B SHA `2b08d0893ae9275078333b42df20ff84eb670afa15f30731bcefb55786a9cbe6`): historical SQL/DLL fixture only. Actual non-runtime old package fixture has no optional upstream README; synthetic variant exercises both allowed packaging cases. No private original in PR.
- Prior twelve route drafts54/180 prepared (170/296 after adoption); this adds4 → cumulative **58/180; 174/296 diagnostic implementation after adoption of all thirteen**. Remaining122 adapter slots require individual review. Next candidate safeupdate PG15–19, fixed native module and no external tool prerequisite, subject to actual selected pin/route review.

The user must specifically authorize these four named slots' fixed Git `https://github.com/ossc-db/pg_store_plans.git` commit `e802804d4d2763ad3b32fc8fcf9f218c61cc475f` and exactly one matching existing pinned SDK per private Run. This PR itself is not acquisition permission. No additional tools, wheels, WinFlex, curl, provider artifact, other source, network/runtime test or formal output authorized. The original raw host SDK receipts (Run 51808551945/artifact 17857825772) and PGPORT readback (Run 51810712634/artifact 17858506165) may be used after exact local rehash; actual SDK independently verified in approved same Run. Run-specific fresh actual preflight and separate genuine approval mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| pg_store_plans\|15 | build-final-pg-store-plans-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| pg_store_plans\|16 | build-final-pg-store-plans-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| pg_store_plans\|17 | build-final-pg-store-plans-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| pg_store_plans\|18 | build-final-pg-store-plans-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |

### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864, then #867, then #869, then #872, then #874, then #875, then #879, then #882, then #884, then #887, then #890, then #892, then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest twelve preceding route packs, PG15 seq37, and this source/SQL/native fixture, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `pg_store_plans|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/store-plans-build-inputs.py source-reference --slot 'pg_store_plans|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'pg_store_plans|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'pg_store_plans|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=pg_store_plans|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_STORE_PLANS15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other three majors substitute the matching slot and SDK. 

Actual success: original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, `actualStorePlansBuildObservation` with all three installed members, exact two or three docs, actual source adapter postimages and copied token header, 30 required native exports and installed/package byte equality. Preserve original artifact/locator privately. After success, cleanup and confirmed queue0 advance to next major. Failure or ambiguity leaves slot HOLD; retain bounded readback, correct actual issue only, new legitimate HEAD/fresh preflight/genuine approval, no duplicate dispatch. No runtime or formal claim.

Offline: `python -B scripts/final-private-prep/test-store-plans-build-inputs.py` (106/106 synthetic fixture and 106/106 retained-PG16 variant). Local source C fixtures only, existing raw retained PG16 SQL/DLL tested for package/install/export parser. Windows PowerShell Set-Content modeling not an actual PowerShell/Windows execution. NOTICE eligibility and all older route regressions maintained. No Git/SDK GET, Windows/MSVC, authentic approval, actual Run or dispatch; formal0/296.
