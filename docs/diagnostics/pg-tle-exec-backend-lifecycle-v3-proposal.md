# pg_tle 1.5.3 EXEC_BACKEND lifecycle v3 — inert corrective patch

**NO-GO for rebuild/dispatch/acceptance until independent source, matching PG ABI, and canary prerequisites are reviewed.** Real C changes proposed; adapter and workflow files unchanged. This full replacement patch is intentionally not selected by the adapter. Do not stack it with the previous MSVC patch (the three existing compatibility file hunks are already included). Do not reuse an original built from another patch HEAD. No expected-output changes, formal admission, release, signing, merge or CI execution.

## Provenance and exact scope

- Fixed retained `aws/pg_tle` v1.5.3 `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`, `upstream/pg_tle/src.tar.gz` 161,369 B SHA-256 `186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a`. Outer authorized retained pack 2,892,807 B SHA-256 `102825abd37a1e16204f5918a25c01406c32ced8daad3c21265b0b06ad165426`. No new upstream, SDK, artifact or raw result acquisition.
- Implementer baseline #469 v2 `f3610b5cb53e1b2994c93517c859c472ee76d9fe`,.patch 79,576 B SHA-256 `1241e64cf5ceb8664f5e789c8f0709d7bd43e42d385af6477e6ffca273a934c8` applied independently **48/48** exact unique hunks; both lifecycle postimages match. Addresses lifecycle objections from #534 `6d26546cd0ccbc26ff9462dd4e06982f3ff279a6` and #535 `edf48aff94c9d1d873f6ca506d87cac52c54e099`. Those PRs and #532 supply are not updated.
- New full proposal patch 98356 B SHA-256 `c2e1d8c4f2c2f97d875a8475cff3e6239d3c773a6f8a4b49cd3ff190fbc33be2`. Strict independent in-memory apply **39/39** hunks to original retained source without fuzz/offset ambiguity; source changes confined to five original patch paths. Of those, only the two lifecycle postimages differ from #469 v2. Existing other three diff sections remain byte-for-byte identical to #469 v2.
- Explicit new layout version 2 for both shared states. No mixed old/new processes. Original upstream 26 fixture/source-notice members unchanged (10 REGRESS SQL, 12 expected including alternatives, LICENSE/NOTICE/Makefile/regress.conf). 16 original PG_FUNCTION_INFO_V1 textual markers and worker-entry declarations unchanged. This is not an actual MSVC export-table or runtime measurement.

| Changed source file | original bytes / SHA-256 | v3 bytes / SHA-256 |
|---|---|---|
| `src/clientauth.c` | 29424 / `ef26e9815ee18608e80abd9922676032d8e5d9bd4a67ad1526bd04a022bb85a1` | 53103 / `7b7b4571560c697db4fb01e3b288d6e1a0651de313a7d62789a988ca1873eceb` |
| `src/passcheck.c` | 19056 / `77543f33bbb60659e6c135d8d1cac8a9c0f72ec8ef2cc3413b6e27e61ff95311` | 38050 / `3ffd16af210a0d65c7973278c491661e912b5548f78ff1f9ba895c03e34ba11f` |

Retained #469 v2 identical postimages: `include/compatibility.h` `56b39b47321158fb4f97572fa5503fda3e0c9bc450e031182efc713cbdc3d4c2`, `src/tleextension.c` `295e7922bb7e762e7e2d04fdb9199051a974ee80c2db623423b8312caa272195`, `src/uni_api.c` `248e9d85088276e781cd5b46679358a1cf19a9b540ef37752bdedc193a356836`. Original license/notice must accompany the approved future rebuilt package; neither modified nor reclassified here.

## Defensive implementation

### Clientauth

- Separate `FREE / OWNED / ABANDONED` (request ownership), `PENDING / ALLOW / DENY / FAILED` (terminal decision), and worker in-flight lifetime. No recovery path turns unknown/failure into ALLOW. Each accepted request owns a monotonically incremented slot generation, assigned worker generation, owner PID, effective policy-mode snapshot and actual worker database OID. Callback context is allocated and registered before ownership. Result consumption requires the same owner/request generation and bound mode/DB. Only an explicit matching completed ALLOW permits the owning hook to return normally. No change to core authentication result or prior hook ordering.
- Worker posts readiness only after actual DB connection from the postmaster's startup-configured database name, recording its database OID. It claims only its own generation, verified READY slot and exact policy DB/mode. Mode decisions (including ON/REQUIRE differences) are evaluated from the accepted request snapshot, not a potentially different reload in its worker. A request already queued is not silently reassigned to a restarted worker. Function registry/SQL results continue to use the actual worker transaction and existing upstream policy routines.
- A failure/lost-worker observation publishes explicit FAILED only for a pending request, retaining terminal results for their owner. A new client does not scrub the former owner's live result. Cancellation marks ABANDONED; a running worker must complete or retire before reuse. A late result cannot overwrite a terminal failure or a different request generation. Result consumption, data scrub and slot release are exclusively synchronized. Worker callback and static worker replacement generation retire assigned old work; they fail unfinished requests, never pretend completion.
- Finite CV wait-slice budgets in addition to normal interrupt/postmaster handling; not an absolute wall-time guarantee across missing core lock/OS contracts. PID presence alone does not prove identity: ready publication, generation, DB identity, owner token and worker result are all required for success. A conclusive negative process observation stops acceptance, but does not by itself retire in-flight work.
- Preserve upstream `docs/04_hooks.md:233–255` restart contract: activation from OFF requires restart, disable reload permitted, DB and worker count postmaster-only. The prior v2 pending-ON restart LOG/base-auth behavior is preserved (fixed API reconnect does not prove feature application). Prior v2 pending-REQUIRE fail-closed behavior is preserved **but its compatibility is still an owner/upstream decision gate**, not silently characterized as a passing product change. Do not replace it with a policy bypass or alter expected. Admission-time effective mode for in-flight requests during reload needs explicit canary verification; newly admitted requests use their own effective local configuration.

