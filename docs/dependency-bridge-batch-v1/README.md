# Execute the existing 28-edge dependency bridge review

**Executable implementation proposal only.** No build, network, extraction, install, PostgreSQL, signing, dispatch, release, formal binding or merge. Central diagnosis 296/296, repair pending 0, formal 0/296. Actual final dependency 0/28: **no new final provider or runtime package exists**. This is not an additional readiness audit. Final mode connects the corrected #622 single BUILD_COMPARE reviewer directly; the NOTICE and other validator lanes remain separate.

## What the new entry does
`scripts/review-dependency-bridge-batch.py` executes the exact reviewed algorithms from #590 (provider outer/inner/member and raw SDK verifier) and #598 (bounded consumer receipt, same-major before/after, selected SDK, module and cleanup comparator), plus #626's strict wire-type and original receipt consistency corrections. It also verifies the exact 28 unique keys of #603. The connected final entry directly executes the exact corrected #622 single BUILD_COMPARE review from actual raw producer inputs, then reads the exact reviewed sole readback member in memory. A caller-provided old producer summary cannot authorize an actual edge. One already reviewed shared provider package, original readback/approval tuple and shared same-major SDK receipt is joined to all downstream inputs. #622's original current route, guards, source/recipe/host and approval criteria are reused unchanged; no new gate. Missing real provider or runtime map remains HOLD, historical old and future actual-final modes separate.

The public input files are read as exact bytes and SHA-pinned before code execution:
| File basename | Exact reviewed source HEAD |
|---|---|
| compare-final-dependency-inputs.py, provider-sdk-lock.json | #590 `f8628c8237863dceb09a3be853a0b950a2a1cda9` |
| compose-host-and-bridge-receipts.py, receipt-composition-lock.json | #598 `a3faaea15c1f3f23712eda054bef3a9a62c7d0c6` |
| dependency-edges-28.json | #603 `a18617601e8c1fef3e94ab1bee3d016d5b37b185` |
| review-final-private-build-output.py (final mode only) | #622 `a18792d41af0c0b9d10dd35a1a6db35dfab31a45` |
| prepare-final-candidate-frame.py, slot-plan.json (final mode only) | #592 `89260da2c252a10462057d470e818f8e49f64816` |
| compare-final-install-roster.py, retained-install-lock.json (final mode only) | #586 `7d9a818f2bfaf4a9be47b66656069d2820dede88` |

The caller can place those exact five public files in a private local read-only directory. No new original/source/SDK GET. The inputs map is private and supplies explicit absolute local regular paths; no discovery or raw content export. Unknown keys/duplicate JSON/nonfinite values are rejected. The helper prints bounded JSON (no local paths, raw bodies, approvals, or secret material). No new workflow.

## Historical mode: actual retained data
```
python scripts/review-dependency-bridge-batch.py --reviewed-inputs <absolute-directory> --mode historical --files <private-local-map.json>
```
The map has exactly three objects:
- `providers`: keys pg_cron|15–18, pg_partman|15–18, pgfr_record|15–18, each points to the exact retained provider outer ZIP.
- `consumers`: pgfr_record|15–18, pgfr_analyze|15–18, timeseries|15–18, each points to the exact retained historical bounded readback ZIP.
- `sdkArchives`: optional available exact raw SDK archive paths, keys "15" through "18". Missing objects remain visibly HOLD; do not pass a provider archive or synthesize an SDK. Historical status can describe receipt member observations with raw SDK missing, never count missing raw as an archive join.

Run this optional actual-input reproduction/negative suite with the same local exact map and source directory:
```
python docs/dependency-bridge-batch-v1/test-offline.py --script <absolute-script-path> --reviewed-inputs <absolute-directory> --historical-files <private-local-map.json>
```
Actual executions of both entry functions against retained local inputs, Python 3.12.16:
- 12/12 actual provider original outer and inner SHA/size/roster and **464/464 install members**; 12/12 exact historical bounded consumer readback ZIP/run/head/attempt, scope and cleanup.
- 12/20 actual historical central provider + consumer before/after member joins (4 cron→record, 8 cron/record→analyze). **8/20 unresolved historical individual provider maps**: timeseries PG15–18 cron+partman before/after maps absent, even though all eight retained provider packages were read. Don't infer a runtime join from the expected map.
- 8/8 historical selected SDK runtime member/module witnesses observed across record/analyze PG15–18, but **whole SDK actual archive 0/4 and SDK complete historical raw/runtime joins 0/8**. Earlier repeated observations are not fresh raw SDK reads. Ordinary timeseries libpq/SDK witness 4/4 is outside 28.
- 11/11 negative denials (actual wrong cross-PG provider/readback, absent actual provider/readback, genuine provider ZIP substituted as SDK or SDK receipt, unknown slot, duplicate JSON, absent final inputs, old provider substituted for new producer, mutated lock). Tests use actual already held files and missing-input cases, no synthesized positive final evidence. See `offline-results.json`. No raw/private original, local path, or approval content included here.

