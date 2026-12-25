# pg_tle Windows EXEC_BACKEND lifecycle — replacement C patch implementation & canary verification conditions

**Status: DRAFT PATCH PROPOSAL (updated per `docs/diagnostics/pg-tle-exec-backend-lifecycle-design.md` at `48acc549`) — pending independent review, MSVC rebuild, and isolated Windows canary verification.**
No formal admission, publication, signing, CI dispatch, or merge is performed or authorized by this commit.
`docs/diagnostics/pg-tle-exec-backend-lifecycle-design.md` is retained unchanged as the independent design review record.

## 1. Upstream Source, License, and Patch Provenance

- Upstream repository: `aws/pg_tle`
- Upstream ref / commit: `v1.5.3` / `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`
- Target matrix: PostgreSQL 15.20, 16.16, 17.12, 18.7, 19.0 (Windows x64, `EXEC_BACKEND`, MSVC `/std:c11` for PG 15–18 and `/std:c17` for PG 19)
- Original upstream SQL fixtures and expected outputs (`test/sql/*.sql`, `test/expected/*.out`, 10 REGRESS cases): **unmodified**
- Existing `main` compatibility hunks (`include/compatibility.h`, `src/tleextension.c`, `src/uni_api.c`): **preserved byte-for-byte**
- Exported DLL symbol surface (`Pg_magic_func`, `_PG_init`, `_PG_fini`, `clientauth_launcher_main`, `passcheck_worker_main`, plus 16 `PG_FUNCTION_INFO_V1` SQL functions): **unchanged**

### Upstream Preimage / License / Postimage File Hashes (SHA-256)

| File | Role | Bytes | SHA-256 |
|---|---|---:|---|
| `src/clientauth.c` | upstream preimage (`6340fd2e`) | 29,424 | `ef26e9815ee18608e80abd9922676032d8e5d9bd4a67ad1526bd04a022bb85a1` |
| `src/passcheck.c` | upstream preimage (`6340fd2e`) | 19,056 | `77543f33bbb60659e6c135d8d1cac8a9c0f72ec8ef2cc3413b6e27e61ff95311` |
| `src/uni_api.c` | upstream preimage (`6340fd2e`) | 933 | `15b85eb5426f62ccd268bc597b0e856340de8f2fefcdc34b130ddba8490fbf3a` |
| `src/tleextension.c` | upstream preimage (`6340fd2e`) | 158,869 | `f0c13a8f8eb4bac590fcb00280d02ebf333daa544448704676302651dcfbd28e` |
| `include/compatibility.h` | upstream preimage (`6340fd2e`) | 21,497 | `3303e764afa1b45095125fa44aac21721b348d7fc85bdeececcfaf6211e5d35c` |
| `docs/04_hooks.md` | upstream hook & GUC contract | 18,084 | `51571e404e1c7bb7eb201b09181033315430d093b9f2867f6593223c152ec18a` |
| `LICENSE` | upstream & `extensions/pg_tle/licenses/LICENSE` (exact match) | 10,142 | `09e8a9bcec8067104652c168685ab0931e7868f9c8284b66f5ae6edae5f1130b` |
| `NOTICE` | upstream & `extensions/pg_tle/licenses/NOTICE` (exact match) | 119 | `998b4d010da84e61ef19c7d14a70dce411f07999d596302bc4fe90ace9804d89` |
| `src/clientauth.c` | patched postimage | 54,734 | `16edef5a031944bffd3da8f7d4ec31304477922e607e237360bc7b3e83cae19c` |
| `src/passcheck.c` | patched postimage | 34,235 | `1cbf835d271a08a9da34d196e01dc4fa8008d9485b74564732849fc5d179fccc` |
| `extensions/pg_tle/patches/win32-msvc-compat.patch` | full staging patch | 79,576 | `1241e64cf5ceb8664f5e789c8f0709d7bd43e42d385af6477e6ffca273a934c8` |

## 2. Verified PostgreSQL 15–19 Shared Memory & Worker API Evidence

Checked directly against `postgres/postgres` exact release tags `REL_15_20`, `REL_16_16`, `REL_17_12`, `REL_18_7`, and `REL_19_0`:

### Existing-Region-Only Child Attachment Contract

