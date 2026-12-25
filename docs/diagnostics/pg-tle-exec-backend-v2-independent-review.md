# Independent pg_tle EXEC_BACKEND lifecycle review — NO-GO

**Documentation-only proposal.** This is a second independent defensive
review of draft PR #469 at
`f3610b5cb53e1b2994c93517c859c472ee76d9fe`. It does not modify that
branch, implement a replacement C patch, change an adapter, change
expected outputs, or authorize diagnostic execution. Original build
supply #532 and other unrelated branches are untouched. No merge,
publication, signing, formal admission, or workflow dispatch.

## Independently observed source evidence

Fixed retained `aws/pg_tle@6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`
(v1.5.3) source archive: 161,369 bytes, SHA-256
`186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a`.
The archive root identifies the same commit. The retained LICENSE and
NOTICE correspond to the existing recipe. No new source, SDK or
failure artifact acquisition was performed.

The latest #469 replacement patch blob is
`a0149e034fe46ccba5dddac743b04f0de044fe5d`, 79,576 bytes, SHA-256
`1241e64cf5ceb8664f5e789c8f0709d7bd43e42d385af6477e6ffca273a934c8`.
Independent in-memory strict application of the fixed upstream
preimages: **48/48 exact hunks**, no fuzz, no filesystem extraction.
All five resulting source file hashes were checked; the two modified
lifecycle files match the replacement author's declared postimages.

| File | Source SHA-256 | Replacement SHA-256 |
|---|---|---|
| src/clientauth.c | ef26e9815ee18608e80abd9922676032d8e5d9bd4a67ad1526bd04a022bb85a1 | 16edef5a031944bffd3da8f7d4ec31304477922e607e237360bc7b3e83cae19c |
| src/passcheck.c | 77543f33bbb60659e6c135d8d1cac8a9c0f72ec8ef2cc3413b6e27e61ff95311 | 1cbf835d271a08a9da34d196e01dc4fa8008d9485b74564732849fc5d179fccc |
| include/compatibility.h | 3303e764afa1b45095125fa44aac21721b348d7fc85bdeececcfaf6211e5d35c | 56b39b47321158fb4f97572fa5503fda3e0c9bc450e031182efc713cbdc3d4c2 |
| src/tleextension.c | f0c13a8f8eb4bac590fcb00280d02ebf333daa544448704676302651dcfbd28e | 295e7922bb7e762e7e2d04fdb9199051a974ee80c2db623423b8312caa272195 |
| src/uni_api.c | 15b85eb5426f62ccd268bc597b0e856340de8f2fefcdc34b130ddba8490fbf3a | 248e9d85088276e781cd5b46679358a1cf19a9b540ef37752bdedc193a356836 |

This is source-level evidence only. The replacement author reports
checks against five PostgreSQL release tags and syntax/type checking.
The independent review has not obtained the exact matching core
source, EDB SDK/import libraries, actual MSVC linkage, or Windows
runtime evidence. Source application is not executable acceptance.

## Actual upstream configuration contract

The same retained `docs/04_hooks.md` SHA-256
`51571e404e1c7bb7eb201b09181033315430d093b9f2867f6593223c152ec18a`
(233–255) requires a restart to enable clientauth from disabled
to active; disabling is a reload operation. Its database and worker
count are postmaster settings. Password-check mode and database
selection have their separate reload contract (60–76).

Distinguish configured/pending activation, active configuration,
and actual live worker readiness. Pending activation must not be
reported as applied policy. Conversely, an unavailable worker for
an already active configuration must not be confused with an
intentional documented inactive configuration. The fixed upstream
`pg_tle_api.sql` 258–267 reload/reconnect sequence is a limited API
contract, not evidence of live authentication-policy execution.
Because the replacement adds a different pending-restart result for
REQUIRE, verify documented mode semantics and obtain the owner's
explicit decision before treating this difference as compatible;
do not change the fixed SQL or expected output.

## Progress compared with the first #469 proposal

The replacement separates postmaster creation and attempted
existing-only attachment, adds layout/initialization validation,
separates startup configuration from per-worker readiness and
generation, corrects client result cleanup to exclusive locking,
introduces one-shot password-check workers, and adds normal
completion/cancellation cleanup. These are useful defensive
directions, but do not yet close all normal operational failures.

PG15–18 now attempts read-only shared-index lookup through a local
hash descriptor; PG19 uses the separate shared-memory callback API.
The claimed core contracts, actual exported symbols, Windows mapping,
lock ordering, local descriptor lifetime, callback order, and
availability at the relevant extension initialization stage require
independent exact-version evidence. Do not fall back to an
allocation-capable attach call in a child when an existing-only
mechanism is unavailable or cannot be verified.

