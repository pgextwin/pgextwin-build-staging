# Bridge frame preparation for PG15–18

**Revision note.** The four-file overlay and test failure below describe #956. For this branch use the [six-file overlay and scoped inputs](../bridge-scoped-inputs/README.md). The refresh script here includes the roster correction and the timeseries probe.

**Hold.** Formal closure stays 0/28 and formal inclusion stays 0/296. This adds zero dispatch-ready edges. It covers the same 12 builds and 12 witnesses as the existing diagnostic graph. It grants no approval or workflow permission.

## Which bytes to use

The base is [#930](https://github.com/pgextwin/pgextwin-build-staging/pull/930) at `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`. It contains #842, #847, #850, #926 and #929. Both attested workflow files already match the private candidate byte for byte. They retain the combined diagnostic artifact and also upload the readback and package separately.

The private candidate at `1717da22717ab975c63577262c63861d34a1b4c1` already verified against its 35 Q3C pins, 148 shared files and 296 recipes. Its driver SHA-256 is `2e820dc6de8758c474454fccb4abd72913fea3cec337fa00afd3c36d9b7d34c8`. The public driver at #930 hashes to `d1522df813dbce6686108e2b351a3dbe6bc58f704c52b1e6fffa7cd1cfe2e243`. Keep the private driver and roster intact.

To reproduce the offline calculation from a clean private base, use a fresh output file outside staging.

```sh
python3 scripts/refresh-bridge-private-recipes.py \
  --private-base "$PRIVATE_BASE" --private-out "$SCRATCH/effective-recipes.json"
```

For local rehearsal only, pair the output with the four files under `scripts/final-private-prep` changed here in a disposable private copy. The original four files matched both bases. The index retains all 148 shared entries and recomputes all 296 recipes over the private material. The offline common SHA-256 is `e03d151819f1eb17838437e7621543eec1402de1db1a08e5404208b4e905efb2`. The index hashes to `4c52ab5e8971d8aa7d3e59b92214b48380d23119509d78a3e2d60b986bca1053`. No private index is included here. The ten-file #930 projection has a different purpose. Inputs pinned to #930 or the live private head stay pinned there.

## Same-run diagnostic preparation

Supply the original `winflex.json` using `--winflex-receipt` or `PGEXTWIN_BRIDGE_WINFLEX_RECEIPT` on these frame paths.

| Path | Slots per major | Edges as consumer |
| --- | --- | ---: |
| prepare-seq1-dispatch.py | pg_cron, pg_partman, pgfr_record builds | — |
| record16-runtime.py | pgfr_record | 8 |
| analyze-runtime.py | pgfr_analyze | 12 |
| timeseries-runtime.py | timeseries | 8 |

The source is host Run `51808551945`, artifact `17857825772`. The outer ZIP SHA-256 is `1a8c641fdfd7f59f2bec84bb67bb27842253b2dc241953f9358475621b166559`. Preserve the receipt's original line endings. The receipt hashes to `db6ddfec5ba761b10bbf2b9a37e09e95600d39dd5edc59e0c0ab7ff51c81fe1e`. Its measured archive and executable sizes and hashes come from `actual.archive` and `actual.member`. The plan supplies comparison values only.

The raw receipt stays in the private input directory at `receipts/winflex.json`. The frame covers the measured fields before approval. Pack rechecks the sidecar. There is no new event member, download grant or claim of runtime execution. Same-run branch counts and source, toolchain and transport semantics stay intact. These frames cannot pass the local-only #592 contract.

## Local-only preparation before a genuine approval

Run the following tool only with independent observations for one fresh #592 operation. It works offline and writes a new private pre-approval file only. Never feed it a historical frame for conversion.

```sh
python3 scripts/prepare-local-bridge-frame.py \
  --reviewer-662 "$BATCH_REVIEWER" --reviewed-inputs "$REVIEWED" \
  --worksheet "$OBSERVED_FIELDS" --originals "$ORIGINALS" --out "$NEW_PRIVATE_FRAME"
```

* Use the unmodified #662 reviewer and its connected input directory, including the pinned #622 reviewer, #592 helper and locks. Use the exact reviewed blob versions. The current candidate's copies of the install comparator and receipt composer differ from the reviewed versions.
* The worksheet contains the observed private #592 fields, including the recipe, NOTICE, provider and own-package observations, actual workflow review and live preflight. The SDK source must be `AUTHORIZED_PRIVATE_LOCAL_ORIGINAL`. The workflow must be the reviewed `fleet-rehearsal.yml` on the scoped rehearsal ref with zero branch runs. Omit only pointers derived by the tool or supply their exact values. It rejects conflicting or null pointers.
* The private originals JSON maps `slot_key`, `mode` and workflow `head` to the operation. Supply absolute paths in `sdkArchive`, `sdkReceipt` and the #662 `receiptFiles` map. The six keys are `reviewed_workflow`, `source`, `toolchain`, `transport`, `isolation` and `winflex`. Supply the independently recorded raw SHA-256 values under the same keys in `receiptSha256`. Use actual files. The tool cannot establish the provenance of opaque files from their digests alone.
* The tool checks the local SDK via the pinned comparator, joins the receipt bytes and workflow blob, and preserves the live counts. The separate genuine approval and unchanged #592 review remain mandatory. The current candidate has a different workflow, SDK route and prior runs. No positive local-only frame was available for an end-to-end test.

## Offline replay

```sh
python3 scripts/test-bridge-frame-inputs.py \
  --reviewer-662 "$BATCH_REVIEWER" --reviewed-inputs "$REVIEWED" \
  --index-876 "$EVIDENCE_876" --dispatch-root "$PRIVATE_HISTORY" \
  --winflex-receipt "$ORIGINAL_WINFLEX_RECEIPT"
```

Use #876's `docs/bridge-original-evidence-28/evidence.json` and the original private operation directories. The replay rehashed 24 frames, approvals and SDK receipts. It found four original record checkout references and 20 planned source descriptors. All 24 had null toolchain and transport pointers. On the 12 runtime numeric probes the actual WinFlex sizes passed and #662 stopped on the original nonzero preflight counts. No approval or frame was rewritten. #662 final review with only the four verified SDK receipts held all 28 edges.

The unchanged #930, #929, #926, #850, #847 and first-ten suites passed 14, 11, 11, 10, 36 and 57 checks. Record, analyze and timeseries suites passed 12, 71, 48, 52 and 77 checks using retained archives and existing test fixtures. The unchanged `test-bridge-first-inputs.py` stops at its pre-plpgsql_check/NOTICE roster assertion on both baselines and the overlay. It passed 29 + 29 checks with its matching `0a21faa` sources and private build files. No validator or existing test was edited.
