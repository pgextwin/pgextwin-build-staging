# Private bridge producer rollover — direct input after #850

**Draft only. Do not merge or dispatch from staging.** This helper generates
local descriptors and an explicit, reviewable *proposed* one-row run/artifact
pin patch. It does not contact GitHub, build, create an approval, modify a
repository, apply a patch, dispatch, or certify a bridge.

Run after current NOTICE batch completes and queue=0, after the actual
private candidate has #842 → #847 → #850 semantic changes (retain unrelated
package/NOTICE code and regenerate effective-recipe closure). This draft is
stacked on #850 `c1152e0ec4f7898722c7ef5964b8ab6a710a45ea`. No guessed
private HEAD, new artifact ID or genuine ticket is committed. This CLI can
be kept outside the candidate; it uses actual helpers under `--candidate`.

## Original inputs, per producer

Provide privately in a directory for each cron / record / partman build:

* `outer.zip`: original Actions two-member ZIP, never a reconstructed ZIP;
  unmodified `unsigned-inner.zip` and `readback.json`.
* `locator.json`: independent actual private locator with `repository`,
  `ref`, `slot`, `head`, `run`, `artifactId`, `attempt`, `status`,
  `conclusion`, `outerBytes`, `outerSha256`, `readbackSha256`. Use
  confirmed completed/success attempt 1; preserve original Run identity.
* `dispatch.json`: exact original dispatch input object, or original event
  containing `inputs`. Its envelope supplies original frame, approval,
  SDK, PGPORT, notice and other fixed receipt raw bytes. No reissue or
  JSON reserialization of those individual objects.
* `approval.sha256`: independently recorded genuine original approval-file
  SHA-256. Hashing the envelope alone is not an independent original ticket.

Known diagnostic locators / host receipt identities from #814 (NOT a new
grant or proof that the old producer preflight fields exist):

| PG | retained cron build Run/artifact | retained record build | retained partman build | selected SDK count / raw member / raw SHA-256 |
|---|---|---|---|---|
| 16 | 51828331539/17865103136 | 51833359719/17866293131 | 51831527929/17865614605 | 14 / `sdk-16.json` / `88c6ab8ad97b3f0a4dc889abf29da236cf66cda3749318d617afa9be6fb29cba` |
| 15 | 51829857526/17865446994 | 51838378830/17868552692 | 51831679227/17865772869 | 14 / `sdk-15.json` / `6c2414a4f9ba63a1ed0e840c076e964b158dc89ad09487c68848687a8021c891` |
| 17 | 51830025571/17865559094 | 51838515081/17869265762 | 51831836441/17866356524 | 15 / `sdk-17.json` / `cad7419721cd64063071173207a47c8913af8d055728d393c658905a8368d905` |
| 18 | 51830167802/17865402497 | 51838644022/17869172804 | 51832030131/17866961155 | 16 / `sdk-18.json` / `73da74c42bbdd537d052da744d3cd082cd9660bbe1bb98864a72ed89155dae23` |

Host raw archive: Run 51808551945/artifact 17857825772. PGPORT prior actual
receipt Run 51810712634/artifact 17858506165. Old PG16 cron and record
original readbacks were checked by Muse: missing both `guardObservedEpoch`
and `sdkPreflight`. No raw original producer readback of the 9 PG15/17/18
builds is available to this checker at draft creation, so absence is
**unconfirmed**. #814 stores diagnostic facts, not the two absent wire
fields. Probe each actual old original first:
```sh
python -B "$TOOL" --candidate "$CANDIDATE" --expected-commit "$HEAD" --major "$PG" \
  probe --producer pg_cron --original "$OLD_CRON"
# repeat pgfr_record, pg_partman with their own respective original directories
```
It reports the actual positive integer field and original-dispatch capsule
match (not wall clock or approval time substitutes). If absent/mismatch,
new #850 build evidence is needed. It never uses an old reconstructed package.
Producer fetch/build needs normal fresh slot-specific authorization as before.

## Step 1: record edges (remaining 6; PG15 → 17 → 18)

If needed, invoke existing `bridge-first-inputs.py source-reference --slot
"pg_cron|$PG" --out "$PRIVATE/cron-source.json"` then
`prepare-seq1-dispatch.py frame` / `pack` for
`pg_cron|$PG` BUILD_COMPARE using the actual HEAD and fresh live, genuine
approval, SDK and PGPORT receipt. All same-Run fixed GET scopes stay as-is.
After completed/success, the following makes record build's direct inputs:

```sh
python -B "$TOOL" --candidate "$CANDIDATE" --expected-commit "$HEAD" --major "$PG" \
  cron --cron "$CRON_ORIGINAL" --out "$PRIVATE/cron-for-record"
S="$CANDIDATE/scripts/final-private-prep"
C="$PRIVATE/cron-for-record"
python -B "$S/bridge-first-inputs.py" source-reference --slot "pgfr_record|$PG" --out "$PRIVATE/record-source.json"
python -B "$S/prepare-seq1-dispatch.py" frame --slot "pgfr_record|$PG" --expected-commit "$HEAD" \
  --live-preflight "$RECORD_BUILD_LIVE" --source-reference "$PRIVATE/record-source.json" \
  --sdk-receipt "$C/sdk.json" --isolation-receipt "$C/isolation.json" \
  --provider-reference "$C/provider.json" --producer-frame "$C/producer-frame.json" \
  --producer-approval "$C/producer-approval.json" --out "$PRIVATE/record-build-frame"
# Muse independently issues a new actual record-build ticket binding this exact frame and cron grant.
python -B "$S/prepare-seq1-dispatch.py" pack --slot "pgfr_record|$PG" --expected-commit "$HEAD" \
  --inputs "$PRIVATE/record-build-frame" --approval "$RECORD_BUILD_APPROVAL" --output "$PRIVATE/record-build-dispatch.json"
```

After the new record build, regenerate both descriptors from the two actual
originals and obtain the exact fixed pair delta:

```sh
python -B "$TOOL" --candidate "$CANDIDATE" --expected-commit "$HEAD" --major "$PG" \
  record --cron "$CRON_ORIGINAL" --record "$RECORD_ORIGINAL" --out "$PRIVATE/record-runtime-input"
R="$PRIVATE/record-runtime-input"
git -C "$CANDIDATE" apply --check "$R/fixed-pair.patch"  # when a nonempty patch exists
```

For PG15/17/18 this changes **only** the selected literal
`NEW_BUILD_PAIRS["pgfr_record|PG"]` in `record16-runtime.py`, also read by
`analyze-runtime.py`. PG16 is supported for the earlier two-edge group,
changing the separate `analyze-runtime.py PAIRS["pgfr_analyze|16"]` literal.
No broad runtime IDs, reauthorization, or arbitrary artifact access. If
nothing changed, no patch is emitted. Muse must review actual identifiers,
check the preimage, apply privately, recalculate affected shared source
digests + all 296 effective recipes, verify the actual resulting candidate
HEAD and wait for queue 0. The tool never applies the patch or predicts HEAD.

Use existing record runtime `frame` entry (new actual HEAD and fresh live
preflight), supplying the copied original record notice raw:

```sh
python -B "$S/record16-runtime.py" frame --slot "pgfr_record|$PG" --expected-commit "$NEW_HEAD" \
  --live-preflight "$RECORD_RUNTIME_LIVE" --sdk "$R/sdk.json" --isolation "$R/isolation.json" \
  --notice "$R/notice.json" --provider "$R/provider.json" --producer-frame "$R/producer-frame.json" \
  --producer-approval "$R/producer-approval.json" --record-output "$R/record-output.json" \
  --record-frame "$R/record-frame.json" --record-approval "$R/record-approval.json" --out "$PRIVATE/record-runtime-frame"
# Genuine new BOUNDED_RUNTIME_WITNESS ticket, exact original cron and record grants.
python -B "$S/record16-runtime.py" pack --expected-commit "$NEW_HEAD" --inputs "$PRIVATE/record-runtime-frame" \
  --approval "$RECORD_RUNTIME_APPROVAL" --output "$PRIVATE/record-runtime-dispatch.json"
```
Result is the existing single-slot workflow input shape (mode runtime_witness).
No new authority from descriptors alone; ticket includes exact new fixed
provider and record repository/run/artifact/head/outer size/SHA/descriptor SHA.

## Step 2: analyze edges (remaining 9; PG15 → 17 → 18)

Reuse the validated *same-major* record pair input, now with new genuine
analyze-scoped authorization; neither old record approval nor old own ZIP
is a substitute. Apply #847. Source and notice plan generated by existing
analyze entry, not borrowed from record:
```sh
python -B "$S/analyze-runtime.py" frame --slot "pgfr_analyze|$PG" --expected-commit "$NEW_HEAD" \
  --live-preflight "$ANALYZE_LIVE" --sdk "$R/sdk.json" --isolation "$R/isolation.json" \
  --provider "$R/provider.json" --producer-frame "$R/producer-frame.json" --producer-approval "$R/producer-approval.json" \
  --record-output "$R/record-output.json" --record-frame "$R/record-frame.json" \
  --record-approval "$R/record-approval.json" --out "$PRIVATE/analyze-frame"
# New BRIDGE_WITNESS ticket includes allow_private_same_run_own_package_artifact=true
# and exact cron/record grants; no extra GET.
python -B "$S/analyze-runtime.py" pack --expected-commit "$NEW_HEAD" --inputs "$PRIVATE/analyze-frame" \
  --approval "$ANALYZE_APPROVAL" --output "$PRIVATE/analyze-dispatch.json"
```
Actual new private artifact must be the #847 pair with exact own unsigned
generated ZIP/readback, original new frame/approval and runtime member
before/after proof. Prior own ZIP was deleted; no fabrication from hashes.

## Step 3: timeseries edges (remaining 6; PG15 → 17 → 18)