1. **PostgreSQL 15.20 – 18.7 (`PG_VERSION_NUM >= 150000 && PG_VERSION_NUM < 190000`)**:
   - `ShmemInitStruct()` (`src/backend/storage/ipc/shmem.c`) uses `hash_search(ShmemIndex, name, HASH_ENTER_NULL, foundPtr)` and allocates a new entry + shared memory chunk when missing; therefore it is **never called in `EXEC_BACKEND` child processes** (`IsUnderPostmaster`).
   - Verified existing-only lookup contract across `REL_15_20`, `REL_16_16`, `REL_17_12`, `REL_18_7`:
     - `src/include/storage/pg_shmem.h`: `extern PGDLLIMPORT void *UsedShmemSegAddr;`, `PGShmemHeader { int32 magic; ... void *index; }`, `PGShmemMagic`.
     - `src/include/storage/lwlock.h` + `lwlocknames.txt` (PG15–16) / `lwlocklist.h` (PG17–18): `extern PGDLLIMPORT LWLockPadded *MainLWLockArray;`, `ShmemIndexLock`, `AddinShmemInitLock`.
     - `src/include/storage/shmem.h`: `SHMEM_INDEX_KEYSIZE`, `SHMEM_INDEX_SIZE`, `ShmemIndexEnt`, `ShmemAddrIsValid()`, `ShmemAllocNoError`.
     - `src/backend/utils/hash/dynahash.c`: `hash_create("ShmemIndex", SHMEM_INDEX_SIZE, &info, HASH_ELEM | HASH_STRINGS | HASH_SHARED_MEM | HASH_ALLOC | HASH_DIRSIZE | HASH_ATTACH)` attaches a process-local `HTAB` to `seghdr->index` without allocating or mutating shared memory; `hash_search(htab, name, HASH_FIND, NULL)` under `LWLockAcquire(ShmemIndexLock, LW_SHARED)` performs a purely read-only lookup and never creates a missing entry.
   - Postmaster (`!IsUnderPostmaster`) remains the exclusive creator via `shmem_request_hook` (`RequestNamedLWLockTranche` + `RequestAddinShmemSpace`) and `shmem_startup_hook` (`ShmemInitStruct`).

2. **PostgreSQL 19.0 (`PG_VERSION_NUM >= 190000`)**:
   - In `REL_19_0`, `PGShmemHeader->index` and fixed `ShmemIndexLock` were replaced by internal `ShmemAllocator` and the first-class `RegisterShmemCallbacks()` / `ShmemRequestStructWithOpts()` API (`src/include/storage/shmem.h`, `src/backend/storage/ipc/shmem.c`, `src/backend/storage/ipc/ipci.c`, `src/backend/postmaster/postmaster.c`, `src/backend/postmaster/launch_backend.c`).
   - `RequestNamedLWLockTranche()` still runs in `shmem_request_hook` (`process_shmem_requests()` runs before `ShmemCallRequestCallbacks()` in `postmaster.c`), while struct reservation/init/attach use `RegisterShmemCallbacks()` with `flags = 0`.
   - Under `EXEC_BACKEND`, `SubPostmasterMain()` -> `AttachSharedMemoryStructs()` -> `ShmemAttachRequested()` calls `AttachShmemIndexEntry(request, false)` which performs `hash_search(ShmemIndex, name, HASH_FIND, NULL)` only, enforces `index_entry->initialized == true` and exact size match, sets `*options->ptr`, and invokes `attach_fn` (where layout/init validation runs). It never creates a missing region.

3. **Common Synchronization, Lifecycle, and Teardown APIs (verified across all 5 versions)**:
   - `port/atomics.h`: `pg_atomic_uint32`, `pg_atomic_init_u32`, `pg_atomic_read_u32`, `pg_atomic_write_u32`, `pg_write_barrier()`, `pg_read_barrier()`.
   - `storage/ipc.h` + `ipc.c`: `before_shmem_exit()`, `PG_ENSURE_ERROR_CLEANUP()` / `PG_END_ENSURE_ERROR_CLEANUP()` (runs after `LWLockReleaseAll()` while `MyProc`, LWLocks, CVs, and main shmem remain attached).
   - `storage/condition_variable.h`: `ConditionVariableTimedSleep()`, `ConditionVariableBroadcast()`, `ConditionVariableSignal()`, `ConditionVariableCancelSleep()`.
   - `postmaster/bgworker.h` + `bgworker.c`: `BGW_NEVER_RESTART`, `WaitForBackgroundWorkerStartup()`, `GetBackgroundWorkerPid()`, `TerminateBackgroundWorker()`, `WaitForBackgroundWorkerShutdown()`.
   - `utils/timestamp.h` + `storage/pmsignal.h`: `GetCurrentTimestamp()`, `TimestampDifferenceExceeds()`, `PostmasterIsAlive()`.

