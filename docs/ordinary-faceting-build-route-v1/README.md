# Five exact ordinary pgfaceting private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #872 base. Implements only the pgfaceting portions of #771 (HEAD `fed5dd614ee3cd4045eb8ab403a3a48a436db256`, PG15–17) and #772 (HEAD `5f0693c16d9090d5592c0d31ae203d0d2da9be89`, PG18–19). #592 ordinary ordinals198–202. Other rows, #824 inventory, #864, #867, #869, #872 and #856 remain unaffected. No authority or actual private admission implied.

## Fixed route and candidate pins

- PG15→16→17→18→19, exact selected manifest `extension.json` 2997 B / SHA-256 `936f0a65ba255493d2c76d8c801fe3a45bab6e8c9a6959ceda1fcaeb97a5e855` (retained actual candidate matches raw staging #872). Pure SQL/no adapter, `cybertec-postgresql/pgfaceting` v0.2.0 commit `753be8ee758c775af4c64e7794f8083a5d3960a5`.
- Retained actual LICENSE `licenses/LICENSE` 1455 B / SHA-256 `1ced45b6e1f6ee507415c8104077e6b5c1e610da88b6d217c7fa50fd89de5729`, packaging README 408 B / SHA-256 `e59088df13a0d9424958324d26f459481c08fd0b8c0a26916790d18f3c56746a`. Actual fixed same-run source control and exact `sql/pgfaceting--0.2.0.sql`, selected manifest one-match SQL glob and 3 documentary members join to actual new unsigned package via observed Git member bytes and actual packaging raw bytes. No old ZIP substitution or new host original.
- **Runtime dependency remains roaringbitmap (pg_roaringbitmap), not bundled.** Only BUILD_COMPARE is wired. Existing explicit package annotation stays unchanged. No CREATE EXTENSION, provider/artifact acquisition, network/runtime witness, dependency closure or formal evidence claimed. Output marks actualRuntimeCertified=false and runtimeDependencyClosed=false. This route is the independent packaging operation only; actual runtime use needs matching provider and existing separate authorization.
- #864 + #867 + #869 + #872 prepare 20/180 (136/296 after actual private adoption), this adds 5/180: cumulative **25/180 prepared; 141/296 diagnostic implementation after adoption of all five**. Remaining155 =10 SQL/no adapter needing own implementation +145 adapter rows needing individual review. Staging preparation counts only.

The user must specifically authorize the **five named slots'** fixed Git source `https://github.com/cybertec-postgresql/pgfaceting.git` commit `753be8ee758c775af4c64e7794f8083a5d3960a5` (v0.2.0) and exactly one matching existing pinned SDK in each private Run. This PR itself is not acquisition permission. Until genuine per-slot scope approval, no dispatch. No tools, wheels, WinFlex, curl, provider artifacts, other source, network/runtime tests, or formal output authorized. Required raw existing host SDK receipts (original host Run 51808551945/artifact 17857825772) and actual PGPORT readback (Run 51810712634/artifact 17858506165) may be re-used as the existing prior reference after exact local rehash; the actual SDK is independently verified during the authorized same Run. Run-specific fresh actual preflight and separate genuine approval are mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| pgfaceting\|15 | build-final-pgfaceting-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| pgfaceting\|16 | build-final-pgfaceting-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| pgfaceting\|17 | build-final-pgfaceting-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| pgfaceting\|18 | build-final-pgfaceting-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |
| pgfaceting\|19 | build-final-pgfaceting-pg19-0-private-compare-v1 | sdk-19.json | f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80 |



### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864, then #867, then #869, then #872, then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest all five narrow route packs, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `pgfaceting|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/faceting-build-inputs.py source-reference --slot 'pgfaceting|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'pgfaceting|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'pgfaceting|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=pgfaceting|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_FACETING15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other four majors substitute the matching slot and SDK. 

Actual success: unchanged original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, and new bounded `actualFacetingBuildObservation` indicates exact declared 2 installed SQL/control and 3 documentation member bytes; runtimeDependencyClosed=false. Keep original artifact and locator privately. Only after actual success/cleanup and confirmed queue0 proceed to the next PG version. Failure or an ambiguous record leaves the slot HOLD; retain bounded readback, correct the actual issue only, respect existing new legitimate HEAD/fresh preflight/genuine approval rules; no rerun of an existing attempt or same-HEAD duplicate dispatch. No formal or runtime claim from build-only output.



New offline fixture test: `python -B scripts/final-private-prep/test-faceting-build-inputs.py`. Synthetic source/package fixtures; actual retained candidate LICENSE/README locally checked. Exact source member omission/addition denied, no runtime claim. Local new route and regression results in PR body. New actual Run/approval0/5, formal0/296.