# orafce 4.17.4 candidate repair (build #1052 only)

**DRAFT ONLY — DO NOT MERGE / NO DISPATCH / NO RELEASE / NO PUBLICATION / NO SIGNING.**

This is a transfer patch for the existing automated **build** draft [#1052](https://github.com/pgextwin/build/pull/1052), not a private-prep upgrade, a production pin change, or approval of the candidate. The exact target before any application is `pgextwin/build@383a6cb952c317272f5059d560e89ae1da8b1c9c`, branch `auto-candidate/orafce/ddb34e7c1a00fefdaf5a`. Its original immutable automation marker binds that HEAD: do not edit or forge the marker or infer renewed authorization. The owner/Muse should handle subsequent candidate provenance and normal PR CI separately.

## Failure and repair

[Run 51950086321](https://github.com/pgextwin/build/actions/runs/51950086321): PG15–19 fail (5/5) with the reviewed PG16 [job 160620371667](https://github.com/pgextwin/build/actions/runs/51950086321/job/160620371667) failing in “Build, smoke-test and finalize central package”. Its actual log contains `Upstream ref 'VERSION_4_17_4' does not match the pinned ref 'VERSION_4_17_3'.` and exit 1. The upstream commit checkout and selected PostgreSQL route had succeeded; the adapter refused the manifest before compilation.

The automated PR changed only `extensions/orafce/extension.json`; it correctly nominates `VERSION_4_17_4`, 4.17.4, `273288a02a6996882ff1b32b325241e9c85fc861`. The adapter still has three old fixed source pins **and** an old literal module-magic version check. Update all four, the synopsis and success message together, without changing a single other line. This yields **one actual target file, 8 changed lines**, the release/acceptance workflow, all SQL checks, export allowlist, license verification, existing test contract, compiler settings, Meson/Ninja versions and network/acquisition behavior unchanged. The candidate manifest's existing SQL version 4.17 and expected SQL count 42 do not need modification.

| Precise target | Before | After |
| --- | --- | --- |
| `extensions/orafce/adapter.ps1` bytes | 29975 | 29975 |
| SHA-256 | `176a78a73b1d8e163b71ec4ac66499a54cd0da644229ed4e9a85d0765239fadd` | `13f4f7cf1d180bea69f7db9dfe0f48bd7363a05b6563b9f6195849990621adf4` |
| Git blob | `4014e1514c657e43eadd54ccf5a9b5e55e1e5b01` | `afacb1db22173d084d2077cc043d5b455bd37cd1` |

## Official primary source and actual file review

Official stable [4.17.4 release](https://github.com/orafce/orafce/releases/tag/VERSION_4_17_4), [new commit](https://github.com/orafce/orafce/commit/273288a02a6996882ff1b32b325241e9c85fc861), [old commit](https://github.com/orafce/orafce/commit/c03eefe5fcfe59c4a5b564676be3ffb33e191e5d), [immutable comparison](https://github.com/orafce/orafce/compare/c03eefe5fcfe59c4a5b564676be3ffb33e191e5d...273288a02a6996882ff1b32b325241e9c85fc861). GitHub tree at each commit: 106 root entries each, identical names. Comparison: 11 commits, 20 modified paths, no additions/deletions. The root audit read actual contents of 83 relevant files, including 31 C files and 42 install/upgrade SQL files; 69 unchanged blob identities were reused and 14 changed pairs read independently, totaling **97/97 successful exact Git blob fetches**.

| Existing adapter assumption | 4.17.3 | 4.17.4 | Result |
| --- | ---: | ---: | --- |
| Root C files scanned | 31 | 31 | Same |
| `PG_FUNCTION_INFO_V1` declarations and unique names | 257 / 257 | 257 / 257 | 257 existing names exactly match; 0 missing/extra/duplicate |
| SQL `MODULE_PATHNAME` unique names | 254 | 254 | Same exact set |
| C-only audited names | 3 | 3 | dbms_alert_defered_signal, dbms_sql_describe_columns, ora_concat |
| `builtins.h` PGDLLEXPORT Datum declarations | 257 | 257 | Same; blob unchanged |
| Install + upgrade SQL files | 1 + 41 = 42 | 1 + 41 = 42 | Exact same filenames, including two empty historical upgrade files |
| Control `default_version` | 4.17 | 4.17 | Same |
| `magic.c` module version | 4.17.3 | 4.17.4 | Update literal guard |
| PG_MODULE_MAGIC_EXT / PG_MODULE_MAGIC fallback and `_PG_init` | present | present | Same |
| Meson project version | 4.17.3 | 4.17.4 | Upstream changes itself |
| Meson patch anchors / preexisting vs_module_defs | 1 + 1 / absent | 1 + 1 / absent | Same |
| LICENSE and COPYRIGHT.orafce | 713 bytes | 713 bytes | Canonical LICENSE matches exact existing packaging blob `ba1390db427562bc28f398f4e2adbc15e77069c9`, duplicate copyright unchanged |
| Expected native export set | 516 | 516 | 2 module symbols + 257 C names + 257 pg_finfo names; actual new DLL/PE not yet built |

Substantive changes are upstream behavior, not renamed exports or new dependencies: [math.c](https://github.com/orafce/orafce/blob/273288a02a6996882ff1b32b325241e9c85fc861/math.c) changes remainder tie handling to the nearest even quotient (including the numeric path); [orafce--4.17.sql](https://github.com/orafce/orafce/blob/273288a02a6996882ff1b32b325241e9c85fc861/orafce--4.17.sql) adds a transaction-local trusted search path. Other C differences are const correctness, explicit void prototypes and comment formatting. No new install or upgrade script, compiler route or license grant is inferred. Both existing Test Contract v2 smoke scenarios still apply (CREATE EXTENSION SQL version 4.17 and oracle.add_months); we do not claim that they measure the new remainder semantics or full upstream suite. Keep the current published release documentation unchanged until separately accepted; this is a repair of the candidate.

## Reproduce and adopt locally (Muse only)

Keep the original candidate untouched until checking current Git HEAD and candidate provenance. In a disposable checkout of the exact target, pass the patch to `git apply --check` and verify its 8-line delta, then apply only the reviewed patch and compare against the expected after SHA above. No manual Run is started by this package.

```sh
# Read-only test of the exact target, with the patch path resolved locally.
python3 verify-candidate.py --candidate-root /path/to/exact-build-candidate
# Optional repeat on already locally available clean pinned upstream checkouts:
python3 verify-candidate.py --candidate-root /path/to/exact-build-candidate \
  --old-source /path/to/orafce-4.17.3 --new-source /path/to/orafce-4.17.4
# After separate candidate/provenance review by Muse:
git -C /path/to/exact-build-candidate apply --check /path/to/adapter.patch
# No apply/push/dispatch by dot.
```

Observed offline: exact old manifest-pin mismatch reproduced; actual `git apply --check` and `git apply` succeeded only in a disposable folder; after bytes/SHA and all three new pins matched expected; exact 8 changed lines; reverse replacements recovered original bytes. Both actual old/new source audits above passed. The optional local-checkout verifier below reproduces those existing checks without acquiring source. PowerShell/MSVC/Windows runtime and CI for the repaired candidate **not executed**; production #1052 HEAD remains `383a6cb9` and original five CI failures remain open. Existing guard is retained, not bypassed. No validator, authorization, signing, formal admission or publication is modified.