## 3. Mapping Corrective Design Requirements to C Patch

### 3.1 Ownership & Attachment (`src/clientauth.c` & `src/passcheck.c`)

- Both shared structs begin with an explicit validation header:
  - `magic` (`0x544C4541U` for `clientauth`, `0x544C4550U` for `passcheck`), `layout_version` (`1U`), `struct_size` (`sizeof(...)`), and `pg_atomic_uint32 init_state`.
- Postmaster (`!IsUnderPostmaster`) zeroes and initializes every field, `LWLock`, `ConditionVariable`, and slot, issues `pg_write_barrier()`, and only then publishes `init_state = READY`.
- `EXEC_BACKEND` children attach via existing-only lookup (`HASH_FIND` on PG 15–18; `RegisterShmemCallbacks` `AttachShmemIndexEntry` on PG 19) and validate `ShmemAddrIsValid(ss)`, `init_state == READY`, `pg_read_barrier()`, `magic`, `layout_version`, `struct_size`, and `ShmemAddrIsValid(ss->lock)`.
- Missing, uninitialized, or incompatible state clears the local pointer and reports an explicit safe `ERROR` without creating or writing any shared region.
- Preload gating (`process_shared_preload_libraries_in_progress`), binary-upgrade skip (`IsBinaryUpgrade` in `clientauth_init`), and hook chaining (`prev_shmem_request_hook`, `prev_shmem_startup_hook`, `prev_clientauth_hook`, `next_check_password_hook`) are preserved.

### 3.2 `clientauth` Worker Readiness, Configuration Transitions, and Teardown (`src/clientauth.c`)

- Tracks explicit per-worker state in `ClientAuthWorkerSlot workers[CLIENT_AUTH_MAX_PENDING_ENTRIES]`:
  - `state` (`NOT_STARTED`, `STARTING`, `READY`, `STOPPING`), monotonic `generation`, `pid`, `active_request_idx`, and `ready_cv`.
  - Records `configured_at_startup` and `num_workers` from postmaster startup separately from live worker readiness.
- `clientauth_launcher_main`:
  - Attaches existing shmem, increments `generation`, records `STARTING` + `MyProcPid`, and registers `before_shmem_exit(clientauth_worker_on_exit, 0)` **before** calling `BackgroundWorkerInitializeConnection()`.
  - Publishes `READY` and broadcasts `ready_cv` **only after** database connection and any pending SIGHUP reload succeed. Failed initialization never publishes `READY`.
  - `clientauth_sighup` uses `volatile sig_atomic_t` + `SetLatch(MyLatch)` (preserving `errno`), and reloads config outside CV sleep before executing policy.
  - Claims requests atomically under `LW_EXCLUSIVE` with `in_progress = true` and `worker_generation = my_gen`.
  - On exit (`SIGTERM`, `FATAL`, crash, or failed DB init), `clientauth_worker_on_exit` verifies matching `(generation, MyProcPid)`, transitions to `STOPPING`, fails any owned in-flight request with an explicit error, broadcasts `ready_cv`, and signals waiting clients.