### Password check

- Keep legacy same-DB direct policy execution, its SQL behavior and error visibility contract. Separate cluster-wide request binds requester-resolved database OID, canonical name, active mode and generation. Dynamic worker connects using that bound name and explicitly verifies `MyDatabaseId` equals the bound OID before READY and policy invocation. Thus a different worker reload observation does not select another policy database; unresolved DB rename/recreate is explicit failure. Worker receives the captured mode in the existing policy routine; the current-database path passes the existing effective settings.
- Single one-shot `BGW_NEVER_RESTART` worker; generation-qualified claim after cleanup registered; handle remains with requesting process. Store terminal outcome separately from worker state and retirement. The owner uses bounded `GetBackgroundWorkerPid` status polls for startup/completion/retirement instead of unbounded startup/shutdown waits. A result is consumed and a slot reused **only** after verified `BGWH_STOPPED` for that specific handle; absence of a completed policy decision is failure. An ALLOW must be from the matching completed READY generation and database/mode. No worker handle is placed in shared memory; no unverified ownership reuse based solely on PID or a terminate request.
- Cancellation/failure cleanup invalidates the owner's pending policy outcome, marks abandonment, scrubs shared input, requests normal worker termination outside the extension LWLock, and checks retirement for a bounded 8-slice cleanup window. A registration proven unattempted or rejected may be released without a worker; ambiguous registration/retirement **quarantines the generation** until a clean restart (or later separately proved authoritative reaper). Subsequent requests wait boundedly and report explicit unavailable state, not success. Normal cancellation with demonstrated STOPPED releases the slot. This deliberate availability tradeoff is a remaining operational gate: arbitrary hard-death recovery without a request owner's handle is not claimed.
- Worker copies sensitive request input only after bound DB initialization/identity; shared copy explicitly scrubbed on that claim, local mutable copy scrubbed after normal policy transaction. Failure paths do not publish stale data, and terminal error/abandonment cleanup scrubs owned shared input. Do not record credentials or collect raw sensitive result artifacts. Verify error/FATAL cleanup context lifetime and actual normal cancellation; abrupt process death cannot be certified by an exit callback alone.

### Attachment boundary retained, not certified

- Keep #469 v2's distinct PG15–18 read-only HASH_ATTACH/HASH_FIND shared-index lookup and PG19 requested-structure callback path; no new allocation-capable fallback in a child. The exact vendor ABI, internal index layout/symbol export and shared-address/CV/LWLock mapping/ordering are unproved for actual installed five Windows SDKs. The v3 lifecycle logic does not repair an incorrect attachment mechanism; if either path is not proved, it remains HOLD and must not dispatch. Do not treat the author's earlier community-tag syntax checks as this candidate's compiler result.
- Additional shared layout fields and worker generation retirement depend on correct postmaster static-worker replacement contract, cleanup callbacks and dynamic worker handle lifecycle. Core identity/liveness and LWLock/ProcArray lock ordering require independent proof. `BGWH_STOPPED` must refer to the exact registered handle, not another slot. The negative owner-PID lookup is used only to abandon, never to accept a result; availability and generation semantics still require proof.

## Required precise supply before build + separate PG17/PG19 canaries

The original source is already retained. Supply/verify matching EDB Windows x64 SDK versions **PG15.20-4, 16.16-4, 17.12-4, 18.7-4, 19.0-4**. For each, require whole official SDK ZIP and exact SHA, server header member bytes/SHA, `postgres.lib` and `postgres.exe` bytes/SHA/actual export table. Candidate import symbols vs inline/macros must be verified by real compilation/linking. No locally available matching headers/toolchain; therefore this patch was not compiled or executed.