## Remaining blockers in the replacement

The following are normal-operation reliability/policy invariants,
not instructions for circumventing a policy or inducing a failure.
References are to lines in the reviewed replacement patch blob.

1. **Terminal outcome and ownership are not closed.** The general
   failure recovery of an outstanding shared request must not
   produce a state that looks like a normal successful policy
   completion. Review clientauth patch 637–655 and passcheck
   1568–1583 together with their result-consumption paths. An
   ordinary worker retirement or failure concurrent with another
   normal request must preserve the current owner's explicit
   terminal failure until it is consumed, or until that specific
   owner is authoritatively confirmed gone. Scrub/reuse only after
   ownership and completion are resolved. Require a distinct
   terminal outcome and request identity in addition to worker
   readiness/generation, and prove neither worker lookup nor slot
   reclamation can substitute an unvalidated outcome for a real
   policy decision. No diagnostic execution before this invariant
   is corrected and reviewed.

2. **Separate dynamic-worker lifecycle and database identity.**
   Passcheck's initiating process validates a database name, but the
   worker still uses its own reloadable database setting (patch
   1845–1861). Under a routine configuration reload, prove that the
   same documented policy database is used for the owned request.
   Bind its authoritative identity and effective configuration
   generation; validate at worker startup with the actual supported
   PG API. The current-database path must remain unchanged, and the
   documented privilege boundaries must remain intact.

   The proposal uses positive startup/shutdown API observations, but
   the waits at 1713/1797 have not been shown to be bounded by the
   request deadline. Normal availability publication and error
   cleanup also precede demonstrated worker retirement
   (1784–1799, 1930–1967). Preserve the intended one-worker lifecycle,
   prevent stale work/status from affecting the next request, and
   prove completion/retirement under normal cancellation or restart.
   A termination request is not proof of completed shutdown.

3. **Configuration and generation synchronization.** A readiness
   state after database initialization is not by itself proof of
   coherent effective configuration for each request. Under normal
   reload or worker reinitialization, validate the applicable mode
   and policy generation; do not reroute already owned work. Verify
   synchronized request acceptance, completion and retirement,
   including several worker slots, initial readiness and orderly
   worker restart. A live PID alone is not a generation-qualified
   identity. Distinguish graceful exit callbacks from failures where
   callback execution is not guaranteed, and account for normal
   process-identity reuse.

4. **Initialization, memory and cleanup lifetime.** The original
   shared state includes direct lock and CV references
   (clientauth.c 166–190, 762–794; passcheck.c 97–113, 585–599).
   Verify the actual Windows shared mapping and address contract
   before treating those references as valid in a child. Validate
   the exact region/layout and synchronization state; no mixed DLL
   generations. Review the entire request-publication versus
   cleanup-registration lifetime, error/interrupt paths, lock order,
   callback context validity and C error-unwinding behavior. Do not
   hold a lock while waiting for a worker or teardown that needs it.
   Ensure no orphaned requests or retained sensitive request data on
   normal cancellation, completion or controlled failure.

## Design alternatives and recommendation

- **Preferred: preserve the documented restart contract.** One
  postmaster-owned initialization epoch; an existing-only child attach;
  explicit pending/effective mode and per-worker readiness; separate
  generation-qualified request ownership, explicit terminal results
  and safe cleanup; retain dynamic password-check lifecycle and the
  correct policy database per request. This minimizes scope and
  protects the original API/SQL behavior. Both version-specific attach
  paths and the unresolved lifecycle invariants must be proved first.
- **Always-registered supervisor/idle-worker alternative:** may
  separate activation from registration, but changes disabled-mode
  resource use and raises additional database connection and
  reconfiguration responsibilities. The current upstream contract
  expressly uses restart for activation, so do not adopt this more
  invasive approach without a separate documented contract.
- **Supported handle/IPC broker alternative:** a version-supported
  generation-scoped channel could simplify request ownership and
  process-local access. Its suitability during preload, authentication
  hooks and normal worker lifecycle is not proven; it requires a
  larger compatibility and cleanup review. Do not invent a private
  memory contract or replace the working legacy same-database path.

No alternative permits weakening a configured policy, masking a
worker failure, changing fixed expected outputs, or pretending
startup registration proves actual policy invocation.

## PG15–19 exact ABI/source evidence to acquire

Bind the actual EDB PostgreSQL 15.20, 16.16, 17.12, 18.7 and 19.0
Windows x64 server headers, generated/port headers, import library
and postgres.exe to their exact versions and hashes. Verify
declarations and actual exports (or macro/inline identity) per
version; not all candidates below need be direct exported functions.

