# Step 4 · Original bridge bundle intake (private, no dispatch)

This is the executable original-byte handoff for the existing #814 28-edge
diagnostic receipt index, not another comparison or diagnostic closure count.
The only public inputs are the unchanged #814 `receipts.json` Git blob and this
read-only materializer/test. No actual private Run ZIP, approval, frame, or
receipt is included. Keep all materialization output in the private evidence
store, outside any public checkout. Do not commit the output.

## Run order and actual original selection

```sh
R=docs/step4-bridge-package-readback/receipts.json
S=scripts/materialize-bridge-final-review-inputs.py
python -B "$S" --reviewed-receipts "$R" inventory
python -B "$S" --reviewed-receipts "$R" inventory --major 16
```

Inventory uses the exact existing #814 receipt index (Git blob
`c6197ba426a6a426517a62207f0e23982f45d3b5`) to emit full per-major input
locators, all 24 Runs / 24 artifacts / 28 edge keys and actual frame,
approval, outer, readback, package and effective-recipe SHA identities.
Process PG16 then PG15,17,18. Each group has 3 BUILD_COMPARE producers
(cron, partman, record) and 3 runtime witnesses (record, analyze, timeseries).
The six original Actions ZIPs may be nested under any filenames in the
private bundle; select by their exact expected byte count and SHA-256, not by
filename/title. Never download a different Run or substitute an old ZIP.

PG16 first bundle was reported as 1,597,434 bytes with SHA-256
`8bc879485197f58b78eeb83d5ad77882435cbb565a57e2c632d7704d5289d314`.
It is not present here. Muse rehashes the actual archive independently before
supplying it. For each of the six Runs, save the original private dispatch
JSON (the existing full dispatch object or original event object) and separate
actual approval rehash from the original genuine approval record, using this
private sidecar layout:

```text
private-sidecars/
  <run-id>/
    dispatch.json
    approval.sha256
    workflow.yml
    observation.json
```

* `dispatch.json` must be the exact original dispatch/event with
  `private_input_envelope`; do not reconstruct from the current HEAD or use a
  fresh approval. Raw frame, approval, SDK + PGPORT receipts, source, NOTICE,
  and canonical provider descriptors plus producer frame/approval bytes are
  extracted without reserialization. Their SHA identities must match the
  known locator and original frame pointers. Exact original producer copies
  from subsequent envelopes are compared against #814's producer pins.
* `approval.sha256` contains the SHA-256 independently recomputed by Muse
  from the actual genuine approval JSON, not a hash copied out of the readback
  or inferred from this script. It must agree with the dispatch raw approval
  and #814's recorded pointer. Missing or mismatched remains HOLD.
* `workflow.yml` is the exact original workflow file used by that run, not
  the current candidate. Supply using the original run's own HEAD, path from
  its raw frame, and verify the raw SHA and Git blob matching that frame.
* `observation.json` for each build is the original independent
  `pgextwin.private-single-slot-run-observation/v1` record with actual run
  timing and artifact identity. #814's abbreviated producer locator is not
  a substitute. Runtime identity is populated from the already measured
  complete #814 observation record, explicitly named as a derived copy.
* For a historical separately supplied bound receipt, preserve its original
  `source.json`, `toolchain.json`, `transport.json`, `isolation.json` or
  `winflex.json` beside that run's dispatch. Supply only the files whose
  original frame has a non-null byte SHA. Same-Run null pointers are not
  fabricated or treated as approved receipt bytes.
* For analyze/timeseries `own.zip` may be supplied only if it is the actual
  same-Run package with exact observed SHA and size; these eight archives
  were deleted by their original jobs. A reconstructed or rebuilt different
  ZIP is not evidence for that run. This is independent of the already
  observed install-member maps.

Obtain privately the original host intake outer, Run 51808551945, artifact
17857825772, 8,071 bytes, SHA-256
`1a8c641fdfd7f59f2bec84bb67bb27842253b2dc241953f9358475621b166559`.
The input can be nested alongside the six originals or passed separately
as `--host-outer`. Only the exact same-major SDK member is extracted and its
raw SHA checked against the #814 index and the original frames.

## Materialize original inputs, not a new dispatch

```sh
python -B "$S" --reviewed-receipts "$R" stage --major 16 \
  --bundle "$PRIVATE_STORE/bridge-pg16-outer6.zip" \
  --bundle-sha256 "$MUSE_INDEPENDENT_BUNDLE_SHA" \
  --host-outer "$PRIVATE_STORE/host-intake-9-original.zip" \
  --sidecars "$PRIVATE_STORE/bridge-original-dispatch-records" \
  --out "$PRIVATE_STORE/bridge-pg16-review-new"
```

Output is a new private directory (refuses overwrite), containing original
outer ZIP/readback/inner bytes, original dispatch/receipt bytes by Run,
`intake-result.json` (exact 7 edge keys and per-input missing/HOLD reason),
and `bridge-review-inputs.json` in the existing #662 format. Stdout only
contains bounded counts. A complete original pair plus original frame,
ticket, independent approval rehash and independent run observation becomes
an actual input entry, while missing originals are not fabricated. For record,
the actual own package is the byte-identical record producer ZIP. Optional
legacy-bound files are included only when their original SHA matches.

This stage deliberately exits 2/HOLD even if all supplied bytes matched.
It cannot certify a final closure. If applicable, use the existing
`scripts/review-dependency-bridge-batch.py` at exact #662
`97a9ebc02d70d5c54a590ae39ce1c11092221faa`, with its original pinned
reviewed-input directory and the materialized input paths:

```sh
python -B /path/to/exact-662/scripts/review-dependency-bridge-batch.py \
  --reviewed-inputs /path/to/unchanged-662-reviewed-inputs \
  --mode final --files "$PRIVATE_STORE/bridge-pg16-review-new/bridge-review-inputs.json"
```

Do **not** change either reviewer. The actual new producer ZIPs contain
`readback.json` and `unsigned-inner.zip`; #622's legacy connected review
expects sole-readback originals. Same-Run null transport/toolchain pointers and
the analyze/timeseries own-package source differ from that old contract. All
four original timeseries runtime readbacks additionally lack
`stage.derivedLibpqZipMember` required by #662, while reporting their existing
Policy A results. This materializer preserves the actual wire; it does not
repack an original, copy or synthesize a missing field, fake a separate
producer receipt, or change any acceptance conditions. A #662 HOLD is expected.
Do not call it a failing SQL/runtime regression or imply a dispatch is needed
merely because the old format is incompatible. Any different actual final
package requires genuine matching runtime evidence; supply alone cannot
reverse the eight owned-package deletions. No new Run is authorized here.

The existing #814 diagnostic closure reconciliation stays 28/28; actual
final closure stays 0/28 (formal 0/296). New actual intake counts can increase
only after separately supplied originals are really read. Local synthetic
intake tests are not actual runtime, package, approval, or bridge evidence.
