# pg_tle PG17.12 / PG19.0 Canary Diagnostic Readiness & Missing Supply Inventory

**Status: DIAGNOSTIC-ONLY DRAFT PR (NO-GO for formal admission, publication, signing, merge, or unapproved CI dispatch).**

- **Target patch proposals referenced (untouched)**:
  - `pgextwin/pgextwin-build-staging#537` — branch `rehearsal/pg-tle-exec-backend-lifecycle-v3-proposal`, HEAD `6b7d7b138c01b4e2ca01ffd75e7550b97ce258d7`, inert replacement patch `extensions/pg_tle/patches/exec-backend-lifecycle-v3.PROPOSAL.patch` (98,356 B, SHA-256 `c2e1d8c4f2c2f97d875a8475cff3e6239d3c773a6f8a4b49cd3ff190fbc33be2`, layout version 2, **NO-GO**).
  - `pgextwin/pgextwin-build-staging#469` — branch `rehearsal/pg-tle-exec-backend-patch-proposal`, HEAD `f3610b5cb53e1b2994c93517c859c472ee76d9fe`, v2 baseline patch `extensions/pg_tle/patches/win32-msvc-compat.patch` (79,576 B, SHA-256 `1241e64cf5ceb8664f5e789c8f0709d7bd43e42d385af6477e6ffca273a934c8`, layout version 1, **NO-GO**).
- **Governance boundaries respected**:
  - No modifications to `#537`, `#469`, `#534`, `#535`, `#532`, `#374`–`#378`, `main`, `extensions/pg_tle/adapter.ps1`, `extensions/pg_tle/extension.json`, or `extensions/pg_tle/patches/*`.
  - Original upstream `aws/pg_tle@6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b` (v1.5.3) **26/26 fixture members** (10 REGRESS SQL + 12 expected including `_1` alternates + `LICENSE`, `NOTICE`, `Makefile`, `regress.conf`) and `scripts/run-upstream-regress.py` (Git blob `123fc7452d875483a4d8b742ee1c1ec2a58390ca`) are **100% unmodified**.
  - Formal admission/binding count remains **0**; no publish, release, signing, merge, or workflow dispatch performed.

---

## 1. What Is Executable Today Using Existing Supply Only

Using **only** already-existing, SHA-256-pinned staging supplies (without building or selecting `#537` v3 / `#469` v2 prematurely), this branch provides a **strictly single-slot dispatchable** Windows `LocalService` (`S-1-5-19`, non-elevated, outbound-egress firewall-blocked) canary diagnostic workflow (`.github/workflows/fleet-rehearsal.yml`) for **PG17.12** (PG15–18 `ShmemIndex` read-only lookup ABI path) and **PG19.0** (PG19 `RegisterShmemCallbacks` ABI path):

| Capability | PG17.12 (`pg17-12`) | PG19.0 (`pg19-0`) | Notes |
|---|---|---|---|
| Single-slot `workflow_dispatch` with fail-closed approvals & fresh `sdk_preflight` | Ready (`canary-pg-tle-pg17-12-v1`) | Ready (`canary-pg-tle-pg19-0-v1`) | `concurrency: group: canary-pg-tle-single-slot-v1`; strictly 1 slot per dispatch |
| Existing staged binary baseline (pinned in `ci/pin-<slot>.json`) | Artifact `17817455258` (`rebuild-supply-pg_tle-pg17-a1`, 82,237 B, outer SHA `ba407716...`, DLL `4acf4e01...`, 37 exports) | Artifact `17817320821` (`rebuild-supply-pg_tle-pg19-a1`, 82,266 B, outer SHA `6050ef61...`, DLL `3b57867e...`, 37 exports) | Built by PR `#532` (`599cd0b8`, Run `51705332138`) from **superseded `#469` v1 (`e82ab708`)** — **baseline/harness verification ONLY; NEVER certifies `#537` v3 or `#469` v2** |
| Official EDB Windows x64 SDK ZIP (pinned SHA-256) | `postgresql-17.12-4-windows-x64-binaries.zip` (386,261,230 B, SHA `a8cc32b7...`, 22,222 entries) | `postgresql-19.0-4-windows-x64-binaries.zip` (68,540,492 B, SHA `f46b3a4e...`, 4,527 entries) | Authorized per dispatch via `allow_edb_get=true` + `sdk_preflight` |
| Read-only SDK ABI supply harvesting (`ci/prepare.py`) | Records bytes/SHA-256 of `postgres.lib`, `postgres.exe`, 32 `#537`-named server headers + `postgres.exe` PE export presence for 35 ABI symbols | Same for PG19.0-4 (explicitly checks `RegisterShmemCallbacks` / `ShmemRequestStructWithOpts`) | Harvested in-memory from the already-authorized EDB SDK ZIP; zero new download origins, zero raw data dumps |
| **Stage 1: Fixed 10/10 Upstream `REGRESS`** | 10/10 unmodified SQL & expected via `runner-v2.py` (`123fc745...`) | 10/10 unmodified SQL & expected via `runner-v2.py` (`123fc745...`) | Clean cluster, `contrib_regression`, exact `installedBefore == installedAfter` |
| **Stage 2: Canary Lifecycle & Worker Readiness Probes** | 6 isolated disposable `LocalService` clusters (all synthetic non-secret inputs, bounded timeouts, clean `pg_ctl -m fast stop` verified) | Same 6 isolated disposable clusters | Measures exact baseline gaps on v1 and serves as the full runtime acceptance harness once `#537` v3 / `#469` v2 artifacts are supplied |