- `postgres.h`, `fmgr.h`, `miscadmin.h`,
  `storage/{pg_shmem,shmem,lwlock,condition_variable,ipc,proc,procarray,latch}.h`,
  appropriate hash-table and generated LWLock headers,
  `port/atomics.h`, `postmaster/{bgworker,bgworker_internals,postmaster,interrupt}.h`,
  `libpq/{auth,libpq-be}.h`, `commands/{user,dbcommands}.h`,
  `utils/{guc,elog,memutils,resowner,snapmgr,timestamp}.h`,
  `access/xact.h`, `executor/spi.h`, relevant Windows port/loader headers.
- For PG15–18: actual shared-index header/entry layout, existing-only
  lookup semantics and local hash descriptor lifetime; selected
  backend exports/globals, lock and memory initialization. For PG19:
  actual `RegisterShmemCallbacks`/requested-structure attach
  lifecycle, initialization and code-path contracts. For both:
  `process_shared_preload_libraries_in_progress`,
  `IsUnderPostmaster`, `IsBinaryUpgrade`, relevant shmem hooks,
  shared locks/CVs and complete region address/layout validation.
- Actual worker registration/status/startup/shutdown, connection
  identity, `BGW_NEVER_RESTART`, event and bounded wait APIs,
  process ownership and exit cleanup contracts (including limits
  of exit callbacks); GUC reload, authentication/password-check
  hook variables, SPI/transaction/snapshot/resource and error
  cleanup functions. Verify original extension SQL exports and both
  worker-entry exports; separately identify any extra imports.
- Matching version-specific core source: postmaster and EXEC_BACKEND
  child launch/initialization (postmaster/launch_backend or
  equivalent), Win32 shared mapping, shared-memory allocation/index
  and request/attach hooks, dynahash and lock/CV implementations,
  process ownership, background worker status/retirement, GUC
  reload, auth/password-check hooks and normal shutdown. Use the
  exact EDB correspondence, not a claim based only on upstream tags.

MSVC compiler/linker, actual selected WinFlexBison executable and
generated source, rebuilt package/DLL/SQL/license/notice hashes and
actual loaded DLL evidence must also be fixed.

## Acceptance gates (proposed, not run)

1. Correct the identified invariants in an independently reviewed
   minimal patch; verify actual Windows compile/link, exports and
   exact source/fixture/provenance. No prior supply on a different
   patch HEAD is proof of correctness.
2. One separately approved clean isolated canary for each distinct
   attachment contract (PG15–18 path, then PG19 callback path).
   Confirm sole creator, existing-only attach, matching layout and
   actual worker readiness; failure must be explicit and safe,
   without unintended writes, unexpected crash, stranded request,
   or false positive policy result.
3. Verify documented setting transitions, including pending restart
   and actual activation after restart; normal configured allow and
   normal intended reject decisions with benign owner-approved
   isolated policy fixtures; clientauth and both passcheck modes,
   actual policy invocation, multi-worker/request behavior, normal
   reload, cancellation, worker retirement/restart and server
   shutdown. Bind effective policy database and generation, exact
   outcome and cleanup. Use no external targets, no real credentials,
   no bypass testing and no raw credential-bearing evidence.
4. Original SQL: fixed 26 fixture members, 10/10 REGRESS with
   original expected unchanged, in addition to actual policy and
   lifecycle evidence. Retained official normal-function TAP
   materials are present:
   - `test/t/001_pg_tle_shared_lib.pl`, SHA-256
     a930a9677c2de772980545426a69ba34d1d1424a1ff07f7387eaceb204bd7402
   - `test/t/004_pg_tle_clientauth.pl`, SHA-256
     65f9c4b9f6a5887bad03dbdcef3d73adf2d8b307e154df233ae6eacea2c43dcd
   - `test/t/005_pg_tle_passcheck_clusterwide.pl`, SHA-256
     91587196cb3412960ed186aa8591c150489e6fc8982b95d5783b951bc96351a0

   Bind and review the relevant normal-operation tests and actual
   local prerequisites before separate authorization. This document
   does not run tests or authorize unrelated attack scenarios.
5. Only after accepted clean canaries, proceed to the other PG
   versions with fresh per-run approval and exact original pins.
   Do not change expected outputs or count source review as a
   passing diagnostic. Formal binding stays zero.

**Current decision:** #469 replacement's text applies to the fixed
retained source, but the above normal-lifecycle defects and independent
PG core/SDK/export/Windows execution evidence are unresolved. NO-GO
for diagnostic acceptance and promotion. This review-only branch adds
a single Markdown document and no executable patch or workflow.
