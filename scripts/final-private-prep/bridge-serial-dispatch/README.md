# Private bridge serial dispatch command packet

**Draft-only #853 stack. No merge, dispatch, GET, publication, signing or
formal admission.** This is an execution-input packet, not a new gate or
validator. Existing #850 and #853 admission/readback logic is unchanged.
Preserve any dynamic package/NOTICE changes; wait for the current wave to
finish and actual queue 0. Muse applies semantic #842 → #847 → #850 → #853
to the actual private candidate. Keep this packet in a private work
directory outside the candidate if convenient: no candidate runtime change
or extra recipe-roster item is needed to use it.

## Direct execution rows

- `edges.jsonl`: exactly 21 lines, one edge per row, record6 then analyze9
  then timeseries6; PG15 → 17 → 18 in each stage. Each row names exact
  workflow, six input keys, genuine approval scope, same-major SDK
  receipt/edge evidence, shared operation, expected success artifact, and
  exact handoff to the operation's failure/retry conditions.
- `runtime-operations.jsonl`: nine unique dispatch operations referenced by
  those edges. **Dispatch once per owner edge only**; other rows reference
  that same real Run. Actual success is not inferred from a sibling edge.
  The owner row contains `frame`, `pack` and dispatch command arrays
  (and #853 rollover command for record/timeseries). Original source
  artifact, SDK before/after, private own ZIP and original tickets still
  have to be joined to every individual edge.
- `producer-operations.jsonl`: nine actual retained producer locators with
  `probe` and minimum additional build_compare path. For each same-major
  group, cron first, record second (record's existing bound cron grant must
  also join the current chosen cron package); then analyze stage, then
  partman only when needed for timeseries. No new producer build if original
  exact readback already contains both required fields and all existing
  original-descriptor checks pass. Missing originals also do not establish
  that the fields were absent. PG16 earlier two-edge group is separate.
  No raw original PG15/17/18 readback was supplied to dot here.

## Rendering instead of rebuilding input commands

The renderer only prints existing commands, never runs them. For each row:
```sh
python3 -B render-bridge-serial-command.py \
  --edge 'pgfr_record|15<-provider:pg_cron|15' --phase describe
python3 -B render-bridge-serial-command.py \
  --edge 'pgfr_record|15<-provider:pg_cron|15' --phase frame --format bindings
```
The second command prints the exact required keys for an actual private
bindings JSON file. Populate those keys from existing Muse-owned paths,
the current actual candidate HEAD, and, when needed, actual original
producer directories. No generated fake HEAD, ticket, raw SDK or IDs are
provided. For example, use the actual file `BINDINGS` in Muse's private
working copy:

```sh
python3 -B render-bridge-serial-command.py \
  --producer 'pg_cron|15' --phase probe --bindings "$BINDINGS"
python3 -B render-bridge-serial-command.py \
  --edge 'pgfr_record|15<-provider:pg_cron|15' --phase rollover --bindings "$BINDINGS"
python3 -B render-bridge-serial-command.py \
  --edge 'pgfr_record|15<-provider:pg_cron|15' --phase frame --bindings "$BINDINGS"
python3 -B render-bridge-serial-command.py \
  --edge 'pgfr_record|15<-provider:pg_cron|15' --phase pack --bindings "$BINDINGS"
python3 -B render-bridge-serial-command.py \
  --edge 'pgfr_record|15<-provider:pg_cron|15' --phase dispatch --bindings "$BINDINGS"
```

Muse executes each printed command deliberately in order, not the
renderer. `--format json` prints the resolved argv and dispatch stdin
filename without shell interpretation (for a Windows or other non-POSIX
shell). `--format bindings` lists required actual keys; `describe` joins
an edge to its full operational row even when not the dispatch owner.

- `actualCandidateHead`: Git-confirmed actual private HEAD of candidate/final-296-v1,
  only after actual patch/recipe SHA recompute; re-observe after every
  real change.
- `candidateRoot`: actual private checkout. `rolloverTool`: actual #853
  helper file, usable outside the checkout.
- `originalProducerDirectory`, `acceptedCronOriginalDirectory`,
  `acceptedRecordOriginalDirectory`, `acceptedPartmanOriginalDirectory`:
  original four-file directories (outer.zip, locator.json, dispatch.json,
  approval.sha256), not reconstructed archives or earlier diagnostics.
- `actualSdkRawReceipt` and `actualPgportRawReceipt`: original SDK and
  PGPORT receipt bytes. For runtime, generated #853 private directories
  carry same-major exact raw receipts from source originals. They are not
  a substitute for actual same-Run SDK acquisition/worker evidence.
- `sourceReference`, `cronForRecordDir`, `recordPairInputDirectory`,
  `timeseriesInputDirectory`, `frameOut`, `dispatchInputFile`: actual
  private local paths; existing helpers require fresh output paths. Record
  pair output consumed by same-major analyze, no repeat record dispatch.
- `freshLivePreflight`: actual live observation file, fresh after any HEAD
  change and immediately before frame.
- `independentNewApprovalFile`: original Muse-issued genuine approval
  for the exact new frame/slot/mode/scope/descriptor grant, NEVER made by
  the renderer or borrowed from another Run. Separately preserve its
  independent original SHA-256 (`independentNewApprovalSha256` evidence
  for later receipt review; no extra workflow input).

Probe fields are exactly actual `stage.preflight.guardObservedEpoch`
(positive integer) and `stage.preflight.sdkPreflight` (exact equality
to original dispatch input). If absent, mismatch, or no original, STOP the
old-original path. Existing producer descriptor builders must still accept
the original actual package; otherwise HOLD, or Muse supplies an
authorized new build (**source → frame → new genuine ticket → pack → one
manual dispatch**). The producer packet has `source`, `prepare-provider`
(record only), `frame`, `pack` and `dispatch` phases. Rollover emits a
proposed fixed tuple literal patch only; Muse reviews/applies privately,
recomputes all 296 recipes and confirms the new actual HEAD. No authority
to fetch arbitrary or alternate artifacts is inferred.

The renderer does not send GitHub requests. Actual workflow input is
`gh workflow run single-slot-final.yml --repo pgextwin/private-prep
--ref candidate/final-296-v1 --json < [actual dispatchInputFile]`,
where the existing pack created the file with the exact six input keys.
The GH command is printed, NOT executed. All effects are Muse-owned.

After success preserve original `single-slot-final-<actualRunId>-a1`
artifact and locator with actual artifact ID; source build two-member
pair, record-runtime sole readback, analyze/timeseries two-member same-Run
own package private pair with #847 flag. Old #814 locators are immutable;
the new set must be preserved and joined under the actual identities in
#839/connected review. The packet records the existing expected statuses,
required cleanup fields and actual member/witness joins, not a new check.

Actual preparation: 21/21 edge-command rows covering nine unique runtime
runs, nine conditional producer rows. New actual frame/approval/Run
supplied 0/21; bridge actual closure 0/28, formal 0/296 unchanged. No
external requests, no new validation gate. Do not parallel-dispatch a
same-major witness or re-run duplicate edge rows.
