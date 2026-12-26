# Five exact ordinary pg_dbms_metadata private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #864 base. This resolves the **two dot route blockers** in the existing direct-input worksheet #745 (HEAD `c13d85fea48e5611268cafcda83d2513fd57b268`) for slots #592 ordinals 101–105 only. Existing #864 pg_statviz and #856 bridge paths are retained; #745 and #824 inventories are not replaced. There is no new acquisition permission or formal decision.

## Fixed route and candidate pins

- PG15→16→17→18→19, exact selected `HexaCluster/pg_dbms_metadata` v1.1.0, `3f57d15f5df673f6bb9da732962865658ee606f2`; actual retained candidate `extension.json` 3320 B / SHA-256 `95ee57e8c799a28c1586836d5ef985b9b28f55a3780afdb08c54e788ee956ffb` matches the staging #864 manifest bytes.
- Candidate license `licenses/LICENSE` 976 B / SHA-256 `95edfce323eeb75f96972a8ce3f174f9a7b70055d58cc811e35ad7d19f0d401d`, packaging `README.md` 412 B / SHA-256 `a38d611dc022f9b27eb6f577ed27d4ec7936c3e72f7a18a7997a56b21f1ba1fc` match retained candidate. Same-run fixed Git LICENSE must actually match the candidate bytes. No adapter, no native DLL, no provider/runtime scope, no new host original.
- Source and unsigned ZIP: exact upstream control, `sql/pg_dbms_metadata--1.1.0.sql`, `updates/pg_dbms_metadata--1.0.0--1.1.0.sql`, expected membership/count of the two selected globs, and three declared documentation files. Actual fixed Git tree verification and source/member SHA comparison precede existing cleanup. Subsequent diagnostic pair is never runtime or formal acceptance. No historical ZIP substitution; no actual source or new package bytes published.
- Previous #864 prepared 5/180 (121/296 diagnostic implementation after adoption), this adds 5/180 more. Combined preparation 10/180 → diagnostic implementation **126/296 after adoption of both**. Remaining170 consist 25 SQL/no-adapter rows needing own implementation, 145 adapter rows needing individual route review. This is a retained candidate classification, not a claim of current private adoption or authority.

The user must specifically authorize the **five named slots'** fixed Git source `https://github.com/HexaCluster/pg_dbms_metadata.git` commit `3f57d15f5df673f6bb9da732962865658ee606f2` (v1.1.0) and exactly one matching existing pinned SDK in each private Run. This PR itself is not acquisition permission. Until genuine per-slot scope approval, no dispatch. No tools, wheels, WinFlex, curl, provider artifacts, other source, network/runtime tests, or formal output authorized. Required raw existing host SDK receipts (original host Run 51808551945/artifact 17857825772) and actual PGPORT readback (Run 51810712634/artifact 17858506165) may be re-used as the existing prior reference after exact local rehash; the actual SDK is independently verified during the authorized same Run. Run-specific fresh actual preflight and separate genuine approval are mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| pg_dbms_metadata\|15 | build-final-pg-dbms-metadata-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| pg_dbms_metadata\|16 | build-final-pg-dbms-metadata-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| pg_dbms_metadata\|17 | build-final-pg-dbms-metadata-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| pg_dbms_metadata\|18 | build-final-pg-dbms-metadata-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |
| pg_dbms_metadata\|19 | build-final-pg-dbms-metadata-pg19-0-private-compare-v1 | sdk-19.json | f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80 |



### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864 then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest both narrow route packs, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `pg_dbms_metadata|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/dbms-metadata-build-inputs.py source-reference --slot 'pg_dbms_metadata|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'pg_dbms_metadata|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'pg_dbms_metadata|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=pg_dbms_metadata|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_DBMS_METADATA15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other four majors substitute the matching slot and SDK. 

Actual success: unchanged original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, and new bounded `actualDbmsMetadataBuildObservation` indicates exact declared 3 installed SQL/control and 3 documentation bytes. Keep original artifact and locator privately. Only after actual success/cleanup and confirmed queue0 proceed to the next PG version. Failure or an ambiguous record leaves the slot HOLD; retain bounded readback, correct the actual issue only, respect existing new legitimate HEAD/fresh preflight/genuine approval rules; no rerun of an existing attempt or same-HEAD duplicate dispatch. No formal or runtime claim from build-only output.



New offline fixture test: `python -B scripts/final-private-prep/test-dbms-metadata-build-inputs.py`; uses synthetic package/source bytes with actual selected candidate license/packaging README, not a new source checkout, Run or approval. Local new route 86/86, prior pg_statviz 76/76 (five retained historical ZIP fixtures only), prior first-ten 57/57. Current formal 0/296; new actual dispatch/Runs/approval 0/5.
