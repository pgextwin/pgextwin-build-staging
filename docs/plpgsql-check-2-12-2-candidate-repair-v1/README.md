# plpgsql_check 2.12.2 automated candidate #1053 repair (draft)

## Exact scope and cause

Target: public [pgextwin/build#1053](https://github.com/pgextwin/build/pull/1053), branch `auto-candidate/plpgsql_check/603d48f043a55c5520b0`, exact HEAD `8ab3d506cbf958d483fe9d9016ede7003e5ecc30`, still open draft on readback. The candidate already has the official `v2.12.2` / `fe945c992c945635c12f31920771ff27fcc39cae` tuple and SQL version `2.12`. No change to the frozen private candidate `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`.

[Actual Validate Run 51986632813](https://github.com/pgextwin/build/actions/runs/51986632813), attempt 1, exact same HEAD: 4 preliminary jobs succeeded; PG15–19 Selective extension CI all failed in “Build, smoke-test and finalize central package”. Muse's reported adapter error `Upstream ref v2.12.2 does not match the pinned ref v2.11.3` can be reproduced from the exact adapter selection: the fallback defaults to v2.11.3, and there is only an exact v2.12.1 branch. The new tuple never selects that branch. The original logs/jobs are not changed. Offline static evaluation reproduces the reported mismatch; this is not a Windows execution.

## Public upstream exact review

- [v2.12.2 upstream release](https://github.com/okbob/plpgsql_check/releases/tag/v2.12.2) and [exact v2.12.1→v2.12.2 source comparison](https://github.com/okbob/plpgsql_check/compare/12c9e748218eac6c04a5dd57b4a6974826fbbf6d...fe945c992c945635c12f31920771ff27fcc39cae): 9 commits, 22 changed paths, upstream tag resolution confirmed. 20/20 `src/*.c` Git-blob identities before/after (6 changed C file contents read at both pins; 14 unchanged Git blobs reused), plus changed relevant header, Meson, META, SQL regression and fixed install/control/license raw source. No newly introduced PG_FUNCTION_INFO_V1 symbols.
- The exact 25 SQL-callable declarations in the existing v2.12.1 array are independently regenerated from the 20 current upstream C files: 25/25 unique, all 25 references in the actual install SQL, 0 missing/extra. Both profiler shmem callbacks still registered. **54 required DLL exports** = 25 functions + 25 `pg_finfo_` + Pg_magic_func + _PG_init + 2 audited hook callbacks. Existing exact audit list may be reused only for the newly confirmed tuple.
- `PG_MODULE_MAGIC_EXT` version becomes 2.12.2; upstream Meson project version 2.12.2. Actual `plpgsql_check.control` still declares `2.12` and single shipped `plpgsql_check--2.12.sql` is identical Git blob to 2.12.1. Upstream README and LICENSE exact unchanged; existing manifest file list correct. No upgrade path is claimed. Upstream META's provides.file remains historical 2.11; do not use it instead of actual control/install source.
- The retained profiler shared-memory startup patch regex matches exactly one block in both versions; the pre-existing fields are present. Meson shared_module/dependency anchors each exactly one, no pre-existing vs_module_defs. New C changes include the upstream CTE purity-warning fix and error-message memory handling; a musl alternative expected output and CTE regression were added. The new test is **not** proof of upstream full-suite parity on Windows.
- Exact license bytes: candidate copy and both upstream pins have Git blob `994f55c62ea0dfedfd915d1559f8f27d386d4989` (1,333 bytes, MIT text). The upstream `META.json` labels it `bsd`, conflicting with actual text; retain exact LICENSE and MIT package description, do not copy the inconsistent metadata or alter upstream legal bytes. No new file or attribution change. This is a package-description correction, not a relicensing.
- Candidate Test Contract `e6426e37087d7ab17b0ecea34afc83df61411b0e`, smoke `cbd0f28b877770713cf4525a0bb2ac5db1d6f5ba` remain unchanged: shared preload, create extension, valid function with no error diagnostics, profiler raised_errors bigint[] (actual unchanged `int8[]` SQL declaration), declared SQL version. Upgrade not-covered. The two stale README pin/export summaries (v2.11.1/23 functions) are corrected to the reviewed candidate.

## Transfer patch (proposed 4 candidate files)

`candidate.patch` SHA-256 `ea764f4a3a8cb5c245ea9440f1fcec563e0237b4e84ff5dcdaec10b29806a97e`; exact pre/post Git blobs, SHA-256, sizes in `audit.json`. Add only the exact ref+version+commit v2.12.2 branch with SQL 2.12 and independently reviewed same 25-function list. Preserve the two older pin routes, actual HEAD equality checks, module version checks, source/SQL/hook exact audit, MSVC/Meson/Ninja, profiling fix, and PG19 C11. Change one package metadata label and pin/export text of two READMEs. No changes to LICENSE bytes, Test Contract, smoke code, builds, workflow, release authorization or other candidate slots.

| Candidate path | additions / deletions |
|---|---:|
| `extensions/plpgsql_check/adapter.ps1` | +19/-8 |
| `extensions/plpgsql_check/extension.json` | +1/-1 |
| `extensions/plpgsql_check/README.md` | +3/-3 |
| `extensions/plpgsql_check/README_ja.md` | +3/-3 |

Actual offline disposable Git apply --check/apply, exact postimage byte/hash check, reverse --check/reverse and exact original restoration all PASS for 4/4 files. Static first-party source/selector/guard audit 25/25, including old exact tuple rejection for 2.12.2, new exact tuple acceptance, both previous routes preserved, wrong ref/version/commit/repository/SQL/case refused by the extracted literal model. Local `pwsh`/Windows runner unavailable: no PowerShell process executed, no Windows build output. No weakened gate or added test gate.

Muse may use the patch in an isolated review checkout only after confirming candidate exact HEAD and four exact preimages. Review `git apply --check path/to/candidate.patch`, then permitted candidate application is a separate authorized hand. The fleet automated origin marker describes the original manifest-only commit, not an amended candidate; do not edit/forge/reuse claimed origin to bypass its protections. Any genuine updated candidate identity must be re-established through existing reviewed admission/CI route. No push, CI, merge, attestation or dispatch performed by dot.

## Next actual PG15–19 validation (Muse hand)

For **each of PG15, 16, 17, 18, 19** on the genuine new authorized candidate HEAD:

1. Resolver / Windows package contract / existing static validation success, exact upstream repo/ref/version/commit and source checkout HEAD; SQL 2.12, PG-specific SDK, no version fallback.
2. Native MSVC x64 with unchanged Meson 1.8.3 / Ninja 1.11.1.4, profiler copy patch anchor, exact 54 DLL exports (both shmem hooks, 25 entries + info funcs), postgres DLL/EXE dependencies; PG19 additionally `-Dc_std=c11`.
3. Package original control, install SQL, LICENSE, upstream README and generated PACKAGE-INFO; version 2.12.2 / SQL 2.12 / MIT text exact, no new upgrade claims.
4. Existing bounded shared-preload functional smoke: CREATE EXTENSION, expected extversion 2.12, checking a valid function, profiler raised_errors bigint[], cleanup; package build/smoke/finalize readback. Separately record CTE no-false-positive upstream regression if exercised; do not call existing smoke full-suite PASS.
5. New PR/Run ID and job/attempt/readback exact binding; only actual successes counted. Stop on any disagreement; don't retry release or authorize publication.

**DO NOT MERGE / NO DISPATCH / NO FORMAL / NO SIGN / NO PUBLISH / NO PRODUCTION PUSH / NO OUTREACH.**
