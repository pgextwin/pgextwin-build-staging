# Next production wave review

All 16 inputs are ready for review, up from zero. Production stays at 5/296.
No workflow was dispatched. Owner confirmation 1/1 covers the baseline.
The order and step owners below are proposed. No operator is assigned.

| Order | Extension and source ref | PG | License | Required smoke evidence |
|---|---|---|---|---|
| 1 | q3c v2.0.6 | 15–19 | GPL-2.0-or-later | Exactly one Q3C_SKY_INDEX_REGRESSION_OK assertions=8 |
| 2 | rum 1.3.15 | 15–19 | PostgreSQL | Functional smoke PASS for the matching major, SQL default 1.3 |
| 3 | pg_partman v5.5.1 | 15–19 | PostgreSQL | SQL routing and all four opt-in BGW phases including restart and recovery |
| 4 | pg_bigm v1.2-20261118 | 15 only | PostgreSQL | GIN bigram search for bcd returns one row |

Start with the five recorded q3c successes to check the source obligation early.
Then review the two complete matrices before the isolated slot.
**Hold pg_bigm execution.** The clean workflow takes only extension and resolves
PG15–19. PG16–19 are ordinary blocked slots. A separately reviewed PG15-only
route is missing. Filtering artifacts after a run would exceed scope.

## What was checked

[Sequence #1202](https://github.com/pgextwin/pgextwin-build-staging/pull/1202)
supplies the 296 slot names, groups, simulation results and keys in partition.
Subtract the five produced plpgsql_check passes from 21. The other 275 are blocked.
The frozen central-candidates.json targets agree with each extension.json on
source, ref, version, commit and dll-sql distribution. All selected targets are
x64 and match the clean PG versions. Recipe files including adapters, licenses,
test contracts and smoke scripts match clean tree blob IDs. License labels come
from package declarations. Fresh upstream byte comparisons remain pending.

Use slots[].recipe to find the exact source and file rules in recipes.
Paths are relative to the pinned clean repository, with adapter and test paths
relative to the extension directory. The #1095 build_compare scope is historical.
The proposed producer follows [Wave0 #1188](https://github.com/pgextwin/pgextwin-build-staging/pull/1188)
in normal mode. Only q3c has a supplied 5/5 final-build record here.
Other historical outcomes are unknown. No historical success supplies a fresh receipt.

## Per-slot handoff

1. Muse checks the pinned recipe and shared blob IDs, source checkout and license
   mapping. Compare upstream license bytes and verify packaging notice hashes.
   Recheck the resolved matrix for drift. For the remaining eleven, review the
   bounded witness if material changes or actual evidence is missing.
2. Owner reviews scope and authority for each wave. Stop on any extra major.
3. An authorized operator preserves original run, attempt, job, artifact and logs
   together under the slot key. Require a successful Windows x64 smoke step
   with the table evidence. Keep the original outer archive and digest.
4. Muse checks sizes, CRCs, SHA-256 sidecar and exact ZIP inventory against
   recipe destinations, wildcard counts and optional flags. Check root
   PACKAGE-INFO.txt and PACKAGE-INFO.json against source, tested PG, architecture,
   packaging and build repo/commit, normal mode and run/attempt as applicable.
   Preserve metadata validator success and SPDX 2.3 validation against that ZIP.
   For q3c require LICENSE from COPYING, NOTICE and ZIP-only
   SOURCES/q3c-2.0.6-corresponding-source.zip. Verify the nested archive against
   corresponding-source.json, original files, Windows controls, modified/generated
   compiler inputs and rebuild notices. Join those inputs to the same build's
   finalized lib/q3c.dll and retain the comparison. Exclude source from install.
5. Owner checks the original producer frame, independent approval digest and
   envelope for this key. Hold on missing bytes, mixed attempts or mismatches.

Each slot's capture object lists outstanding evidence. Missing for 16/16 each
are producer identity, ZIP and checksum, PACKAGE-INFO, SPDX, smoke, license
comparison and approval chain. Fresh source bundle and DLL joins are missing
for 5/5 q3c. Null means unknown or uncollected. Keep originals private.

Run `python3 test_offline.py` here to verify the pinned partition and proposed
inputs. This checks no live artifact and grants no execution authority.