### Stage 2 Canary Probe Matrix (`ci/probe.py`)

1. **`shmemOwnership`**:
   - Queries `pg_shmem_allocations` on the clean `shared_preload_libraries = 'pg_tle'` postmaster for both `pgtle_clientauth` and `pgtle_passcheck` (`hasOff`, `size`, `allocatedSize`).
   - Starts a separate cluster without `shared_preload_libraries = 'pg_tle'`, tests `PGOPTIONS="-c session_preload_libraries=pg_tle"`, confirms safe rejection (`FATAL`), server stays alive, and `0` partial `pgtle_*` shmem allocations exist.
2. **`pendingRestartContract`**:
   - Starts with `pgtle.enable_clientauth = 'off'`, confirms `0` `pg_tle_clientauth worker` processes.
   - SIGHUP `off -> on`: verifies non-skipped reconnect succeeds (upstream `004_pg_tle_clientauth.pl` #8 / `pg_tle_api.sql`) and records boolean `pendingRestartLogObserved`.
   - SIGHUP `off -> require`: records exact structured outcome (`REJECTED` / `ALLOWED` / `CLIENT_TIMEOUT`) for non-skipped role and verifies skipped admin still connects (surfaces the pending-REQUIRE compatibility decision gate without altering expected).
3. **`activeClientauthReadinessAndPolicy` + `workerRestartRecovery`**:
   - Starts with `pgtle.enable_clientauth = 'on'`, `clientauth_db_name = 'postgres'`, `clientauth_num_parallel_workers = 2`, skip user + skip DB.
   - **Worker readiness**: verifies 2 `pg_tle_clientauth worker` rows connected to `datname = 'postgres'` in `pg_stat_activity`.
   - Registers benign synthetic policy incrementing `public.canary_auth_seq` and rejecting `canary_deny_user`:
     - Allow user succeeds + sequence increments (proves actual worker execution, not bypass).
     - Deny user rejected with exact synthetic policy error + sequence increments.
     - Skip user and skip database succeed without policy denial.
     - **Concurrent competing requests**: 4 simultaneous connections (2 allow + 2 deny) against 2 workers — verifies exact 2/2 allow, 2/2 deny, 0 timeouts, sequence += 4.
     - **SIGHUP `on -> off -> on`**: deny user allowed when `off`, rejected again when re-enabled `on`.
     - **`require` with unregistered function**: non-skipped allow user rejected, skipped user allowed.
     - **Worker termination & restart recovery**: terminates 1 worker via `pg_terminate_backend`, polls until 2 ready workers exist on `postgres` with a new PID, verifies post-restart allow + deny policy enforcement and sequence increment.
4. **`invalidClientauthDbFailClosed`**:
   - Starts with `pgtle.enable_clientauth = 'on'`, `pgtle.clientauth_db_name = 'nonexistent_canary_db'`, admin on skip list.
   - Verifies `0` workers connected to `'nonexistent_canary_db'`; non-skipped connection is **never** silently allowed (records `ERROR_REJECTED` vs `CLIENT_TIMEOUT` vs `SILENTLY_ALLOWED` within a bounded 15s timeout).
5. **`clusterwidePasscheckLifecycle`**:
   - Starts with `pgtle.enable_password_check = 'on'`, `pgtle.passcheck_db_name = 'passcheck_policy_db'`.
   - Cross-DB `ALTER ROLE` from `postgres` DB: denies `canary_pw_deny` (exact synthetic policy error + sequence increment), allows `canary_pw_allow` (+ sequence increment), runs 3 consecutive back-to-back cross-DB checks (slot reclamation), verifies nonexistent `passcheck_db_name` clean error and `require` mode with unregistered policy fail-closed.
6. **`maxWorkerExhaustionStartup`**:
   - Starts with `pgtle.enable_clientauth = 'on'`, `max_worker_processes = 1`, `pgtle.clientauth_num_parallel_workers = 4` (upstream `004_pg_tle_clientauth.pl` #16); confirms postmaster cleanly refuses startup with no leftover `postmaster.pid`.

> **Important status guard**: While `ci/pin-pg17-12.json` and `ci/pin-pg19-0.json` point to superseded `#532` v1 supply (`supplyKind: "SUPERSEDED_V1_BASELINE_PR532"`), `ci/probe.py` reports `status: "PASS_HARNESS_BASELINE_V1_NOT_TARGET_PATCH"`, `certifiesPr537V3: false`, `certifiesPr469V2: false`, and `rebuiltSupplyRequiredForTargetPatches: true`. A run on existing v1 supply **cannot** be mistaken for `#537` v3 or `#469` v2 acceptance.

---

## 2. Impossible Without New Supply / Missing Supply Inventory (不可能分・必要供給一覧)

The following items **cannot** be executed or certified using existing supply and require separate review, owner decision, or newly produced supply before `#537` v3 (`6b7d7b13`) or `#469` v2 (`f3610b5c`) can be tested in this canary lane:

| # | Missing / Blocked Supply Item | Target Scope | Current State & Why Impossible Today | Required Supply / Resolution |
|---|---|---|---|---|
| **S1** | **Rebuilt Windows x64 unsigned diagnostic original ZIP + SPDX + DLL for `#537` v3 (`6b7d7b13`)** | PG17.12 & PG19.0 (then PG15.20 / 16.16 / 18.7) | **Not built.** `#537` is NO-GO inert proposal (`exec-backend-lifecycle-v3.PROPOSAL.patch`, SHA `c2e1d8c4...`, layout v2); `adapter.ps1` does not select it. Existing `#532` artifacts (`17817455258` / `17817320821`) were compiled from superseded `#469` v1 (`e82ab708`, SHA `1bde4986...`) and **must not** be reused. | Separate reviewed single-owner rebuild-supply PR + Windows MSVC build producing fresh `pg_tle-v1.5.3-pg{17,19}-windows-x64.zip`, `.spdx.json`, `SHA256SUMS.txt`, 37 PE exports, new `lib/pg_tle.dll` SHA-256 (distinct from v1 & F16), plus exact MSVC `cl.exe`/`link.exe`/Windows SDK, `win_flex.exe` path/version/SHA-256, and generated `src/guc-file.c` SHA-256 provenance. |
| **S2** | **Rebuilt Windows x64 unsigned diagnostic original ZIP + SPDX + DLL for `#469` v2 (`f3610b5c`)** (if comparative v2 canary is also requested) | PG17.12 & PG19.0 | **Not built.** `#469` v2 (`win32-msvc-compat.patch`, SHA `1241e64c...`, layout v1) has no Windows MSVC artifact (PR `#532` was built from old `#469` v1 `e82ab708`). | Separate reviewed rebuild supply if v2 runtime comparison is wanted; otherwise supersede v2 cleanly once `#537` v3 is independently reviewed and approved. |
| **S3** | **Independent technical review & GO decision on `#537` (`6b7d7b13`) + single-patch adoption** | `#537` vs `#469` | Both `#537` and `#469` remain OPEN draft with 0 independent GO approvals; adapter patch unification is undecided. | Independent source/lifecycle review of `#537` v3 confirming resolution of `#534`/`#535` blockers and explicit authorization to build a diagnostic-only rebuild supply. |
| **S4** | **EDB Windows x64 SDK header / `postgres.lib` / `postgres.exe` ABI & export proof** | PG17.12-4 & PG19.0-4 (and PG15.20-4 / 16.16-4 / 18.7-4 before expansion) | No local Windows EDB SDK or MSVC toolchain exists on this Linux host; `#537` v3 has never been compiled/linked against real EDB Windows headers/import libs. | Dispatching PG17.12 & PG19.0 once in this PR harvests `sdkAbiSupplyInventory` (header & `postgres.lib` SHA-256s) and `postgresExeAbiExports` (35 symbols) directly from official EDB SDK ZIPs; full compilation/link proof still requires **S1** MSVC build logs + `dumpbin /exports` & `/dependents`. |
| **S5** | **Matching vendor/core source or equivalent runtime contract evidence** | PG15–18 (`ShmemIndex`/`UsedShmemSegAddr`/`HASH_ATTACH`) & PG19 (`RegisterShmemCallbacks`/`ShmemRequestStructWithOpts`) | `#537` requires proof against actual installed EDB Windows binaries/headers (Win32 `EXEC_BACKEND` shmem mapping, `LWLock`/`ProcArray`/CV lock order, static worker replacement & `BGWH_STOPPED` handle lifetime). | Supply matching EDB/PostgreSQL source correspondence or independently reviewed ABI + MSVC build + canary runtime receipt on PG17.12 and PG19.0. |
| **S6** | **Owner/upstream compatibility policy decisions** | `#537` v3 & `#469` v2 | Two open behavioral policy gates noted in `#534`/`#535`/`#537`: (1) pending-restart `off -> require` fail-closed vs upstream behavior; (2) `passcheck` ambiguous worker-retirement slot quarantine vs authoritative reaper. | Explicit owner decision recorded before any promotion beyond diagnostic canary. |
| **S7** | **Optional upstream Perl TAP suite runtime supply** (`001_pg_tle_shared_lib.pl`, `004_pg_tle_clientauth.pl`, `005_pg_tle_passcheck_clusterwide.pl`) | PG17.12 & PG19.0 | Not bundled in `fixtures/` (26/26 fixed REGRESS members only) and requires Strawberry/MSYS Perl + `PostgreSQL::Test::Cluster` + separate authorization. | This PR's Python `ci/probe.py` covers the core scenarios of `001`/`004`/`005` natively without adding Perl dependencies; add official TAP files only if separately authorized with pinned Perl/TAP supply. |
| **S8** | **Remaining 3 PG major slots (PG15.20, PG16.16, PG18.7)** | Expansion after canary | Explicitly gated behind independent acceptance of both PG17.12 and PG19.0 canaries per `#537` and `#469`. | Supply matching rebuilt artifacts + individual slot approvals only after PG17.12 and PG19.0 canaries pass and are independently accepted. |

---

## 3. Single-Slot Dispatch & Future Pin-Swap Procedure (For Muse / Authorized Operator)

### A. Dispatching Existing-Supply Baseline / SDK ABI Harvest (Single Slot Only)

Run **PG17.12 first**, then **PG19.0 separately** (never concurrently):

- **PG17.12 inputs**:
  - `pg_slot`: `pg17-12`
  - `extension`: `canary-pg-tle-pg17-12-v1`
  - `expected_commit`: `<EXACT_40_HEX_HEAD_SHA>`
  - `allow_edb_get`: `true`
  - `allow_prior_artifact`: `true`
  - `sdk_preflight`: `v1:canary-pg-tle-pg17-12-v1:<HEAD_SHA>:<UTC_EPOCH>:<APPROVAL_RECORD_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
- **PG19.0 inputs**:
  - `pg_slot`: `pg19-0`
  - `extension`: `canary-pg-tle-pg19-0-v1`
  - `expected_commit`: `<EXACT_40_HEX_HEAD_SHA>`
  - `allow_edb_get`: `true`
  - `allow_prior_artifact`: `true`
  - `sdk_preflight`: `v1:canary-pg-tle-pg19-0-v1:<HEAD_SHA>:<UTC_EPOCH>:<APPROVAL_RECORD_SHA256>:f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80`

### B. Swapping Pin After `#537` v3 (or `#469` v2) Rebuild Supply Exists

Once **S1** (or **S2**) produces a reviewed unsigned diagnostic artifact for PG17.12 / PG19.0, **only** these two places need updating (zero changes to `fixtures/`, `scripts/run-upstream-regress.py`, or `ci/probe.py`):

1. `ci/pin-pg17-12.json` (or `ci/pin-pg19-0.json`): update `artifact`, `outerMembers`, `innerMembers`, and `canaryGovernance.supplyKind` (`"CANDIDATE_PR537_V3"` or `"CANDIDATE_PR469_V2"`) + `canaryGovernance.stagedArtifactBuiltFromPatch`.
2. `.github/workflows/fleet-rehearsal.yml`: update the matching slot's `artifactSha` literal in Step 1's approval-digest exclusion check.
