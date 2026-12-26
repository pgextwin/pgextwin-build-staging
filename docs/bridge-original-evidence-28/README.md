# Bridge review with original private evidence

**0/28 closed → 0/28 closed.** All 28 edges now have matching historical dispatch, approval, frame and receipt references. None is one input away from formal closure. The diagnostic count stays 28/28 and formal inclusion stays 0/296.

| Consumer on PG15–18 | Edges open | Consumer ZIP evidence | Connected #662 inputs supplied |
|---|---:|---|---|
| pgfr_record | 8 | Four original record build ZIPs rehashed | Four runtime entries |
| pgfr_analyze | 12 | Four same-Run hashes only, ZIPs deleted | None |
| timeseries | 8 | Four same-Run hashes only, ZIPs deleted | None |

## Read one edge

[edges.csv](edges.csv) uses #714 numbering and the exact #603 key. Look up both Run IDs as string keys in [evidence.json](evidence.json) under `runs`. Each entry binds artifact ID, HEAD, outer, readback, package, recipe, original dispatch, frame, separately rehashed approval, workflow, receipt and roster digests. The SDK source is `host` with `host.receipts[major]`. Its ZIP digest comes from host intake. The common PGPORT original is `isolation`. Hashes are SHA-256 except the Git workflow blob.

For edge 1, Run 51837430921 consumed cron Run 51828331539. Its own package came from record Run 51833359719. The descriptor in that record build also binds the same cron Run. Edge 2 uses the same two builds and runtime, plus the PG16 receipt from Run 51808551945. Both rows remain open.

Each row names **one next input** and its supplier. On a central edge it is the indicated producer output. On a selected SDK edge the SDK receipt passed, so the next input concerns the consumer's own package. `neededBuilds` is the complete shared provider set still held by #662. The common prerequisites below also apply. Do not count repeated references as separate operations. `packet856Order` maps 21 keys to [#856](https://github.com/pgextwin/pgextwin-build-staging/pull/856) and its nine runtime operations. The seven PG16 rows are outside that packet.

## What changed since #873

Muse matched the retained private records to the [#814 receipt index and maps](https://github.com/pgextwin/pgextwin-build-staging/tree/07af4cf7bf57c325527e4f9f7c4bf74f86922694/docs/step4-bridge-package-readback) by exact bytes and key. All 24 separate original approval files matched their dispatch copies, frame digests, scope, slot, HEAD, attempt, issue time and readback approval digests. All 24 workflow files at the eight historical HEADs matched both raw SHA and Git blob. Each frame binds its actual SDK receipt and the original PGPORT readback. The 20 central grants and descriptors matched the producer locations, ZIPs, readbacks and approval hashes. The four record own-package references and four cron inputs to record builds also matched. All eight SDK edges matched the selected roster in the frame and #814 before/after observations.

The tickets authorize private diagnostics only. Their pinned-GET scope differs from the local-only fields required by the reviewed #592/#598 helpers. The historical correspondence is resolved. No ticket was reissued, combined into a synthetic approval hash or carried forward to a different Run.

## Validation on the original bytes

[validation.json](validation.json) pins the scripts, public inputs, output hashes and results. For private replay use [#839](https://github.com/pgextwin/pgextwin-build-staging/tree/4dafefd03531e300a71f73d874cbbc1da680fe99/docs/step4-bridge-package-readback) with the original sidecars. Select each dispatch by the separate approval file digest and verify its envelope. Obtain the workflow at the Run HEAD. Producer observations use GitHub Run start and artifact metadata, runtime observations use #814. PG16 bundle SHA-256 was `8bc879485197f58b78eeb83d5ad77882435cbb565a57e2c632d7704d5289d314`. The other groups used private transport bundles of the six intact Actions ZIPs each. No Actions ZIP was rewritten.

* **#839** matched 24/24 original outers, 24/24 dispatches and 24/24 independent approval rehashes. Union the four disjoint per-major input maps by slot and SDK major. Only 12 producers, four record consumers and four SDK receipts were materializable for connected review.
* **[#662](https://github.com/pgextwin/pgextwin-build-staging/blob/97a9ebc02d70d5c54a590ae39ce1c11092221faa/scripts/review-dependency-bridge-batch.py)** ran in final mode with the original pinned #603 bytes and connected #622. Exit 2. Four SDK receipts exact, 12 providers held, 12 consumers held, 28 `HOLD_ACTUAL_FINAL_EDGE`, zero reviewable. A successful SDK receipt alone cannot clear a held consumer.
* **Direct component checks** isolate conditions masked by the provider hold. [#622 review](https://github.com/pgextwin/pgextwin-build-staging/blob/a18792d41af0c0b9d10dd35a1a6db35dfab31a45/scripts/review-final-private-build-output.py) returned `SOLE_BOUNDED_READBACK_REQUIRED` on 12/12 original producer pairs. #662 runtime approval numeric checks passed 12/12. Strict receipt checks passed eight and encountered missing `stage.derivedLibpqZipMember` on four timeseries receipts. All 12 runtime frame checks stopped at missing `host.winflex_archive_bytes`. This is separate from the connected CLI result.
* **[#635](https://github.com/pgextwin/pgextwin-build-staging/blob/9963087b9a037fbed20fe58fdb712f3711d90c45/scripts/validate-dependency-supply-28-closure.py)** ran on the #814 diagnostic copy and nine unchanged companions. Exit 0, static graph valid, 28 actual holds, zero complete. Its final approval fields remain empty on 20 central and eight SDK edges. The historical grants cannot satisfy the connected final contract. Formal count zero and the implementation hold remain on all 28.

## Remaining inputs and owners

1. **dot, candidate workflow.** Demonstrate original producer evidence accepted unchanged by #622 and #662. The current outer contains both readback and inner ZIP. Both reviewers require a sole readback with package supplied separately. Supply runtime frames and receipts compatible with the pinned WinFlex, source, toolchain, isolation, transport, SDK and approval requirements. Same-Run null pointers cannot supply missing bound files. Preserve #842 and integrate #847 then #850 with Muse, refresh the effective recipes and use #853 for the handoff. At candidate `3525b403ee04f0a4150b42670fbd0a0f23b75715`, [#873](https://github.com/pgextwin/pgextwin-build-staging/pull/873) still applies. Those changes alone do not demonstrate compatibility.
2. **Muse, authorized bridge lane.** Supply original accepted build pairs for cron, record and partman at each major. All 12 historical build readbacks lack both `stage.preflight.guardObservedEpoch` and `stage.preflight.sdkPreflight`, including PG16 Runs 51828331539, 51833359719 and 51831527929. Each chosen package needs its own matching runtime, frame, workflow, observations, receipts and genuine scoped approvals. A different Run cannot fill a historical gap.
3. **Muse, authorized bridge lane, with dot for output retention.** Supply eight retained analyze/timeseries own packages with matching runtime evidence, including the four real timeseries libpq member observations. #662 also expects separate own-producer readback and approval proof. Retention alone cannot satisfy that check. The #842 projection leaves the original four receipts unchanged.
4. **Owner.** Timeseries Policy A covers basic_usage only (1/3) and awaits a decision. Formal scope and inclusion remain separate decisions. No dispatch, merge, publication, signing or formal action was performed.