## Actual-final mode: private result after authorized single-slot runs
```
python scripts/review-dependency-bridge-batch.py --reviewed-inputs <absolute-directory> --mode final --files <private-local-map.json>
```
Map fields (no generated example actual values):
1. `providers` same 12 keys. Each object contains `package` actual new inner ZIP path, `producerReadbackZip` exact actual bounded producer artifact ZIP path, `producerApproval` exact original true producer approval JSON path, `producerFrame` exact original #592 BUILD_COMPARE frame, `producerRunRecord` independent actual private Run metadata path in the existing #622 format, `genuineApprovalSha256` Muse's independent actual original rehash, and `receiptFiles` map of the existing #622 bound receipt roles (`reviewed_workflow`, `source`, `toolchain`, `transport`, `isolation`, `winflex`) to actual absolute local original paths. Do **not** pass the old `producerReview` summary or separately copied raw `producerReadback` JSON: the corrected #622 review runs against the exact supplied artifact, and its original member bytes/hash and producer approval are reused in memory. The existing four record→cron build dependencies are satisfied from the same previously reviewed map, never re-picked. Use the shared SDK receipt map below for both producer and consumer; distinct receipt SHA even for the same archive must not be silently substituted. #622 private route/actual approval/host/source/recipe evidence remains mandatory as already defined. No actual build or final asset is generated by this tool.
2. `sdkReceipts` PG15–18: real existing #598 Windows static local SDK intake receipt JSON path. The same exact receipt bytes are used by all same-major producer and consumer reviews. The shared whole SDK/selected map/core member evidence is bound to the exact per-version host original. Trust/ACL/isolation and transport remain separately proved under existing preflight.
3. `consumers` same 12 keys. Each object: `readback` actual bounded private runtime outer ZIP; `identity` existing #598 independent actual Run/head/attempt/outer size/SHA locator JSON; `frame` original exact #592 private frame JSON; `approval` genuine actual runtime approval JSON; `genuineApprovalSha256` Muse's actual original rehash; `package` path to this consumer's actual new inner ZIP. Use actual private input/output evidence, never a stale receipt or reconstructed source hash. Runtime approval rehash, shared producer tuple + raw SDK receipt, actual own package and #598 before/after maps and module/cleanup are joined. Same-major input absent or incomplete is HOLD; scopes where existing #598 returns member-map-only/review-scope-separate stay HOLD for the existing runtime review.

Output: exactly 28 unique edge records and their results. `ACTUAL_EDGE_REVIEWABLE_NOT_FORMAL` means the matching *reviewable runtime component evidence* is present; it is not a formal or independent upstream/host/recipe certification. `HOLD_ACTUAL_FINAL_EDGE` or `HOLD_EXISTING_RUNTIME_SCOPE_REVIEW` routes the incomplete component to the existing owner/standard procedure. Neither a same byte comparison nor a static intake receipt is final admission. Future mode returns nonzero for incomplete 28, and always reports formalBindingCount=0. The successful actual-final path has not been exercised as actual inputs do not yet exist. The empty/wrong-original negative cases were executed, not treated as final outcomes.

## Exact missing inputs / unchanged counters
- Raw SDKs for PG15.20-4 / 16.16-4 / 17.12-4 / 18.7-4: four exact EDB archive byte identities in #590/#598. Actual host admissions still 0/9 shared (five SDK incl PG19, remaining original tools/source); these four serve eight selected edges, not eight new SDK requests. PG19 is outside these 28 edges.
- Twelve actual new provider package/producer readback ZIP/true approval/original frame/actual Run metadata and existing bound source/toolchain/host receipt tuples (corrected #622 review executed directly): cron4, partman4, record4. Twelve actual consumer final package+independent runtime receipt+frame+true approval tuples: record4/analyze4/timeseries4. The four record packages overlap producer and consumer sets (not 24 distinct packages). The eight timeseries historical map omissions require actual provider member before/after maps in the existing Policy A 1/3 bounded runtime scope, not a recreated old readback or two extra full suites.
- The actual standard private build/witness route, private candidate and effective recipes, ordinary host/transport/ACL/isolated runtime and actual independent true approvals/cleanup are existing prerequisites. No standard dispatch target added. Actual final reviewable edges stay 0/28, formal 0/296, independent preparation 28/28 (no recounted new completion); no automatic dispatch, signing, publishing or merge.



## Connected-review correction on top of #626
The new entry pins and calls #622 itself. For final mode include the five existing exact public build-review input files above (one corrected reviewer and the four #592/#586 donor files), in addition to the previous five. Historical mode still consumes only its existing five files. The legacy summary parser remains only for recorded earlier boundary tests; without a connected reviewer actual producer slots are HOLD. There is no valid summary-only final path.
Executed offline: actual frozen graph 12 shared producer rows and four dependencies; five fixture-only denials (unconnected old summary, old reviewer pin, static PGPORT isolation through actual #622 code, changed shared SDK receipt SHA, missing same-major producer dependency); a synthetic connected provider fixture produced the exact original readback/approval/package tuple in memory and was reviewed once on repeated request. The same old #618 fixture suite 37 syntactic build reviews, 26 negatives and 8 bridge-as-build denials passed on corrected #622. All 37 retained build comparisons/899 members and the 12 provider/464 members/12 runtime old originals were actually re-read in this turn; old #626 type corrections30/30 and prior bridge negatives11/11 remain. No actual final positive producer/runtime/host result. See connected-offline-results.json.
Reproduction of the connected fixture suite: `python docs/dependency-bridge-batch-v1/test-connected-producer-bridge.py --connected-script <absolute-current-script> --reviewed-inputs <absolute-directory> --old-618-script <exact-618-script> --fixture-618-script <exact-618-test-offline.py>`. The original old fixtures remain synthetic and do not create actual approval/output. No private evidence path or output committed.
