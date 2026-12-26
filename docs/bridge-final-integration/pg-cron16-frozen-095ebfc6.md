# First private diagnostic supply after final candidate freeze: pg_cron|16

**Draft only; no dispatch, no candidate change, no re-approval generation, no NOTICE restart, no merge/signing/publication/formal admission.** Direct input only. This is the first operation of the requested nine-supply series, not a new gate or a proof of connected bridge closure.

Muse supplied frozen private candidate HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`; do not change that ref, recompute/replace its committed recipes, or apply #930 / any staging branch over it. The expected private combined index and recipe were read from [#1033](https://github.com/pgextwin/pgextwin-build-staging/pull/1033), not independently read from the live private checkout. They are the anticipated values to verify against the **actual** frozen tree first:
- index SHA-256 `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- common SHA-256 `43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be` (148 shared; Q3C 35; 296 existing recipes)
- slot recipe `0f1ebaa3df681669e62c834a45537d801a1ae1ea1fabab36f9baf49be43580a8`.

[#938](https://github.com/pgextwin/pgextwin-build-staging/pull/938) describes the earlier #930 staging recipe, not the frozen private candidate; its old frame command omits the required actual source-reference and original WinFlex sidecar. [#956](https://github.com/pgextwin/pgextwin-build-staging/pull/956) and [#965](https://github.com/pgextwin/pgextwin-build-staging/pull/965) provide the correct implementation and input pins; their previously generated worksheets are not live tickets. This one row changes only the operational binding to the final HEAD and combines the actual required commands. Existing #839/#850/#853/#856/#877/#881/#889/#891/#893 remain in use, unchanged.

## Exact six dispatch fields

| input | value |
| --- | --- |
| expected_commit | `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` |
| slot | `pg_cron\|16` |
| mode | `build_compare` |
| allow_pinned_get | `true` (exact same-run Git and SDK only, gated by genuine approval) |
| sdk_preflight | output of existing `pack` from fresh genuine approval; not yet supplied |
| private_input_envelope | original `pack` output with the exact six frame/receipt/approval members; not yet supplied |

Workflow `single-slot-final.yml` (`Private single-slot final diagnostic only`), repository `pgextwin/private-prep`, ref `refs/heads/candidate/final-296-v1`, job `diagnostic`; workflow Git blob `b21d1e412b2610c6b955525b10fd0386bb34e233`, SHA-256 `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`; central attested workflow SHA `c5dbf3c18e7f3bb66862b216b878dd3be5a3d5b627c27de29217f18c983a07dc`. Exact scope `build-final-pg-cron-pg16-16-private-compare-v1`, source intake `SAME_RUN_PINNED_CRON16_SOURCE`.

## Create the private input with the existing programs (Muse only)

Use a read-only local checkout of the exact staging integration #1033 and the real frozen candidate, plus a new **private, outside-checkout** scratch directory. The existing freeze checker checks actual bytes; do not run the old #930 recipe generator or write/commit candidate files. Existing host receipt originals are already known by ID; no raw bytes are included here.

```sh
# CAND = real local checkout of the frozen private candidate
# STG = local staging checkout of exact #1033 HEAD 438a9cf99e1616c7709693615ca9eb21b84b4579
# WORK = fresh private scratch outside both repositories
# LIVE SDK16 ISO WINFLEX APPROVAL = actual private original files, independently obtained by Muse.
HEAD=095ebfc6f48b97d6163b190e1e4e95f8feb2608f
test "$(git -C "$CAND" rev-parse HEAD)" = "$HEAD"
python3 -B "$STG/scripts/verify-bridge-final-integration.py" verify-combined-tree --candidate-dir "$CAND"
python3 -B "$CAND/scripts/final-private-prep/bridge-first-inputs.py" source-reference \
  --slot 'pg_cron|16' --out "$WORK/source-reference.json"
python3 -B "$CAND/scripts/final-private-prep/prepare-seq1-dispatch.py" frame \
  --expected-commit "$HEAD" --slot 'pg_cron|16' --live-preflight "$LIVE" \
  --source-reference "$WORK/source-reference.json" --sdk-receipt "$SDK16" \
  --isolation-receipt "$ISO" --winflex-receipt "$WINFLEX" --out "$WORK/frame"
# STOP before pack until the ACTUAL independent new Muse approval
# binds the raw frame SHA and this exact HEAD, slot, scope and fresh epoch.
python3 -B "$CAND/scripts/final-private-prep/prepare-seq1-dispatch.py" pack \
  --expected-commit "$HEAD" --slot 'pg_cron|16' --inputs "$WORK/frame" \
  --approval "$APPROVAL" --output "$WORK/dispatch.json"
# Only Muse may execute the next command, after queue/readback and genuine approval:
# gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 --json < "$WORK/dispatch.json"
```

Use an actual fresh live observation for the frozen HEAD: private repository ID/visibility, Windows x64, real prior branch count, same-head/workflow/slot prior runs=0, queue=0, secrets/variables/environments=0, candidate not merged, attempt=1, guard reviewed and expected, observed and approval ages -60..900 seconds. Never assert branch_prior_runs zero merely because the slot has not run. The independent genuine ticket is not the unsigned request in the input JSON.

- Source: [citusdata/pg_cron v1.6.8](https://github.com/citusdata/pg_cron/tree/5cedfa472ccc83567aa23ec645925ed8489a7797), commit `5cedfa472ccc83567aa23ec645925ed8489a7797`, exact manifest SHA `cace83c37b8d0f1b54219776e9534c29786f4d5e2077bf32b90d76dfa17b3ae6`. Source reference is only the existing planned fixed Git descriptor, actual source will be verified inside the authorized Run.
- SDK16.16 (378074150B, 21980 ZIP entries; SHA `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`, exact URL in machine input). Prior Host Run 51808551945, artifact 17857825772 raw `sdk-16.json` SHA `88c6ab8ad97b3f0a4dc889abf29da236cf66cda3749318d617afa9be6fb29cba`; original `winflex.json` SHA `db6ddfec5ba761b10bbf2b9a37e09e95600d39dd5edc59e0c0ab7ff51c81fe1e`. Original WinFlex receipt binds the frame, but no WinFlex GET or event member is allowed for cron. Keep that sidecar beside the frame for independent review.
- Actual previous PGPORT isolation original SHA `27dbf54670bb4181dccf2aadd1dfa5270e93aebb817f461c52adbabafd51db49` (never a static design or substitute).
- Actual fresh approval: request scope/flags in JSON (unsigned `approved:false`), current repo ID, actual frame SHA and recorded epoch; actual genuine operator issue and independent raw hash only. Existing pack generates `sdk_preflight` and the private envelope from genuine raw files; no dynamic values guessed.

## Success / stop and custody

Require actual single-slot Run status completed/success on the **same** frozen HEAD, attempt 1, event workflow_dispatch, exact slot/scope/mode, `BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY`, build exit 0, no runtime executed and all existing cleanup true; formal0. Verify real `stage.preflight.guardObservedEpoch` and `sdkPreflight`, approval/frame SHA and `issuedEpoch`, recipe/sdk and actual package byte/hash/install-member roster. Record 10 installed members and actual #590 provider comparison against prior retained roster (not a substitute for new bytes); preserve any differences. Source/toolchain/transport frame pointers are intentionally null under the same-run planned-acquisition route; keep the actual new checkout/SDK/transport observations in `sameRunInputs`. Do not invent a renamed historical source receipt.
Capture untouched Run/artifact metadata and **all three original uploads**: `single-slot-final-<run>-a1` combined pair, `single-slot-final-readback-<run>-a1` sole readback, `single-slot-final-package-<run>-a1` separate package. Use existing #965 `scripts/bridge-original-handoff.py triplet` to compare independently observed raw outer IDs/digests and both raw members; then preserve original dispatch input, genuine approval raw/independent SHA, frame, prior SDK16 and PGPORT/WinFlex originals, source/notice reference and Run locator for the next input. No public upload or re-wrapping. No real new receipt currently exists.

Only with this actual successful original supply can **dispatch supply 0/9 → 1/9** be recorded. The existing #592 local-only connected-readback route has a different input/scope and zero prior-run scoped-ref semantics (#956/#965); do not reinterpret this same-run diagnostic as a valid #592 local-only frame or guarantee unchanged #622/#662 acceptance. Connected bridge remains 0/28 until actual reviewer acceptance; formal0/296. On any mismatch or failure: stop and report actual phase/Run, retain all evidence; no candidate HEAD change, no repeat on already used same HEAD/slot or attempt 2 and no relaxed gate. Do not resume NOTICE.
