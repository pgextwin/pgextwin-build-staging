# Q3C source / finalized DLL byte-join cross-review — NO-GO

Narrow correction stacked on [#602](https://github.com/pgextwin/pgextwin-build-staging/pull/602) `6b0c7f786a6da85c2b12d7a3aec85a08b19069e3`. Layout helper/lock remain exactly [#600](https://github.com/pgextwin/pgextwin-build-staging/pull/600) `ac892c756b8157aa775f3ab55d88ac9d42d98e30`. No external source/raw acquisition, workflow, build, dispatch, formal admission, publication, merge or signing. Every variant was an in-memory layout of already-retained fixtures only, not an actual altered release or compiler output.

## Actual independent verification

The five public input Git blobs were reconstructed and independently rehashed. All five genuine retained old PG15–19 original ZIPs, inner packages and nested historical source packs passed the exact #600 whole-byte/member locks, then the five positive simulated byte joins passed. No genuine original file was modified.

| | Actual previous helper | Corrected helper |
|---|---:|---:|
| Normal retained fixture comparisons | 5/5 | 5/5 |
| Negative comparisons | 15/22 rejected | 26/26 rejected |
| Incorrect accepts | 7 | 0 |

Three missing comparisons reproduced on real retained-layout variants: **exact declared install roster** (4 cases), **upstream README equality** (1), and **embedded PACKAGE-INFO.json same-PG slot identity** (2). Existing #600 layout has exactly 20 SQL + one control + one DLL and maps the root upstream README to the corresponding-source member. #602's correct byte comparison of built/installed/final DLL alone could also agree on a whole different-PG package and its corresponding DLL roles: that is not a same-slot result. The correction uses existing expected data (declared install targets case-insensitively identified, exact spelling and set; original README; current slot major), not a new approval or receipt gate. It leaves the #600 source-only helper unchanged.

Existing checks still reject mismatched generated source, previous nested source, changed source-member bytes, checkpoint/slot/frame/control lock, changed built/installed/final DLL, swapped SQL, control/NOTICE/COPYING, and missing source. Correction does not claim proof of actual compiler invocation or ownership. If all roles and metadata were only apparent values, byte equality cannot establish true compilation; the existing trusted private compiler/run/SDK/ownership evidence remains required.

See [adversarial-results.json](adversarial-results.json). Four prior documented #602 regressions not rerun in the previous-helper count were included in the corrected 26 negative cases; `null` means not independently replayed on the previous helper this batch. All test mutations and ZIP reconstruction were in memory. The test body was executed in the read-only workspace with supplied exact public source and local retained original inputs; the persisted CLI wrapper and helper passed Python compile/AST checks (2/2). No actual final producer or trusted Windows route ran.

## Reproduce on the authorized private fixture workspace

Use the new `docs/q3c-same-build-source-byte-join-v1/test-adversarial-byte-join.py` with the same six arguments as #602's `test-retained-layout.py`: private candidate/retained roots, exact #600 scripts/lock/notice, and this draft's corrected `scripts/q3c-source-byte-join.py`. It verifies the public #600 Git blob inputs, uses existing retained originals, prints only bounded comparison metadata, and exits nonzero if any test verdict differs. The accepted baseline cases are layout comparisons only; no approval file or new compiler invocation is fabricated.

Standard-route control still HOLD (both files absent). True final same-build Q3C source packs 0/5, no actual Windows compile or runtime, diagnostics 296/296, repair pending 0, formal 0/296. #634/#635 and other lanes unchanged.
