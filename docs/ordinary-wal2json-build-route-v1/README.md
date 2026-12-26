# Five exact ordinary wal2json private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #895 base. Only wal2json portion of #796 (HEAD `346040e9624f63c7da7e9b2eacdac8a2c411c2d`, PG15) and #798 (HEAD `8700d6fa5a11aeef6415cfecf0b54358c23af2b8`, PG16–19), #592 ordinary ordinals285–289. Previous fourteen route drafts and #856 bridge preserved.

## Fixed retained selected route

- Actual retained manifest2469 B / SHA-256 `1d061fb21d5e279145e05cd2d3f40912f2129e77b7e02d3403228d94e9aec184`, existing adapter5637 B / `7273e1fe2fa3631387aacb5cde448e6412a786c96e36aad8bf755200ef93a794`, LICENSE1517 B / `ce1ab5c34c7d1efb09443c9f210cbfcd848d754ed863fef0ac50a614a7be99f4`, packaging README390 B / `9520670f20a664b241c5ba0af2aa46fee39bfd5f25c6fdb012173b50847ccf76`. Fixed Git `eulerto/wal2json` tag wal2json_2_7, version2.7 commit `1fd8720d0145fba505822727c30cf0c5cc96f66f`. Existing direct MSVC DLL-only adapter, no new tool download or source mutation.
- Actual selected wal2json.c Git member hash before/after unchanged; existing adapter's exact pinned WAL2JSON_VERSION/WAL2JSON_VERSION_NUM (2.7/207), module magic and output plugin signature, required explicit Pg_magic_func/_PG_output_plugin_init plus any actual PG_FUNCTION_INFO_V1-derived named exports. Existing PG19 /std:c11 unchanged. Fresh owned SDK no preexisting DLL, postgres.lib unchanged; actual new unsigned package exact owned DLL and three docs (LICENSE/UPSTREAM-README.md/PGEXTWIN-README.md); independently read actual AMD64 exports. wal2json is a logical decoding output plugin, not a SQL extension: no CREATE EXTENSION, replication slot, decoding runtime or upstream suite claim. Old actual PG16 inner28798 B SHA `9d60a6dfe62c5f77cf20d104543e92880d4c12356d09c0cac6362c80c74189a8` exercises PE/package parsing only; no old ZIP substitution/physical original in PR.
- Prior fourteen route drafts63/180 prepared (179/296 after adoption); this adds5 → cumulative **68/180; 184/296 diagnostic implementation after adoption of all fifteen**. Remaining112 adapter slots require individual review. Next separate candidate tdigest PG15–19, subject to exact selected adapter/SQL source and actual held recipe evidence. pgsentinel selected manifest omits PG15 although worksheet includes it; do not infer an extra supported major.

The user must specifically authorize these five named slots' fixed Git `https://github.com/eulerto/wal2json.git` commit `1fd8720d0145fba505822727c30cf0c5cc96f66f` and exactly one matching existing pinned SDK per private Run. This PR itself is not acquisition permission. No additional tool, wheel, WinFlex, curl, provider artifact, other source, network/runtime test or formal output authorized. Original raw host SDK receipts (Run 51808551945/artifact 17857825772) and PGPORT readback (Run 51810712634/artifact 17858506165) may be used after exact local rehash; actual SDK independently verified in approved same Run. Run-specific fresh actual preflight and separate genuine approval mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| wal2json\|15 | build-final-wal2json-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| wal2json\|16 | build-final-wal2json-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| wal2json\|17 | build-final-wal2json-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| wal2json\|18 | build-final-wal2json-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |
| wal2json\|19 | build-final-wal2json-pg19-0-private-compare-v1 | sdk-19.json | f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80 |

### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864, then #867, then #869, then #872, then #874, then #875, then #879, then #882, then #884, then #887, then #890, then #892, then #894, then #895, then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest fourteen preceding route packs, PG15 seq37, and this source/SQL/native fixture, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `wal2json|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/wal2json-build-inputs.py source-reference --slot 'wal2json|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'wal2json|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'wal2json|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=wal2json|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_WAL2JSON15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other four majors substitute the matching slot and SDK. 

Actual success: original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, `actualWal2jsonBuildObservation` with exact owned installed DLL, three docs, unchanged fixed source C and SDK import lib, required AMD64 named exports. Preserve original artifact and locator privately. After success, cleanup and confirmed queue0 advance to next major. Failure or ambiguity leaves slot HOLD; retain bounded readback, correct actual issue only, new legitimate HEAD/fresh preflight/genuine approval, no duplicate dispatch. No runtime or formal claim.

Offline: `python -B scripts/final-private-prep/test-wal2json-build-inputs.py` (131/131 synthetic fixture and 131/131 retained PG16 variant). Source C fixture synthetic only, existing actual PG16 old ZIP verified two named exports. NOTICE eligibility and older route regressions maintained. No Git/SDK GET, Windows/MSVC, authentic approval, actual Run or dispatch; formal0/296.
