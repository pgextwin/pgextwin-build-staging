# Execute the existing 28-edge dependency bridge review

**Executable implementation proposal only.** No build, network, extraction, install, PostgreSQL, signing, dispatch, release, formal binding or merge. Central diagnosis 296/296, repair pending 0, formal 0/296. Actual final dependency 0/28: **no new final provider or runtime package exists**. This is not an additional readiness audit and is independent of #618's single BUILD_COMPARE reviewer and Gemini's NOTICE work.

## What the new entry does
`scripts/review-dependency-bridge-batch.py` executes the exact reviewed algorithms from #590 (provider outer/inner/member and raw SDK verifier) and #598 (bounded consumer receipt, same-major before/after, selected SDK, module and cleanup comparator). It also verifies the exact 28 unique keys of #603. One input provider package per slot is actually read and its canonical map shared across all downstream consumers, not separately picked for each edge. A missing real provider cannot be closed by the lock's expected bytes. Historical old and future actual-final modes are separate. A prospective final-mode review additionally joins the existing actual #618 independently reviewed producer result to its original readback and genuine approval bytes, verifies it against the shared provider package, and joins the exact producer tuple to the original #598 consumer frame. For pgfr_record the consumer's own package must match the shared provider. SDK receipts are shared by PG version. No duplicate implementation of the runtime comparison algorithm, additional suite, or new approval gate. Existing #592 actual private approval/route/host preflight and independent actual producer/SDK/consumer identity remain needed; this tool does not create or authenticate approvals by itself.

The public input files are read as exact bytes and SHA-pinned before code execution:
| File basename | Exact reviewed source HEAD |
|---|---|
| compare-final-dependency-inputs.py, provider-sdk-lock.json | #590 `f8628c8237863dceb09a3be853a0b950a2a1cda9` |
| compose-host-and-bridge-receipts.py, receipt-composition-lock.json | #598 `a3faaea15c1f3f23712eda054bef3a9a62c7d0c6` |
| dependency-edges-28.json | #603 `a18617601e8c1fef3e94ab1bee3d016d5b37b185` |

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
1. `providers` same 12 keys. Each object: `package` actual new inner ZIP path, `producerReadback` exact raw original producer readback JSON path, `producerApproval` exact true producer approval JSON path, `producerReview` actual already independently reviewed #618 output JSON path and `genuineApprovalSha256` independent Muse physical rehash. Both raw files are privately read, not published. Every producer's #618 output, package inner/roster, real readback and real approval are joined to one shared tuple. Never substitute the historical ZIP or a fabricated #618 outcome. #618 remains the independent build-result reviewer; authenticating its real execution and reviewing recipe/source/host are not replaced here.
2. `sdkReceipts` PG15–18: real existing #598 Windows static local SDK intake receipt JSON path. The shared whole SDK/selected map/core member evidence is bound to the exact per-version host original. Trust/ACL/isolation and transport remain separately proved under existing preflight.
3. `consumers` same 12 keys. Each object: `readback` actual bounded private runtime outer ZIP; `identity` existing #598 independent actual Run/head/attempt/outer size/SHA locator JSON; `frame` original exact #592 private frame JSON; `approval` genuine actual runtime approval JSON; `genuineApprovalSha256` Muse's actual original rehash; `package` path to this consumer's actual new inner ZIP. Use actual private input/output evidence, never a stale receipt or reconstructed source hash. Runtime approval rehash, shared producer tuple + raw SDK receipt, actual own package and #598 before/after maps and module/cleanup are joined. Same-major input absent or incomplete is HOLD; scopes where existing #598 returns member-map-only/review-scope-separate stay HOLD for the existing runtime review.

Output: exactly 28 unique edge records and their results. `ACTUAL_EDGE_REVIEWABLE_NOT_FORMAL` means the matching *reviewable runtime component evidence* is present; it is not a formal or independent upstream/host/recipe certification. `HOLD_ACTUAL_FINAL_EDGE` or `HOLD_EXISTING_RUNTIME_SCOPE_REVIEW` routes the incomplete component to the existing owner/standard procedure. Neither a same byte comparison nor a static intake receipt is final admission. Future mode returns nonzero for incomplete 28, and always reports formalBindingCount=0. The successful actual-final path has not been exercised as actual inputs do not yet exist. The empty/wrong-original negative cases were executed, not treated as final outcomes.

## Exact missing inputs / unchanged counters
- Raw SDKs for PG15.20-4 / 16.16-4 / 17.12-4 / 18.7-4: four exact EDB archive byte identities in #590/#598. Actual host admissions still 0/9 shared (five SDK incl PG19, remaining original tools/source); these four serve eight selected edges, not eight new SDK requests. PG19 is outside these 28 edges.
- Twelve actual new provider package/producer receipt/true approval/#618-result tuples: cron4, partman4, record4. Twelve actual consumer final package+independent runtime receipt+frame+true approval tuples: record4/analyze4/timeseries4. The four record packages overlap producer and consumer sets (not 24 distinct packages). The eight timeseries historical map omissions require actual provider member before/after maps in the existing Policy A 1/3 bounded runtime scope, not a recreated old readback or two extra full suites.
- The actual standard private build/witness route, private candidate and effective recipes, ordinary host/transport/ACL/isolated runtime and actual independent true approvals/cleanup are existing prerequisites. No standard dispatch target added. Actual final reviewable edges stay 0/28, formal 0/296, independent preparation 28/28 (no recounted new completion); no automatic dispatch, signing, publishing or merge.

