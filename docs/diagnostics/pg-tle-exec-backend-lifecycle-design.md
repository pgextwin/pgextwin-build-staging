# pg_tle Windows EXEC_BACKEND lifecycle — corrective design proposal

**Status: DESIGN REVIEW ONLY / NO-GO for diagnostic execution or acceptance.**
This document supplements draft PR #469, original patch HEAD
`e82ab708e3c82dac15641c46e44cae7a35f35bb1`.
It does not implement or validate a replacement C patch. The existing patch
bytes are unchanged. Do not treat this document, the existing patch, or the
rebuild-supply branch #532 based on that original patch as an approved
diagnostic binary. No merge, dispatch, formal admission, release, or signing
is authorized.

## Fixed scope and evidence boundary

- Upstream: `aws/pg_tle` v1.5.3, commit
  `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`, PostgreSQL 15–19, Windows x64.
- Preserve the upstream SQL and all original expected outputs, existing
  compatibility hunks, documented authentication/password-check policy
  behavior, privileges, and licensing notices.
- The old v2 diagnostic branches #374–378 bind 26 upstream fixture members
  and 10 REGRESS cases. The fixed `pg_tle_api.sql` contains normal
  configuration reload/reconnect operations. A successful reconnect alone
  is not proof that the configured policy actually executed.
- The draft patch and staging recipe were reviewed statically. Complete
  upstream source preimages, version-specific PostgreSQL implementation
  contracts, and the rebuilt executable artifacts have not been supplied
  to this review. The author's apply-check claim is not an independent
  apply-check in this review.

## Required corrective design

### 1. Ownership and attachment

The postmaster is the exclusive creator of the extension's shared regions
and synchronization state during preload, in the hooks supported by each
target PostgreSQL version. Initialize the complete structure and the
synchronization objects before publishing readiness. Preserve hook chaining
and normal binary-upgrade/late-load rules defined by the upstream contract.

An EXEC_BACKEND child must attach to the existing, fully initialized
region. The attachment path must not create a missing region. Select an
existing-region-only mechanism **after** checking the actual API contract
and source for PG15–19; this document does not assume an unverified
function or symbol exists. Check the expected structure/layout and
initialization state before use. Missing/inconsistent state must produce
an explicit safe failure according to the documented policy, without
writing a partial shared region or proceeding with uninitialized state.
A check after an allocation-capable operation is insufficient.

Client authentication and password checking have different worker
lifecycles; their state and attachment obligations must be reviewed
separately. A new shared layout requires compatible processes and a clean
server restart, not mixed old/new DLL processes.

### 2. Worker readiness and configuration transitions

Postmaster registration, a worker process being started, and a worker
being ready to perform the configured policy are distinct states.
Track the actual initialized/live readiness under the appropriate
synchronization and worker generation; a boolean recording only the
startup setting or registration decision is not readiness.

A worker may publish ready only after the necessary shared state and its
normal database/policy initialization have succeeded. A worker that is
stopping or unavailable must no longer be considered ready. Preserve the
upstream configuration contract for disabled, enabled, and any required
mode. Where the upstream contract permits live activation, prove that the
normal workers can become ready across that transition. Where the
contract requires restart, expose the pending restart explicitly. Do not
change established policy semantics merely to make the regression output
match.

For a configured policy, unavailable state must not be silently treated as
successful policy enforcement. Preserve the documented policy decision,
bounded waiting/error behavior and existing hook ordering. No authentication
or password-check weakening is acceptable. Apply the same readiness and
request ownership review to normal dynamically registered password-check
workers, including request completion and cleanup.

### 3. Normal teardown and recovery

Define and review all normal lifecycle transitions from initialization to
ready, configuration reload, worker restart, and graceful shutdown. Publish
the safe unavailable/stopping state when required, complete or release
owned requests using the documented result, and ensure that waiting
connections and worker resources are not stranded. The generation and
synchronization design must prevent stale readiness from being interpreted
as a current live worker. A failed initialization must not be reported as
a successful startup.

## Before an executable patch can be proposed

1. Supply the complete, fixed upstream source and license/notice
   provenance, including `src/clientauth.c`, `src/passcheck.c`, the preload
   initialization/cleanup callers, and the authoritative configuration and
   worker behavior documentation. Record commit, exact bytes, hashes, and
   relevant source/PG API version evidence. Identify the real existing-only
   attachment contract and verify every caller and normal cleanup path on
   all five PostgreSQL versions.
2. Resolve the existing draft's missing-region and worker-readiness
   concerns in the actual source, without changing original test
   fixtures or diminishing the configured policy. Independently apply
   check the resulting minimal patch against the fixed source, review the
   complete patched preimage/postimage, and retain prior compatibility
   hunks.
3. Bind the exact compiler/linker and SDK for each PG version, and the
   actual selected WinFlexBison executable, its version and provenance.
   The existing adapter's fallback archive pin alone does not identify
   an executable selected from PATH. Record actual generated-source,
   DLL/SQL/package/notice hashes and dependencies, with approved
   diagnostic-only rebuilt artifacts.

## Acceptance observations (post-rebuild; not executed here)

- Start with one separately approved clean isolated Windows canary.
  Verify correct DLL, exact SDK, normal preload, postmaster-only
  initialization, actual child attachment and worker readiness.
  Advance to the remaining PG versions only after that canary passes.
- Verify the documented configuration modes and normal reload/restart
  transitions using isolated, owner-approved benign policy scenarios.
  Confirm that normal valid operations succeed and normal rejected
  operations retain their intended policy decision; do not use real
  credentials, external connections, or record sensitive inputs.
- Verify normal client authentication and password-check worker
  lifecycle, actual policy invocation, worker restart and graceful
  shutdown, completion of owned requests, deterministic safe error
  reporting and cleanup. No unexpected crash, hang, stranded worker or
  silent policy success is acceptable.
- Run the original fixed 10/10 REGRESS cases against the rebuilt DLL,
  with exact fixtures and expected outputs; include the existing
  extension/GUC/API, datatype, ACL and management coverage. Do not
  substitute altered expected outputs or treat a passing API suite alone
  as authentication-lifecycle acceptance.
- Use only separately approved, exact, single-attempt diagnostic runs
  with fresh approval records bound to their own head/SDK/original,
  isolated loopback and ownership controls, and independent metadata
  evidence review. Preserve formal binding count zero until a separate
  formal decision.

**Current disposition:** source-level design ready for the build-lane
owner's review, executable implementation and diagnostic acceptance HOLD
pending the evidence above. No current slot is added to the diagnostic
or formal totals by this document.
