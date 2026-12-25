# pg_tle PG17.12 static preflight — independent of target canary

**Conditional GO for the static preflight alone; pg_tle v3 runtime/canary remains NO-GO.** This is a distinct single-slot diagnostic workflow, not a new build, runtime test, auth exercise, or official admission. It exists because #543 combines SDK inventory with a superseded #532 baseline runtime. This lane reads no prior artifact, executes no PostgreSQL or extension executable, tests no authentication feature, and does not compile the #537 patch. It adds actual import-library name inventory, a harmless MSVC header syntax-only probe, and exact existing public #537 patch byte binding without running the old package. Keep #543, #537, #539, #532 and other branches unchanged. If another approved run has supplied the *same* static evidence, do not redundantly dispatch this lane.

## What is pinned

- Fixed target reviewed #537 HEAD `6b7d7b138c01b4e2ca01ffd75e7550b97ce258d7`, existing staging patch blob `1f00b1001849c3afc85d4aeb5fef1d3a4f230d42` / 98356 B / SHA-256 `c2e1d8c4f2c2f97d875a8475cff3e6239d3c773a6f8a4b49cd3ff190fbc33be2`; source commit `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`, previously independently verified source tar SHA `186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a`. This workflow verifies the existing exact staging patch, not the original source tar itself; prior reviewer #539 independently applied it 39/39 and verified fixture 26/26. No new upstream source acquisition or source compilation.
- Exact PG17.12-4 official Windows x64 SDK `postgresql-17.12-4-windows-x64-binaries.zip`, 386,261,230 B, entries 22222, SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`, pinned original URL `https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip`. Actual `bin/postgres.exe` has existing exact pin 9,996,920 B / SHA `5add888b6226f47f8d9f33993eb85dc1131844fc8acd0ffb261d4a5482dc472c`. Same-version libpq/import archive/header members are read as data only from this exact whole archive.
- Existing #532 build artifact 17817455258, 82237 B, digest `ba4077162b295a0cea7a42204ee3b0a1c679a70902ccbeb3d98a864052cc7d86` (Run 51705332138, HEAD `599cd0b8757d4fd1c6e23c09f6f6c111c2bfad36`), remains an obsolete-patch historical reference and **must not be accessed or substituted**. Neither this branch nor #543's older baseline establishes any #537 runtime success.
- Existing MSVC helper at main Git blob `9d0c988fb02dad69677c15eceed93708423b1816` is checked against the exact checked-out canonical Git blob and unmodified workspace before invocation. The actual locally available developer tools' identities/hashes/versions are observed; no installation or network tool provisioning. WinFlexBison is explicitly not retrieved/executed by this lane.

## Single run / inputs — Muse only

| Parameter | Value |
| --- | --- |
| Workflow path | `.github/workflows/fleet-rehearsal.yml` |
| Workflow name | pg_tle PG17.12 static SDK and ABI evidence only |
| Branch | `rehearsal/preflight-pg-tle-pg17-12-sdk-abi-v1` |
| Scope / extension | `preflight-pg-tle-pg17-12-sdk-abi-v1` |
| `expected_commit` | exact new draft HEAD from independent GitHub readback |
| `allow_edb_get` | true only after individual approval for this exact temporary official SDK read |
| `allow_proposal_read` | true only after individual approval for existing exact public #537 patch blob GET (no upstream GET) |
| `allow_prior_artifact` | **false**; this static lane prohibits any old/current artifact read |
| `sdk_preflight` | fresh `v1:<scope>:<head>:<recorded_epoch>:<genuine_approval_json_sha256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`; default DENY |

Muse records and independently rehashes the actual new approval JSON, confirms repo ID 1504524330 public, OPEN draft/CLEAN exact HEAD, branch Run 0, no active/queued CI or conflicting lane, no secrets/variables/environments, and official SDK HEAD 200, exact length, zero redirects. Both reads are separately scoped; fresh 900s capsule, one workflow_dispatch attempt only, no rerun, no digest substitution, no approval reuse. Guard before checkout; Python repeats identity and freshness before proposal access and again before SDK access. Wrong scope/ref/major/head/attempt or any access flag mismatch denies. This branch is static only even when approved. PG19 must use a separately prepared slot (not this one), and its callback ABI cannot be inferred from PG17.

## What the static workflow does

1. Read the exact already existing public PR #537 patch bytes at fixed commit via a single same-repository contents API GET (no redirects, no token needed, bounded response); verify byte count, Git blob SHA and SHA-256. Record previous fixed source provenance only; no newly acquired tar or source tree.
2. Obtain the individually approved, temporarily read official SDK URL using no redirects and bounded time/size; verify exact byte count, URL and SHA before opening. Reject unsafe archive paths, encrypted/link/duplicate/colliding members and size bounds. Extract only include headers, postgres.exe/import library/libpq.dll as static data inside an owned disposable runner temp directory. Verify exact known exe pin and AMD64 PE format, import archive signature, file lengths, whole-archive-derived individual member SHA. Record 32 header candidates/missing headers, actual Win32/MSVC include tree counts and file digests. No external SDK binary is executed.
3. If actual local Visual Studio x64 tools are available, record cl/link/dumpbin file identities and versions. Run dumpbin only on the actual SDK executable and import archive as data, report candidate exact export/import-library name-presence metadata and stdout/stderr digests only; these are hypotheses for actual vendor linkage, not proof of callable exports or private ABI layout. Compile only a trivial source that includes fixed core headers and static x64 Datum/PG_VERSION_NUM check using `cl /Zs`, no object/link/PG process, no auth, no target extension code. Any unavailable member/tool or syntax failure is HOLD and receipt retains prior observed metadata. No new source builds, usage of legacy artifacts, or runtime policy diagnostic.
4. Remove the uniquely owned extracted workspace, produce only `ci-receipt/readback.json`; upload that single JSON receipt for 1 day. No raw SDK, source blob or developer tool output published; no credentials. Output is either `STATIC_SDK_ABI_PREFLIGHT_COMPLETE_RUNTIME_HOLD` or explicit HOLD. Even completion means **static evidence only**; `sdkCoreContractProved=false`, `diagnosticSlotsAccepted=0`, `formalBindingCount=0`, target/old DLL execution and regression false. Missing candidate names are not silently treated as ABI failures or passes: independent reviewer distinguishes export vs macro/inlines.

## Runtime prerequisites remaining

- #537/#539 actual vendor core/Windows EXEC_BACKEND attach/lock/worker contract; exact original source/changed postimages in a build owner's approved workspace; normal policy ABI/result correctness and documented configuration compatibility decision.
- Actual reviewed patch-specific rebuilt original for each major, compiler/linker/import/export evidence including selected WinFlexBison archive/executable/scanner provenance, new DLL/SQL/control/notice/member hashes and separate artifact identity.
- Then approved independent ordinary-function PG17 canary plus original 10/10 (26 exact fixture entries) and separate PG19 callback-ABI canary with same standard. Do not count this static diagnostic or superseded #532 baseline as product behavior. Existing #543 runtime harness is a separate lane; no overwrite or dispatch here.
- No formal admission, publication, signing, merge, adapter/expected edits or raw artifact read. Counts 286/296, remaining 10, formal 0/296 unchanged.

## Static tests performed in preparation

Python AST/compile-syntax validation and exact single-job, workflow_dispatch-only YAML parsing passed (no workflow executed). Offline mocked guard/archive tests 26/26: valid scope, rejected wrong scope/ref/repo/head/attempt or read flags, invalid/stale/future/borrowed-digest capsule, invalid archive names/symlink, redirect denial. No network access or SDK/target execution in these tests. Actual Windows PowerShell, SDK retrieval, developer tool syntax probe and export inspection are deliberately unexecuted until Muse supplies the individually authorized Run. Do not present this as a successful Windows check.