- Headers: `postgres.h`, `fmgr.h`, `miscadmin.h`, `storage/{pg_shmem,shmem,lwlock,condition_variable,ipc,proc,procarray,latch}.h`, `utils/{hsearch,guc,elog,memutils,resowner,snapmgr,timestamp}.h`, `port/atomics.h`, generated LWLock/catalog/PG config/Windows port headers, `postmaster/{bgworker,bgworker_internals,postmaster,interrupt}.h`, `libpq/{auth,libpq-be}.h`, `commands/{user,dbcommands}.h`, `access/xact.h`, `executor/spi.h`. Actual preprocessor include graph for complete closure.
- Exact PG15–18 shared-index structure, `UsedShmemSegAddr`/index, HASH_ATTACH/HASH_FIND, ShmemIndexLock and local descriptor lifetime; PG19 `RegisterShmemCallbacks`, `ShmemRequestStructWithOpts` and core requested attach callbacks. Shared layout validation, exact Windows mapping/base and pointer lifetime, no child create.
- Existing worker and hook import/evidence closure: `RegisterBackgroundWorker`, `RegisterDynamicBackgroundWorker`, `GetBackgroundWorkerPid`, `TerminateBackgroundWorker`, `BGWH_STOPPED`, `BGW_NEVER_RESTART`, `BackendPidGetProc`, `PostmasterIsAlive`, `BackgroundWorkerInitializeConnection`, `MyDatabaseId`, `get_database_oid`, `get_database_name`, CV timed sleep/signal/broadcast/cancel, LWLock APIs, before/ensure error cleanup, `pg_usleep`, GUC reload, SPI/transaction/resource/snapshot/error exports. Verify actual declarations, exports and macro forms, including signed int64 bgw_main_arg on x64, cleanup order and PG_INT64_MAX availability.
- Matching vendor/core source or independently equivalent evidence: postmaster/EXEC_BACKEND launcher and static worker replacement/handle lifetime; Win32 shmem mapping and launch; shared memory/index/dynahash and request/attach callback implementations; process-array/LWLock/CV lock order, exit/abort callbacks, background worker lifecycle/status, auth/password hook invocation, worker DB connection and GUC reload. Use real installed EDB correspondence; upstream community release-tag assertions alone are insufficient. Actual MSVC cl/link/PE x64, actual chosen WinFlexBison path/version/hash and generated `src/guc-file.c` provenance, all source/DLL/control/SQL/package/notice and load SHA required.

## Acceptance after reviewed build approvals (not executed)

1. PG17.12 first (PG15–18 attachment ABI), separately PG19.0 (callback ABI). Verify exact candidate patch has only the two lifecycle changes plus unchanged compatibility hunks, original package and actual loaded DLL same identity, exported worker entries and SQL exports; validate static hunk/context and MSVC compile/link on matching SDKs.
2. Isolated clean postmaster generation: single creator, existing-only child attach in each backend/worker role, shared layout/lock/CV address and generation identity, actual DB connection/readiness before policy execution. No stale mixed DLL process, partial state or crash masking.
3. Documented OFF/ON/REQUIRE activation pending restart, actual policy invocation after restart, reload disable, active mode transitions and owned in-flight request snapshot. Use separate benign synthetic local policy fixture with normal intended allow and reject, actual invocation/result count and same bound policy DB/generation. Never real credentials, external target or unauthorized bypass/credential data. Pending-REQUIRE compatibility must be explicitly resolved as stated above.
4. Several normal competing owned requests, including collisions/reuse/changed policy settings, normal cancellation and worker startup/retirement/restart, shutdown/recovery. Verify each explicit terminal outcome, no loss/reassignment of an owned result, no stale worker writing into a new request. For dynamic passcheck, same-DB legacy behavior and cluster-wide exact DB identity, correct request mode even across ordinary reload, one-shot handle status and STOPPED before reuse. Verify registration-rejected and normal cancel cleanup; ambiguous retirement must produce bounded safe unavailable/quarantine (not silently release). If quarantine does not satisfy required operational acceptance, design a supported authoritative reaper before promotion. Confirm shared sensitive-buffer cleanup without exposing values.
5. Fixed original 26/26 fixture members and exact **10/10 REGRESS** on each approved major, unchanged expected. Relevant separate normal-operation TAP fixtures pinned in #534 may be added only with local dependencies and individual authorization: `001_pg_tle_shared_lib.pl`, `004_pg_tle_clientauth.pl`, `005_pg_tle_passcheck_clusterwide.pl`. REGRESS success/reconnect is not independent proof of policy behavior. After both canaries pass and are independently accepted, proceed individually with PG15,16,18 under fresh exact approvals.

Current diagnostic/formal counts unchanged. No CI trigger, no release, no signing, no merge. This is review-ready code, **not product acceptance or proof of a successful Windows build**.

## Retained upstream licensing provenance

LICENSE 10142 B SHA-256 `09e8a9bcec8067104652c168685ab0931e7868f9c8284b66f5ae6edae5f1130b`; NOTICE 119 B SHA-256 `998b4d010da84e61ef19c7d14a70dce411f07999d596302bc4fe90ace9804d89`.

Unmodified notices for the derivative patch proposal:

```
Trusted Language Extensions for PostgreSQL (pg_tle)
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
```

```

                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.
```
