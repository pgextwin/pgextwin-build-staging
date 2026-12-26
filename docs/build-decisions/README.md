# Four build choices for the owner

Keep the current 296 slots unchanged. Review the three upgrades separately for a later cycle and wait for a source fix for semver. No candidate can enter the frozen build through this review.

Decision packets 0/4 → 4/4 ready. Decisions and merges each 0/4. Production stays 5/296. The owner can choose one numbered option per PR. Muse is proposed for follow-up only.

Snapshot on 2026-12-26 UTC from open pgextwin/build PRs, their diffs and check rollups. Frozen versions come from catalog/registry/private/central-candidates.json at `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`. Every option preserves this commit and all 296 slots. Future substitutions would need new evidence for the affected slots. CLEAN describes merge state only. Checks include four supporting jobs per PR. No upstream files fetched or tests rerun on build.

## [#1053](https://github.com/pgextwin/build/pull/1053) · plpgsql_check 2.12.2

1. **Recommended.** Authorize manual review of the MIT correction alongside the upgrade. Muse would document the metadata conflict and check the export list against the new pin.
2. Require a separate license review first. Muse would isolate the label evidence and keep the upgrade on hold pending owner resolution.

**Both choices.** Keep 2.12.1 on PG15–19 (5 slots). Frozen HEAD unchanged.

**Evidence.** Open, draft, CLEAN, HEAD `7b63242703faa630fde6c8b28d1a61ecc506aee5`. [Run 51991744820](https://github.com/pgextwin/build/actions/runs/51991744820) recorded 9/9 successful, Windows PG15–19 5/5 passed. The adapter adds the exact new pin and updates the export audit. The README describes 54 exports.

**Files under extensions/plpgsql_check/** `README.md`, `README_ja.md`, `adapter.ps1`, `extension.json`.

**License.** extension.json changes the package line from “BSD 3-Clause” to “MIT”. Both READMEs explain the discrepancy. licenses/LICENSE at base and head contains the MIT permission grant, notice condition and warranty disclaimer, with identical SHA-256 4a809aded5299bdab8903901a1a06bf1cafc6fec8bb4cd803b0389fc8333fe1f. The README reports upstream META.json says bsd. That upstream assertion was not independently checked.

**Blockers.** Formal connection NO-GO. Correcting the label exceeds automatic candidate owner-followup scope. The five Wave0 results belong to 2.12.1.

## [#1052](https://github.com/pgextwin/build/pull/1052) · orafce 4.17.4

1. **Recommended.** Queue 4.17.4 for post-freeze review. Muse would compare both pins and verify the guard and contract across five majors.
2. Skip this update. Muse would retain 4.17.3 as the comparison point for the next stable candidate.

**Both choices.** Keep 4.17.3 on PG15–19 (5 slots). Frozen HEAD unchanged.

**Evidence.** Open, draft, CLEAN, HEAD `d2f6710d1b4e31255fc3c03c51eda9e2d96464a2`. [Run 51960508449](https://github.com/pgextwin/build/actions/runs/51960508449) recorded 9/9 successful, Windows PG15–19 5/5 passed. The declaration and adapter agree on the pin and the magic.c version guard moves to 4.17.4.

**Files under extensions/orafce/** `adapter.ps1`, `extension.json`.

**License.** No license text or package label changes in the diff.

**Blockers.** The freeze selects 4.17.3. Source, license, exports and test contract still need manual review for the new pin.

## [#1051](https://github.com/pgextwin/build/pull/1051) · pg_textsearch 1.7.0

1. **Recommended.** Queue a separate 1.7.0 review. Muse would compare file lists and verify the additional file and upgrade path on all three majors.
2. Defer 1.7.0. Muse would retain the 1.6.1 inventory as baseline until the file change is explained.

**Both choices.** Keep 1.6.1 on PG17–19 (3 slots). Frozen HEAD unchanged.

**Evidence.** Open, draft, CLEAN, HEAD `8c79d91d01f9b0ce0b1cdb80f8bb945c3112a0d3`. [Run 51522188014](https://github.com/pgextwin/build/actions/runs/51522188014) recorded 7/7 successful, Windows PG17–19 3/3 passed. The declaration updates the pin and raises expectedCount from 24 to 25.

**Files under extensions/pg_textsearch/** `extension.json`.

**License.** The license entry is unchanged context in the diff.

**Blockers.** The extra packaged file needs identification and review alongside source, licensing, exports and tests. Coverage is PG17–19 only.

## [#1040](https://github.com/pgextwin/build/pull/1040) · semver 0.43.0

1. **Recommended.** Wait for a permitted upstream fix to both issues. Muse would review a corrected pin for PG16–19 installation, upgrade, index comparisons and boundary tests when available.
2. Authorize private patch assessment only. Muse would compare the diagnostic patch with this head and document maintenance risks. Distribution remains blocked.

**Both choices.** Keep semver outside the roster. Any future PG16–19 addition would require four new slots or four replacements. Frozen HEAD unchanged.

**Evidence.** Open, non-draft, BEHIND, HEAD `b82b15ced1dc369ec06118f0b673daf916366f01`. [Run 50405784098](https://github.com/pgextwin/build/actions/runs/50405784098) recorded 4/9 successful, Windows PG15–19 0/5 passed. The PR adds a declaration, adapter and tests. Its description attributes PG16–19 failures to MSVC C2375 and PG15 to overflow handling. The supplied local patch diagnosis passed PG16–19 4/4 separately. It is absent from this head.

**Files under extensions/semver/** `README.md`, `adapter.ps1`, `extension.json`, `licenses/LICENSE`, `tests/smoke-test.ps1`, `tests/smoke.sql`, `tests/test-contract.json`.

**License.** Adds licenses/LICENSE naming the PostgreSQL License and declares its packaging and label.

**Blockers.** The branch trails base and every Windows job failed. Both declaration conflicts and Windows integer overflow need fixes. PG15 is historical only.

Run `python3 test_offline.py` from this directory to check packet completeness offline.
