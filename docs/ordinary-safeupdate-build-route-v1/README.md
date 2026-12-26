# Five exact ordinary safeupdate private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #894 base. Only safeupdate portion of #789 (HEAD `541b3a0d825adff3223e9041ce4986d9eccb5bd2`, PG15–18) and #790 (HEAD `3ca67dde11c4fa19ada1916a9c4338dd1219cf79`, PG19), #592 ordinary ordinals257–261. Previous thirteen route drafts and #856 bridge preserved.

## Fixed retained selected route

- Actual retained manifest1887 B / SHA-256 `df7bd4974b9418677f1ba7e51169f627916cd250b48305c5f5de432ab392836d`, existing adapter2319 B / `2ec2f96a31cd3acb6a666b97ab3b0c89c204fd9dd59c45479c39da9318d6d24d`, LICENSE837 B / `0bf2ef60c813bf0bb01f02b9b9a11b090cd8c90f0fbc627a3ddb0dcb3955ce1b`, packaging README324 B / `ea7b4a4704fdcbfdcc855ab1e36a37979fef4f766219cca0553b694c3ef30d44`. Fixed Git `eradman/pg-safeupdate` 1.7 commit `37dbc9c4acf5e2504adf2b218e9c6b41751022f3`. Existing direct MSVC adapter, no additional tool download or source mutation.
- Actual selected safeupdate.c Git member hash before/after unchanged; exactly one installed DLL in fresh owned SDK; postgres.lib before/after unchanged; actual new unsigned package exact owned install and three docs (LICENSE/UPSTREAM-README.md/PGEXTWIN-README.md); actual AMD64 named exports Pg_magic_func and _PG_init. Existing DLL-only manifest (no control/extension SQL): build-only, not LOAD, enforcement, runtime, or formal claim. All five privately retained historical packages exercise PE/package parser only; no old ZIP substitution or private original in PR.
- Prior thirteen route drafts58/180 prepared (174/296 after adoption); this adds5 → cumulative **63/180; 179/296 diagnostic implementation after adoption of all fourteen**. Remaining117 adapter slots require individual review. Next candidate wal2json PG15–19, fixed output plugin existing native source and exact adapter; ordinary route review, no runtime scope.

The user must specifically authorize these five named slots' fixed Git `https://github.com/eradman/pg-safeupdate.git` commit `37dbc9c4acf5e2504adf2b218e9c6b41751022f3` and exactly one matching existing pinned SDK per private Run. This PR itself is not acquisition permission. No additional tool, wheel, WinFlex, curl, provider artifact, other source, network/runtime test or formal output authorized. The original raw host SDK receipts (Run 51808551945/artifact 17857825772) and PGPORT readback (Run 51810712634/artifact 17858506165) may be used after exact local rehash; actual SDK independently verified in approved same Run. Run-specific fresh actual preflight and separate genuine approval mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| safeupdate\|15 | build-final-safeupdate-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| safeupdate\|16 | build-final-safeupdate-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| safeupdate\|17 | build-final-safeupdate-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| safeupdate\|18 | build-final-safeupdate-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |
| safeupdate\|19 | build-final-safeupdate-pg19-0-private-compare-v1 | sdk-19.json | f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80 |

### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864, then #867, then #869, then #872, then #874, then #875, then #879, then #882, then #884, then #887, then #890, then #892, then #894, then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest thirteen preceding route packs, PG15 seq37, and this source/SQL/native fixture, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `safeupdate|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/safeupdate-build-inputs.py source-reference --slot 'safeupdate|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'safeupdate|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'safeupdate|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=safeupdate|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_SAFEUPDATE15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other four majors substitute the matching slot and SDK. 

Actual success: original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, `actualSafeupdateBuildObservation` with exact actual owned installed DLL, three docs, unchanged actual fixed source C and SDK import lib, both AMD64 required named exports. Preserve original artifact and locator privately. After success, cleanup and confirmed queue0 advance to next major. Failure or ambiguity leaves slot HOLD; retain bounded readback, correct actual issue only, new legitimate HEAD/fresh preflight/genuine approval, no duplicate dispatch. No runtime or formal claim.

Offline: `python -B scripts/final-private-prep/test-safeupdate-build-inputs.py` (111/111 synthetic fixture, 111/111 with old actual retained PE/ZIP five-fact variant). Source C fixture synthetic only. NOTICE eligibility and older route regressions maintained. No Git/SDK GET, Windows/MSVC, authentic approval, actual Run or dispatch; formal0/296.