- `clientauth_hook`:
  - Preserves upstream hook ordering, `FEATURE_OFF` early return, and user/database skip lists.
  - Preserves upstream `docs/04_hooks.md` / `004_pg_tle_clientauth.pl` #8 contract for pending restart when postmaster started with `pgtle.enable_clientauth = 'off'`:
    - `off -> on` without restart: logs explicit pending-restart `LOG` message and returns (matching upstream without altering `pg_tle_api.out`).
    - `off -> require` without restart: **fails closed** with explicit `ERROR` requiring server restart (no policy weakening).
    - `on/require -> off -> on/require` via SIGHUP: `ClientAuthentication_hook` remains installed across `EXEC_BACKEND` children so live toggle back to active works seamlessly.
  - When `configured_at_startup == true`: waits (bounded, `CLIENTAUTH_READY_TIMEOUT_MS`) for `workers[bgw_idx]` to be `READY` with live `BackendPidGetProc(pid)`; never treats unavailable workers as authentication success.
  - Guards slot lifetime with `PG_ENSURE_ERROR_CLEANUP(clientauth_request_cleanup, ...)` and bounded request wait (`CLIENTAUTH_REQUEST_TIMEOUT_MS`) with worker-death/generation detection and restart re-signaling; scrubs `PortSubset` and error strings on completion or abort.

### 3.3 `passcheck` Dynamic Worker Lifecycle and Cleanup (`src/passcheck.c`)

- Reviewed and implemented separately for its one-shot dynamic worker model:
  - Legacy same-DB mode (`pgtle.passcheck_db_name == ""`) is unchanged.
  - Cluster-wide DB mode validates `get_database_oid()` **before** acquiring the shared slot/LWLock, and releases `passcheck_ss->lock` **before** calling `RegisterDynamicBackgroundWorker()` (no LWLock held across catalog lookup or worker registration).
  - Binds each request to a monotonic `request_generation` passed via `worker.bgw_main_arg`, zero-initializes `BackgroundWorker`, and sets `bgw_restart_time = BGW_NEVER_RESTART`.
  - Uses `WaitForBackgroundWorkerStartup()` + bounded `ConditionVariableTimedSleep()` + `GetBackgroundWorkerPid()` liveness checks so worker startup failure or premature exit produces a deterministic `ERROR` instead of hanging.
  - `passcheck_worker_main` attaches existing shmem, matches `expected_gen`, registers `before_shmem_exit(passcheck_worker_on_exit, 0)`, connects to `passcheck_database_name`, transitions `worker_state = PASSCHECK_WORKER_READY` only after DB init succeeds, and writes results only if `request_generation == expected_gen`.
  - `PG_ENSURE_ERROR_CLEANUP(passcheck_request_cleanup, ...)` scrubs `PasswordCheckHookData` (preventing password retention in shared memory), terminates the dynamic worker, advances `request_generation` to invalidate any stale worker, and releases the slot. Normal completion calls `TerminateBackgroundWorker()` + `WaitForBackgroundWorkerShutdown()` so the dynamic worker slot is reclaimed promptly.

## 4. Local Pre-Submission Checks Performed

- `git apply --check` and `git apply --ignore-space-change --check` passed cleanly against pinned `aws/pg_tle@6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`.
- Verified base `main` compatibility hunks (`include/compatibility.h`, `src/tleextension.c`, `src/uni_api.c`) are preserved byte-for-byte.
- Verified `PG_FUNCTION_INFO_V1` export count remains 16 and module/worker exports remain unchanged.
- Verified strict C syntax/type/warning cleanliness (`clang -fsyntax-only -Wall -Wextra -Werror`) on `src/clientauth.c` and `src/passcheck.c` across all five version gates (`PG_VERSION_NUM=150020/160016/170012/180007` in C11, `190000` in C17, `-DEXEC_BACKEND`).
- **Not executed here:** Windows MSVC compilation/linking and live Windows PostgreSQL execution (must run in a separately approved isolated Windows diagnostic/canary lane).

## 5. Canary Verification Conditions (Required Before Expanding to Remaining PG Majors)

No diagnostic acceptance or multi-version expansion is authorized until a **single, separately approved, clean isolated Windows canary** (recommended starting target: PG 17.12 or PG 18.7 x64, then PG 19.0 x64 specifically to validate the PG 19 `RegisterShmemCallbacks` path before completing PG 15.20 / 16.16) satisfies **all** conditions below:

1. **Toolchain & Artifact Provenance Binding**
   - Record exact MSVC `cl.exe` / `link.exe` / Windows SDK versions, exact PostgreSQL SDK version/hash, and exact selected `win_flex.exe` path, version, and SHA-256 (do not rely solely on the fallback archive pin if `win_flex.exe` is resolved from `PATH`).
   - Record SHA-256 hashes of generated `src/guc-file.c`, rebuilt `pg_tle.dll`, `pg_tle.control`, all 15 SQL files, `LICENSE`, `NOTICE`, and `dumpbin /exports` + `/dependents` output.
   - Clean server restart with the rebuilt DLL (no mixed old/new DLL processes).

