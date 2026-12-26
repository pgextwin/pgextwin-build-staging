# Five exact ordinary pg_jobmon private BUILD_COMPARE slots

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO PUBLISH / NO SIGN.** Exact #875 base. This connects only the pg_jobmon parts of #750 (HEAD `e5b2152eaffd8165db814843a2fc558590d439ae`, PG15–18) and #751 (HEAD `a9229f67cee171535e06ecbc5e5c26ec4aa35116`, PG19). #592 ordinary ordinals122–126. Other rows and all preceding #864/#867/#869/#872/#874/#875 and bridge #856 remain unaffected. No acquisition authority or actual private admission implied.

## Fixed route and candidate pins

- PG15→16→17→18→19, selected private retained candidate `extension.json` 8662 B / SHA-256 `f3077be7f0cdb82d31c892ea8790136292c14d832f6e105f621816629e45563b` exactly matches existing #750/#751 pinned manifest. This selected manifest is not present at the equivalent staging root path; no private manifest bytes are published. SQL-only/no adapter. Source `omniti-labs/pg_jobmon` v1.4.1 commit `1fcf19de54fa7a0293b83c02044f7766fae80416`.
- Actual retained candidate LICENSE `licenses/LICENSE` 946 B / SHA-256 `233d746b75c78aadd71322d714dc1863c87da6cb7463113855e7faf3da57093a`, packaging README501 B / `215c4682181d387afcdd1a0b3502455e51e33e07d7a10ce9c16257ad2583e813`, fixed packaging-generated SQL `generated/pg_jobmon--1.4.1.sql` 32,526 B / `ebcf68b134893453e468dce3675b74c827b7750c95e9b68d7a3156263d61b189`. Generated SQL pin matches old diagnostic #162, other old #373/#384/#385/#386 document all 29 install members and retained generated source. Old material is not a new runtime/build receipt.
- Exact same-run Git roster binds source control and all 27 declared upstream upgrade SQL files, plus the **existing selected candidate-generated** install SQL (29 total install); actual license range from upstream README's fixed `Copyright (c) 2015-2018` marker through EOF must match candidate license bytes (same existing license verifier semantics). Full verified source README is `UPSTREAM-README.md`, plus LICENSE and packaging README. No new generation or claim of independently regenerated upstream SQL; result explicitly `upstreamRegenerationCertified=false`. No private generated SQL or license bytes copied into public draft.
- **Runtime dependency dblink from same SDK remains separately required, unclosed.** No CREATE EXTENSION, loading, dblink connection, runtime or provider acquisition. BUILD_COMPARE only, actualRuntimeCertified=false and runtimeDependencyClosed=false. Existing runtime acceptance requirements unchanged.
- #864 + #867 + #869 + #872 + #874 + #875 prepare 30/180 (146/296 implementation after real adoption). This adds 5/180 → cumulative **35/180 prepared, 151/296 diagnostic implementation after adoption of all seven**. Remaining145 are adapter routes; none are admitted or assumed supply-ready. The next candidate for separate review is safeupdate five slots (#789/#790, ordinals257–261), an existing single-native-C adapter with fixed direct MSVC compile/link/export verification and selected manifest requiring one DLL plus notices (no network fetch inside its retained adapter). New native build/output and scope still require their own review; this PR makes no changes to safeupdate.

The user must specifically authorize the **five named slots'** fixed Git source `https://github.com/omniti-labs/pg_jobmon.git` commit `1fcf19de54fa7a0293b83c02044f7766fae80416` (v1.4.1) and exactly one matching existing pinned SDK in each private Run. This PR itself is not acquisition permission. Until genuine per-slot scope approval, no dispatch. No tools, wheels, WinFlex, curl, provider artifacts, other source, network/runtime tests, or formal output authorized. Required raw existing host SDK receipts (original host Run 51808551945/artifact 17857825772) and actual PGPORT readback (Run 51810712634/artifact 17858506165) may be re-used as the existing prior reference after exact local rehash; the actual SDK is independently verified during the authorized same Run. Run-specific fresh actual preflight and separate genuine approval are mandatory.