Probe/if needed rebuild partman on #850 as existing BUILD_COMPARE
`pg_partman|$PG`. Supply original actual cron and partman results with the
same four original files:
```sh
python -B "$TOOL" --candidate "$CANDIDATE" --expected-commit "$HEAD" --major "$PG" \
  timeseries --cron "$CRON_ORIGINAL" --partman "$PARTMAN_ORIGINAL" --out "$PRIVATE/timeseries-input"
T="$PRIVATE/timeseries-input"
git -C "$CANDIDATE" apply --check "$T/fixed-pair.patch"  # when a nonempty patch exists
```
Only selected literal `timeseries-inputs.py PAIRS[PG]` is proposed; local
descriptor preparation uses the exact supplied raw locator tuple in the
existing provider-reference check. Runtime code still requires the
reviewed committed fixed pair; no runtime dynamic pin discovery. Check and
apply privately, recalculate recipes, confirm actual HEAD before next frame.
```sh
python -B "$S/timeseries-runtime.py" frame --slot "timeseries|$PG" --expected-commit "$NEW_HEAD" \
  --live-preflight "$TIME_LIVE" --sdk "$T/sdk.json" --isolation "$T/isolation.json" \
  --cron "$T/cron.json" --cron-frame "$T/cron-frame.json" --cron-approval "$T/cron-approval.json" \
  --partman "$T/partman.json" --partman-frame "$T/partman-frame.json" --partman-approval "$T/partman-approval.json" \
  --out "$PRIVATE/time-frame"
# New BRIDGE_WITNESS ticket contains exact timeseries_provider_grants and private same-Run own ZIP flag.
python -B "$S/timeseries-runtime.py" pack --expected-commit "$NEW_HEAD" --inputs "$PRIVATE/time-frame" \
  --approval "$TIME_APPROVAL" --output "$PRIVATE/time-dispatch.json"
```
Use #842 real derived libpq field and #847 pair. Preserve Policy A original
runtime verification. These commands prepare private input JSON only;
Muse performs the already authorized single dispatch, after live freshness
and actual one-slot/no-prior-mode checks. Never place originals or generated
private inputs/patches in public staging.

## Actual edge dependencies and remaining inputs

Each row below applies separately to PG15,17,18: 3 identical-shape
edge instances (21 total). **Supplied**: #814 original diagnostic
identities/member digests and host SDK receipt pointers; old successful
runtime IDs below. **Waiting**: actual raw originals, independent true
approval rehash, actual new producer wire where absent, new runtime original
readback, raw frame, true ticket, and for analyze/time own new unsigned ZIP.
All exact per-edge raw files are given by the steps above.

| Edge per PG | Source for real closure | Supply state |
|---|---|---|
| record ← cron | cron original pair + new record build and runtime original pair/readback, raw frames/tickets, provider installed before/after, canonical cron descriptor | diagnostic facts only; raw/new evidence waiting |
| record ← SDK | same record build/runtime + original `sdk-PG.json` incl exact selected-member bytes roster, real selected SDK pre/post and original PGPORT receipt | SDK receipt pointer only; raw/new evidence waiting |
| analyze ← cron | cron original pair + #847 analyze own new pair, canonical cron descriptor and actual provider installed pre/post | diagnostic facts only; new own pair waiting |
| analyze ← record | record original pair + #847 analyze own new pair, canonical record descriptor and actual provider pre/post | diagnostic facts only; new own pair waiting |
| analyze ← SDK | same analyze pair + actual same-major raw SDK selected-member roster and runtime pre/post, original PGPORT | SDK receipt pointer only; raw/new evidence waiting |
| timeseries ← cron | cron original pair + #847 timeseries own new pair, actual cron descriptor, Policy A provider pre/post | diagnostic facts only; new own pair waiting |
| timeseries ← partman | partman original pair + same timeseries pair, actual partman descriptor, Policy A pre/post and #842 real libpq member proof | diagnostic facts only; new own pair waiting |

| PG | old record runtime Run/artifact | old analyze runtime | old timeseries runtime |
|---|---|---|---|
| 15 | 51856801976/17875928579 | 51861408672/17878041366 | 51866122765/17880290796 |
| 17 | 51857220610/17875943776 | 51862163796/17878237435 | 51866715395/17880635344 |
| 18 | 51857657129/17876766907 | 51862692381/17877324580 | 51867319005/17879912460 |

Maximum new producers 9 (3 cron, 3 record, 3 partman), runtimes 9
(3 record, 3 analyze, 3 timeseries), new own ZIP 6 (3 analyze, 3 timeseries).
Only actual old original evidence can reduce producer reruns. PG16 group
separate. New producer locators, true approval rehashes and new runtime
outputs must be retained privately for #839; its old #814 pinned original
intake remains immutable, never label new output with old IDs. This packet
does not claim connected #662 final acceptance; original evidence must be
joined under the actual new identities and current package contract after
real supply, not before. At draft creation direct route preparation 21/21,
new actual private input pairs 0/21, bridge closure unchanged 0/28,
formal 0/296.

Offline test: existing retained member bytes inside synthetic original
carriers and synthetic new identifiers; **40/40** exact descriptor, missing
wire, original approval hash, per-major literal patch and actual temporary
`git apply --check/apply` cases. No genuine new private input, actual
Windows, GET, CI or formal operation.