2. **Postmaster Ownership & Existing-Only Child Attachment**
   - Confirm clean startup with `shared_preload_libraries = 'pg_tle'` and postmaster-only creation of `pgtle_clientauth` and `pgtle_passcheck` (visible in `pg_shmem_allocations` with expected sizes).
   - Confirm `session_preload_libraries = 'pg_tle'` (non-preloaded) fails cleanly with `FATAL: pg_tle must be loaded via shared_preload_libraries` (`001_pg_tle_shared_lib.pl` contract) without creating partial shmem entries or crashing.
   - Confirm `EXEC_BACKEND` backends and background workers attach to the existing regions without `not enough shared memory`, access violations, or crash recovery.

3. **Configuration Modes & Reload/Restart Transitions (Benign Isolated Policy Scenarios)**
   - **Pending restart (`off` at startup -> `on` via SIGHUP)**: `\c -` succeeds, server log records explicit pending-restart notice, no crash/hang.
   - **Pending restart (`off` at startup -> `require` via SIGHUP)**: non-skipped connection is rejected (fail-closed) with explicit pending-restart error; skipped user/db remains reachable.
   - **Active `clientauth` (`on` at startup + restart)**:
     - Verify registered benign policy function actually executes on loopback test roles: allowed test role succeeds; denied test role is rejected with the function's exact `FATAL` message (do not equate reconnect success with policy enforcement).
     - Verify `on -> off` SIGHUP disables enforcement immediately without restart, and `off -> on` SIGHUP re-enables enforcement while workers remain ready.
     - Verify `require` mode rejects connections when `pg_tle` is uninstalled or no `clientauth` function is registered, while `clientauth_users_to_skip` / `clientauth_databases_to_skip` bypass as documented.
     - Verify worker startup failure / invalid `clientauth_db_name` never reports `READY` and fails connections deterministically within the bounded timeout (no hang, no silent allow).
     - Verify `max_worker_processes` exhaustion prevents postmaster startup as tested by upstream `004_pg_tle_clientauth.pl` #16.
   - **Cluster-wide `passcheck` (`pgtle.passcheck_db_name` non-empty)**:
     - Verify benign policy registered in `passcheck_db_name` rejects invalid test password and accepts valid test password from another database.
     - Verify nonexistent `passcheck_db_name`, `require` mode with missing extension/function, and `max_worker_processes` exhaustion return exact documented errors without hanging or stranding the slot.
     - Verify back-to-back password checks reclaim dynamic worker slots cleanly (`WaitForBackgroundWorkerShutdown`).

4. **Normal Teardown, Worker Restart, and Recovery**
   - Terminate a `clientauth` worker (`pg_terminate_backend` / `SIGTERM`), confirm `STOPPING` transition + clean restart under a new generation, and verify subsequent connections are enforced by the restarted worker with no stranded connections or slots.
   - Verify graceful server shutdown (`pg_ctl stop -m fast`) exits cleanly with no hung workers or crash recovery on next start.
   - Use only synthetic non-sensitive test inputs on isolated loopback (`127.0.0.1`); never log credentials.

5. **Original Immutable Upstream REGRESS Suite (10/10)**
   - Run all 10 fixed upstream `REGRESS` cases (`pg_tle_api`, `pg_tle_api_clusterwide`, `pg_tle_datatype`, `pg_tle_extension_schema`, `pg_tle_functions_acl`, `pg_tle_injection`, `pg_tle_management`, `pg_tle_perms`, `pg_tle_requires`, `pg_tle_versions`) against the rebuilt DLL with **exact unmodified upstream SQL and expected outputs**.
   - Require 10/10 pass **in addition to** (not instead of) the authentication and password-check lifecycle checks in items 2–4.
   - Advance to remaining PG majors (15, 16, 17, 18, 19 — explicitly verifying both the PG 15–18 `ShmemIndex` path and the PG 19 `RegisterShmemCallbacks` path) only after the initial canary passes all gates.
   - Keep formal admission/binding count at zero until a separate formal decision; no release, signing, or merge.
