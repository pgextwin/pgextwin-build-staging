# CLI fixture-only scratch cleanup candidate

**DRAFT ONLY — DO NOT MERGE / NO DISPATCH / NO REAL `--apply` /
NO FORMAL / NO SIGN / NO PUBLISH.**

## Actual failure and boundary

Muse reported from [Run 52124121485](https://github.com/pgextwin/catalog-clean-candidate/actions/runs/52124121485)
(attempt 1, exact candidate `290884ed73d79c9267453b2ee63b69f35b1ba844`):
sourceCheck 32/32, installPlan=false 152 PASS, installPlan=true 240 PASS;
the #1473 SET_RENAME:87 fixture failure is gone. Overall failure remains
because scratchCleanup=false. Independently read the exact failed job
161175576620, step 5 failure/step 6 sanitized receipt upload success,
artifact 17981199102 metadata, and the exact candidate's runner plus
contract test entry/cleanup code. The accessible workflow log says the
fixture run failed; it does not reveal the cleanup exception, file or
handle. The supplied receipt values are Muse's observation, not a new
independent Windows execution.

The C# entry reports PASS only after its suite methods and scratch-root
finally blocks return. Its protected and journal tests (when enabled)
must complete too. The outer PowerShell runner waits for and disposes
each direct child process, then attempts to remove the one GUID-created
scratch directory containing source.zip, source-0/1 and home-0/1.
The original cleanup exception is discarded. Thus the residual failure is
localized to **outer runner cleanup**, not a measured new protected rename
or production CLI apply failure. The exact remaining file and handle owner
are **not observed**. #1473's earlier failed run also reported unsuccessful
scratch cleanup, so that flag is not evidence of a rename failure.

## One-file proposed correction

`candidate.patch` affects only
`tools/cli-fixture/run-cli-contract-fixtures.ps1`.

- Add documented [dotnet restore](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-restore)
  and [dotnet build](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-build)
  command-local `--disable-build-servers`. A persistent MSBuild/compiler
  server holding a fixture scratch file after its direct parent exits is
  a plausible cause, not a proven observed owner. This prevents reuse of
  build servers for these two isolated commands without shutting down
  or killing unrelated host processes. It leaves the dependency source,
  build flags, SDK, fixture inputs and child wait/dispose behavior intact.
- On a still-failing scratch cleanup, retain fixed-category diagnostics
  only: errorKind, bounded Win32 number, target bucket (source-0/1
  bin/obj; home-0/1 NuGet/dotnet/fixture-temp), kind (file/directory/path),
  allowlisted extension class, and remaining immediate scratch entry
  categories. A missing target stays UNKNOWN; an outside path is UNBOUND.
  No raw exception, filename, path, process ID, command line, handle
  value, environment, archive or secret is emitted. Diagnostics do not
  recurse or follow a reparse root, and failure to inspect is recorded.
- Existing GUID scratch creation, sole literal scoped removal and
  successful absence readback remain byte-identical. No additional
  deletion or retry, ACL changes, force-close of foreign handles,
  process search/kill, change to no-replace, path checks or retained
  handle policy. Cleanup failure still fails the entire workflow. The
  new phase `scratch_cleanup` only identifies a run whose two modes had
  reached complete before cleanup failed.
- All C# sources, source-pins.json, 32-source roster, workflow, firewall
  isolation, approval conditions and production CLI behavior are
  unchanged. No new gate, acceptance scope or test of real PostgreSQL.

## Exact transfer and test

The actual current private runner preimage is 15,857 bytes, Git blob
`88c3598871e9defe36f8f14c6785f856d3125e53`, SHA-256
`0ecc4c80b0d695e6a549c9e0175a8baceaec89d0c1b852ee36c21b268300cb80`.
Postimage is 20,854 bytes, Git blob
`75a279fdca683530795c5b57c7b56a3a768a596d`, SHA-256
`945e979e41965170655ee2f848111b064e1b78666eb6525b2d95fba1a44e3b6c`.
Patch size 8,193 bytes, SHA-256
`796c7fda0eb9f42d485f78c4e104b64a00a6d69cf6bdc56a866dba80e659eada`.

Muse verifies the exact candidate branch HEAD, preimage and patch hash
before a local `git apply --check candidate.patch` and local apply.
If #1467/#1475 have already changed the runner, do not replace the full
file or revert those changes: compose these distinct receipt/diagnostic,
restore/build argv and cleanup-finally hunks, recheck actual final hashes.
This A patch does not change source-pins.json or any of the C# source rows,
so B's pin updates are not overwritten. Do not treat a composed
postimage as the standalone hash above.

Local tests: exact private runner bytes, 22/22 static checks, 14/14
synthetic diagnostic bucket model cases, actual isolated Git check/apply
forward and reverse with exact pre/post bytes. No PowerShell or .NET SDK
available locally, so PowerShell parsing/execution, the Windows handle
owner and actual cleanup recovery remain unmeasured.

Only Muse dispatches the same private Windows fixture workflow
`.github/workflows/cli-contract-fixtures.yml` with the new actual full
`expected_commit`; no retry attempt 2. Require the existing two fixture
modes, matching reviewed source roster, firewall cleanup and
`scratchCleanup=true`. If cleanup is false, return only the new sanitized
receipt classifications; do not claim an exact handle owner without
evidence. No actual apply, new release or publication. CLI completion
remains 0/1 pending real successful Windows fixture execution and formal
binding remains 0.