| Slot | Scope | Prior SDK receipt | SDK SHA-256 |
|---|---|---|---|
| pg_jobmon\|15 | build-final-pg-jobmon-pg15-20-private-compare-v1 | sdk-15.json | 7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911 |
| pg_jobmon\|16 | build-final-pg-jobmon-pg16-16-private-compare-v1 | sdk-16.json | 0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96 |
| pg_jobmon\|17 | build-final-pg-jobmon-pg17-12-private-compare-v1 | sdk-17.json | a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08 |
| pg_jobmon\|18 | build-final-pg-jobmon-pg18-7-private-compare-v1 | sdk-18.json | c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347 |
| pg_jobmon\|19 | build-final-pg-jobmon-pg19-0-private-compare-v1 | sdk-19.json | f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80 |



### Adoption and dispatch preparation

After active private batch/queue0 and already instructed #842→#847→#850→#853 / #856, apply #864, then #867, then #869, then #872, then #874, then #875, then this delta, keeping actual #829/#834 private semantic changes, actual NOTICE independent wave and removal of external acquisition. Apply only new hunks in existing route files and new helper/test; no full old staging wrapper overwrite. Retest all seven narrow route packs, update actual shared roster for added code/tests, rehash all 296 effective recipes, check new real private HEAD. We have not independently read the live private candidate tree, so no predicted SHA or current execution admission.

Existing private workflow `.github/workflows/single-slot-final.yml`, ref `candidate/final-296-v1`, actual new HEAD. First canary `pg_jobmon|15`, attempt 1, existing same-HEAD/workflow/slot history zero and queue0, actual preflight/true approval within 900s. After adoption:
```sh
python scripts/final-private-prep/jobmon-build-inputs.py source-reference --slot 'pg_jobmon|15' --out /private/source-reference.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame \
  --slot 'pg_jobmon|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --live-preflight /private/fresh-live.json --source-reference /private/source-reference.json \
  --sdk-receipt /private/sdk-15.json --isolation-receipt /private/pgport-readback.json --out /private/new-frame
# Muse independently issues the true fresh private approval against the actual frame SHA.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack \
  --slot 'pg_jobmon|15' --expected-commit "$ACTUAL_PRIVATE_HEAD" \
  --inputs /private/new-frame --approval /private/actual-genuine-approval.json --output /private/new-dispatch.json
# Only Muse, after explicit slot acquisition authorization:
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < /private/new-dispatch.json
```
Six exact workflow inputs: actual `expected_commit`, `slot=pg_jobmon|15`, `mode=build_compare`, `allow_pinned_get=true`, actual fresh `sdk_preflight`, exact private `private_input_envelope` (both emitted by existing pack). Genuine ticket: existing fields, `source_intake_mode=SAME_RUN_PINNED_JOBMON15_SOURCE`, exact Git URL/commit and same-major SDK URL/hash, `allow_pinned_get=true`, `allow_pinned_source_get=true`, no other acquisition flags; `allow_pinned_winflex_get=false`, `private_dispatch_inputs_only=true`, `private_diagnostic_output_only=true`, `no_other_external_get_or_public_output=true`, `no_formal_actions=true`, exact repository/actual HEAD/ref/frame SHA, `approved=true`, recorded epoch, attempt1. The generated frame is not a genuine approval. Use actual approved data only. Other four majors substitute the matching slot and SDK. 

Actual success: unchanged original private artifact `readback.json + unsigned-inner.zip`, actual Run/reviewed commit/SDK/approval/recipe, buildExit0, normal cleanup, formal0, and new bounded `actualJobmonBuildObservation` indicates exact declared 29 installed SQL/control and 3 documentary member bytes; retained generated SQL exact; upstreamRegenerationCertified=false; runtimeDependencyClosed=false. Keep original artifact and locator privately. Only after actual success/cleanup and confirmed queue0 proceed to the next PG version. Failure or an ambiguous record leaves the slot HOLD; retain bounded readback, correct the actual issue only, respect existing new legitimate HEAD/fresh preflight/genuine approval rules; no rerun of an existing attempt or same-HEAD duplicate dispatch. No formal or runtime claim from build-only output.



New offline fixture test: `python -B scripts/final-private-prep/test-jobmon-build-inputs.py`. Synthetic upstream source/package fixtures using local real retained candidate LICENSE/README/generated SQL, wrong marker and generated member bytes rejected. No actual new Git/SDK/Windows/Run/true approval. Formal0/296, new Run/approval0/5.