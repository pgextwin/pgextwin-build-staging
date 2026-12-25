# RUM and pg_tle: minimum corrective implementation handoff

**Documentation-only, NO-GO for execution or acceptance.** Scope: the
ten outstanding diagnostic slots, RUM and pg_tle on PG15–19.
No C, adapter, SQL, expected, workflow or supply branch is changed
by this proposal. No diagnostic dispatch, merge, publication,
release, signing, or formal binding.

Reviewed snapshots (all separate draft proposals):

| PR | Exact reviewed HEAD |
|---|---|
| RUM #529 | 41bce05d3d4b8f4a75f3a89112376e959b7a794b |
| RUM #533 | 870b76598b955982f119b771f6050da7c6b40c39 |
| pg_tle #469 replacement | f3610b5cb53e1b2994c93517c859c472ee76d9fe |
| pg_tle independent review #534 | 6d26546cd0ccbc26ff9462dd4e06982f3ff279a6 |

Do not overwrite those proposals. Assign one implementation owner per
extension; the build/canary lane and independent reviewer use its exact
new HEAD. Any earlier supply (#531/#532) bound to a different patch
is not proof of the new implementation.

## 1. RUM 1.3.15 — narrow conservative exact-recheck candidate

### 1.1 Adopted design and rationale

Start from the **narrow, all-index-candidate alternative B** in #533's
`rum-composite-exact-recheck.ADVERSARIAL.md`, rather than activating
#529 or the existing #533 executable proposal unchanged.

Retained upstream `postgrespro/rum@d66640112d88572d21dc93ff873cafe3b11c9521`,
tar SHA-256 `2f8d691ae675c8caaaefe20b67c14a0c3976b45b7b3b32f1e1f450050094041b`.
The source establishes that the fixed PGPRO-1175 opclass passes a
named composite ORDER BY operand where the stock extractor is for
TSQuery; the original SQL distance operator takes the composite and
its int32 normalization method. The index ranking code uses default
normalization and lacks full-document length/vocabulary data required
by the original SQL operator. Correcting the type alone or reusing
the default score does not establish correct rank.

#529's current broad binary-coercion and generic fallback checks
do not prove the exact ABI/semantics of each extension support
function. Its reviewed patch does not introduce the explicit fuzzy
candidate-reduction disable needed for an exact fallback. #533's
narrow recognition and conservative typed ORDER BY lower-bound
design are the safer starting point; the reviewed patch still uses
ordinary predicate pruning and has an unproved duplicate/qual
recheck obligation. The next proposal removes those obligations
from the fallback where possible by complete validated index
candidate enumeration and complete heap rechecks.

### 1.2 Minimum implementable change set

The implementation owner creates a **new inert patch proposal**
against the fixed original source, preserving the old PG19
compatibility patch, recipe and ordinary stock RUM paths. Do not
register it in the adapter or start a rebuild until the applicable
PG contract below is independently confirmed.

| Target upstream file | Specific corrective change |
|---|---|
| `src/rum.h` | Keep the narrow proposal's per-scan exact-recheck state. Retain one metadata/lower-bound slot per original AM ORDER BY slot, in order, and the verified actual target index attribute. Set a separate fallback-mode flag; reset all state with the scan key context on rescan/end. |
| `src/rumscan.c` | Recognize only the fixed RUM-owned named composite `rum_distance_query(tsquery,int4)` and the actual eligible operator/support identities from the ScanKey **and** the declared RHS signature. Require consistent subtype, layout, function ABI, C module/symbol, original STRICT/IMMUTABLE and scalar/nonvariadic declarations, operator family/strategy and indexed attribute/storage/configuration. Validate the input contract before passing a datum to extraction support. Decode the original tuple fields without substituting a default method; distinguish whole NULL, NULL query, NULL method and empty query. On the validated special path, retain the original executor quals and order expressions unchanged, but build an internal dummy EVERYTHING scan on the actual validated target column. Do not initialize any of the unsafe or approximate internal ORDER BY support keys on this path. Do not apply broad type-category guards or guessed casts to unrelated stock opclasses. Restrict the initial canary to the proven fixed storage/normal index configuration; add support for more configurations only with evidence. |
| `src/rumget.c` | Ensure the special path uses ordinary complete TID collection/enumeration, including EMPTY/NULL placeholders; explicitly disable fuzzy reduction, fast pre-consistency pruning for this dummy scan, and natural-order shortcuts. Preserve all candidate TIDs up to visibility checks, deduplicate by TID without ever losing required original predicate checking, and set **both** predicate and order recheck on every emitted candidate. Return a correctly typed conservative lower-bound vector for every original AM ORDER BY slot; never return a fabricated exact score, omit a slot, or reorder slot identity. No change to the non-fallback behavior. |

Existing `rumscan.c` 579, 604–615 and `rumget.c` 341–395,
579–614, 1209–1273, 2402–2410 provide a source basis for the
EVERYTHING/all-candidate path and full preliminary enumeration.
The existing TID sort comparator in `rumsort.c` provides adjacent
deduplication for equal lower bounds. By requiring original
predicate recheck on every fallback TID, a duplicate can no longer
silently discard a required predicate-recheck flag.

The invariant is conditional on **actual** matching PG executor
behavior: typed conservative bounds must be valid in every admitted
sort order, including NULLs, with original quals and expressions
evaluated on the visible tuple before any ordered result is returned.
The constant negative-infinity vector is appropriate only for the
proved ascending, nulls-last float ordering. The SQL order suffix
not provided by the index remains the core Sort/Incremental Sort's
responsibility. A different ordering is not admissible under this
bound. Do not modify the planner to claim an order it cannot deliver.

If the exact core contract does not hold, or the reorder queue's
resource use cannot meet the diagnostic safety envelope, **HOLD**.
The alternative is a separately proved *selective* rejection of
only the affected ordered index path while preserving ordinary RUM
predicate/index paths and letting PostgreSQL perform an explicit
exact Sort. A global disable, increased cost without guaranteed
path selection, rejection of the fixed fixture, changed expected
output or in-AM reconstruction of unsupported full-document ranking
is not an acceptable shortcut.

### 1.3 Acceptance, before broader dispatch

1. Exact retained source, independent patch context/postimage
   application, unchanged original fixture 88/88, PG19 compatibility
   stacking and MSVC compile/link/export/import/loaded DLL identity.
2. Independently verify the exact installed PG planner/executor and
   header/export contract for every version. Identify the actual
   Index Scan order keys and original predicate/order expressions,
   ASC NULLS LAST path admission, typed comparisons, predicate
   recheck, reorder queue and LIMIT/reset behavior. See the precise
   inventory in #533, section 5. Core upstream source alone is not
   proof of a differing vendor executable.
3. A separately approved isolated PG16.16 diagnostic canary first.
   Separate fixtures compare a real affected Index Scan with a
   real exact Seq Scan + Sort oracle under the same snapshot. Check
   exact ID multiset, typed distances and sequence, nondefault
   normalization (0/1/2/4/8/16/32 and combinations), complete
   candidate coverage with a nonzero fuzzy limit, multiple keys
   in both orders including supported mixed types, ties with a
   unique tie-break, NULL/empty and real error behavior, LIMIT
   0/1/2/5/full and OFFSET, real rescan/changed parameters, MVCC/HOT
   and duplicate TIDs. Exercise normal stock predicates and
   operator classes separately. Do not rely on the original
   one-row rum_validate case to prove ordered correctness.
4. Resource observation: candidate count, queue/memory footprint,
   cancellation/rollback, complete result for LIMIT 1 with a
   nontrivial candidate population. No arbitrary early termination.
   RUM's tuplesort spill does not establish executor queue spill.
5. Original exact 35/35 REGRESS, unchanged expected outputs, in
   addition to the oracle checks. After that independently checked
   canary, PG19.0 verifies the separate compatibility stack; then
   PG15/17/18 subject to exact supply and fresh per-slot approvals.
   Each target must pass both applicable canary gates and original
   35/35: no aggregation that hides a failing version.

### 1.4 Still unproved and how to close it

- Complete candidate preservation for the chosen validated index,
  including stored placeholders and snapshot visibility: compare
  full visible membership and rechecks against the oracle.
- Core order/NULL/LIMIT and prepared/rescan correctness: actual
  installed SDK/header/import evidence, matching core source and
  instrumented/observed real plans and differential results.
- Resource behavior with a conservative constant bound: measure
  actual reorder behavior, not a RUM-side spill assumption. If
  unacceptable, return to the selective exact-Sort design rather
  than introduce an approximate cutoff.
- Any original #531 supply based on a different patch is not this
  candidate. Obtain a new, exact rebuilt diagnostic original and
  bind actual loaded bytes and provenance.

## 2. pg_tle 1.5.3 — explicit terminal state, ownership and readiness

### 2.1 Adopted design and rationale

Use the latest #469 replacement as the review baseline, not its
original incomplete patch. Independent #534 found remaining
normal-lifecycle failures despite the progress of that replacement.
Avoid another broad redesign. The **next corrective step** is to
make the request/worker lifecycle invariants explicit and preserve
the authoritative restart/configuration contract, then validate the
existing-only attachment API independently.

Retained `aws/pg_tle@6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`,
tar SHA-256 `186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a`.
Latest replacement patch SHA-256
`1241e64cf5ceb8664f5e789c8f0709d7bd43e42d385af6477e6ffca273a934c8`
independently applied 48/48 text hunks to that source. Not a build or
runtime result. The original documentation explicitly requires
restart to activate clientauth from off; disable is a reload.
Current-database password check and cluster-wide dynamic worker
behavior have their own documented settings and privilege contract.

The replacement's shared-memory separation, layout verification
and per-worker readiness/generation are useful. #534 identifies
remaining terminal-result, ownership, requester/worker database
identity, startup/shutdown and configuration-generation obligations.
The correct response to a normal failure is an explicit documented
failure for that owned request, never an unproved successful policy
decision. The known restarts must not be reinterpreted as live
activation merely to make an API regression appear successful.

### 2.2 Minimum implementable change set

An implementation owner creates a new inert reviewed patch
proposal against the fixed original, retaining valid compatibility
hunks. Do not overwrite #469 or #534. The following are defensive
lifecycle requirements, not executable code or a change to policy
acceptance.

| Target upstream file | Specific corrective change |
|---|---|
| `src/clientauth.c` | Separate the immutable startup-activation epoch, effective documented mode/pending-restart, actual per-worker live readiness, and each owned request's generation/outcome. A request must move through an explicit ownership and terminal-result lifecycle; a failure-recovery path may not be mistaken for completed policy evaluation. Retain the owned terminal result until consumed or authoritative owner retirement. Only then scrub/reuse the slot, with synchronized exclusive state changes. Verify identity for claims, completion, waiters and retirement, rather than a registration flag or PID alone. Bound normal waits and preserve hook chaining, documented normal policy enforcement and cancellation/worker-stop cleanup. Workers should acknowledge readiness for the applicable configuration generation, not just initial DB connection. Respect the restart-required activation contract; verify the replacement's pending-REQUIRE behavior as a potential contract change and obtain the required decision separately. |
| `src/passcheck.c` | Preserve existing current-database path. For cluster-wide requests, bind the authoritative intended policy database identity and effective configuration generation to the owned request, and require the actual worker to use the same verified identity. Confirm real worker startup/retirement with the supported version APIs and one request generation. Separate terminal outcome, cleanup and retirement; a slot must not become free solely because termination was requested or a prior response has not yet been consumed. Prove that all waits, including startup/shutdown, satisfy the documented timeout and cancellation behavior; do not hold an extension lock while waiting on a worker that needs it. Preserve the ordinary privilege, policy and sensitive-data handling contract. |
| `src/clientauth.c` and `src/passcheck.c`: attachment boundary | Reuse the replacement's postmaster-exclusive initialization intent only after independently checking each exact core/SDK. PG15–18's shared-index existing-only lookup and PG19's callback mechanism have distinct ABI/lifecycle contracts. Validate actual shared mapping, region size/layout, initialization generation, locks and CV references; no child allocation of a missing region or use of partial state. Do not invent an internal API or silently fall back to an allocation-capable attachment operation. |

The minimum shared-state invariant for both paths is: a published
normal policy result belongs to the specific current request and
actual applicable policy configuration, and a failed, interrupted
or retired request has a distinct explicit terminal outcome.
A reusable slot requires its prior owner/worker lifetime and result
consumption/retirement to be resolved by the documented contract.
Review ordinary transaction/interrupt/error unwinding, lock
ordering, callback lifetime and abnormal process exit. An exit
callback alone cannot establish cleanup for all process failures.

No changes to `src/uni_api.c`, `src/tleextension.c`, shared
compatibility mechanisms, SQL, expected files or adapter behavior
are justified by this design unless a later exact ABI finding shows
an indispensable minimal compatibility change. Keep the two
attachment approaches separate in the actual evidence.

### 2.3 Acceptance, before broader dispatch

1. Independently review the replacement state machine against the
   fixed complete original source and document its pre/postimage,
   existing compatibility hunks, actual PG15–19 header/export/core
   contract and MSVC build. Pin the actual selected WinFlexBison
   executable and generated source, not only a fallback archive.
2. Separate clean Windows canaries: PG17.12 for the PG15–18 attach
   path, then PG19.0 for the callback path. Confirm single postmaster
   initialization, existing-region-only child attachment, layout and
   real worker readiness/retirement. No mixed old/new DLL process.
3. Verify normal documented policy invocation using isolated
   owner-approved benign local fixtures: normal allowed and intended
   denied outcomes, startup disabled/pending activation and restart,
   reload disable, applicable on/require semantics, current-DB and
   cluster-wide password-check paths. Show actual applicable policy
   database/configuration generation, request ownership, terminal
   outcome and real cleanup. Verify several normal queued requests,
   ordinary cancellation, normal worker retirement/restart and
   server shutdown. No real credentials, external targets,
   policy-bypass scenarios or sensitive raw evidence.
4. Verify fixed upstream 26 fixture members and 10/10 exact SQL
   REGRESS, unchanged expected, **plus** actual policy/lifecycle
   evidence. Relevant retained official TAP normal-function
   materials are `001_pg_tle_shared_lib.pl`,
   `004_pg_tle_clientauth.pl`, and
   `005_pg_tle_passcheck_clusterwide.pl`; their exact SHA pins are
   recorded in #534. Review their actual local prerequisites and
   scope before separate approval; no TAP execution is authorized
   by this document.
5. If both attachment-path canaries pass, proceed to PG15/16/18
   with the exact version-specific originals and individual fresh
   approval records. The untouched original fixture and all
   applicable functional/lifecycle checks must pass on each major.

### 2.4 Still unproved and how to close it

- Matching vendor server and core mapping/attach/worker lifecycle
  contracts, including real exported symbols, private shared-index
  lookup ABI and callback order: supply and independently review the
  exact roster in #534, then build/link/run the correct path.
- Terminal outcome/owner/generation invariants, correct policy
  database, cancellation and shutdown: focused normal-operation
  canary with metadata-only outcome and lifecycle observations.
  A successful reconnect or a registration count is not independent
  proof of live configured policy enforcement.
- The exact documented configuration transition and pending-REQUIRE
  behavior: resolve with retained source/documentation and owner
  decision if a genuine policy/compatibility change is proposed.
  Do not force a modified expected result.
- Actual rebuilt package provenance and selected toolchain: obtain
  new diagnostic artifacts keyed to the corrected patch HEAD.
  Separate earlier #532 supply is not evidence of this replacement.

## 3. Single-owner lane handoff and evidence gates

- **Implementer (one assigned lane per extension):** use the fixed
  source and the minimum corrective work above to deliver a new
  review-ready, non-auto-applied patch, exact scope, original and
  postimage hashes, static apply check and outstanding per-version
  API evidence. Do not implement both competing designs in parallel.
- **Supply/build/canary lane:** bind the accepted implementation
  HEAD, exact PG SDK/server/import library and compiler/tool closure,
  actual build and loaded DLL, SQL, license/notice and diagnostic
  original hashes. Distinct PG15–18/PG19 lifecycle or compatibility
  paths require distinct proof. Do not substitute old package supply.
- **Muse:** allocate fresh explicitly scoped individual approvals
  and dispatch only after reviewed technical gates; no old-run
  replay or reused unrelated approval pointer. Each run has one
  attempt and one target version and its own genuine approval
  record. Obtain success receipt and independently checked raw
  metadata only within the separately approved scope.
- **Independent reviewer:** verify exact identity, per-slot
  applicable tests and cleanup against the fixed criteria before
  counting diagnostic pass. Do not treat compile success, source
  application, a successful API response, or a row-count-only
  canary as functional acceptance.

Unresolved blockers are concrete: per-version core/SDK/export
evidence; reviewed replacement source implementing the above
invariants; actual rebuilt diagnostic originals and correct
independent canary results; the pg_tle pending-REQUIRE compatibility
decision if necessary. All ten slots remain pending until their
own evidence is accepted. Formal binding remains zero. This
handoff document itself adds no executable change or acceptance.
