# Cross-review correction to the existing 28-edge batch verifier

Parent #620 `5bb6464e5df88ff16bde323e8fc909d4b9361806`. This is a narrow correction on that reviewed branch, not a new gate or a second graph. **NO-GO; no final candidate output yet.** No dispatch/merge/signing/release/formal binding/build/installation. The #590, #598 and #618 frozen helpers and #603 edge keys remain unchanged.

## Reproduced and corrected
The actual Python equality/coercion boundaries of the old batch and its reviewed #598 runtime helper accepted wrong wire types or incompatible receipt claims. With the fixed stack:
- The existing static SDK intake receipt has exact integer archive/member/entry counts, zero formal bindings, not-executed and not-runtime-bound flags; core member sizes are type-checked as well. A supplied expected static map is not itself a genuine trusted-host receipt.
- A #618 producer review's already existing build-only/actual receipt, original approval and cleanup fields must independently agree on their strict types and identities, as well as the shared package/roster SHA and Muse's genuine rehash. A false/float formal zero, coerced attempt or failed producer cleanup/build-only scope cannot masquerade as valid reviewed output. This does not replace independent real #618 execution/host/source/recipe verification.
- For historical and current runtime receipt comparisons the known #598 wire types are enforced **before** the old equality algorithm: canonical decimal Run string (independent locator may hold the positive JSON integer), strict single attempt integer, zero formal count integer, exact SDK/epoch/byte descriptor integer fields, positive observed owned module PID and process-creation ticks, and exact timeseries bounded 1/3 runner counters. The producer and runtime original approval numerics are compared strictly. Existing required eligibility criteria are not expanded.
- Bind the actual frame, identity mapping, own package, approval, SDK and readback SHA across the second reviewed read. The #598 called helper must be comparing the same inputs, including shared producer tuple; an already compared file cannot silently be changed between two calls. This is defense against split-read inconsistency, not a new result or new gate.

## Executed tests, no final-positive claim
Actual old private retained provider and consumer originals reused, no new downloads. The test examines mutated copies of actual readback data and synthetic future-shaped receipt metadata only in memory. It uses an actual historical provider inner ZIP for the provider comparator, **not a new candidate package**. Nothing is written into a real approval, readback, SDK, or asset. The fixed original locks still prevent editing/replacing the genuine historical archives; the coerced type examples reproduce the risky *future* boundary without pretending the genuine historical archive was changed.

- **30/30** old accepted/fixed denied reproductions: 8 static SDK, 12 producer original/summary/approval, 4 pgfr runtime member/count/module/formal types, 3 timeseries runner types, 3 attempt coercions. Detail in `cross-offline-results.json`.
- Existing same full actual history: 12 provider originals / 464 members / 12 historical consumer readbacks, old central actual member+runtime12/20, selected historic SDK runtime8/8, old whole SDK0/4 and raw/runtime closure0/8; ordinary timeseries libpq4 outside edge count.
- Existing #620 negative tests **11/11 retained**, including changed reviewed-lock denial. No actual-final runtime positive tested, actual final reviewable0/28 and formal0/296. Shared host/actual producer/consumer/frame/real approvals/SDK missing exactly as before. No false new count.

Private reproduction: use the exact #620 old script, this fixed script and its original reviewed-material directory and private historical path map. No private material or payload is included here.
```
python docs/dependency-bridge-batch-v1/test-cross-receipt-types.py \
  --old-script <exact-parent-620-script.py> --fixed-script <stacked-script.py> \
  --reviewed-inputs <absolute-directory> --historical-files <private-local-map.json>
```
Existing #620 historical and negative tests unchanged. Diagnosis 296/296, repair pending0, actual final0/28, formal0/296. No new owner approval question or CI workflow.

