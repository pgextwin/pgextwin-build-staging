# NOTICE 83-Slot Final-Closure Determination Direct Input (0/83 -> 6/83)

**Draft only · no formal catalog inclusion · no publication · no signing · no merge · no dispatch · no upstream sending · no `#930` NOTICE-bound ready batch restart (`formalBindingCount = 0`).**

## Why Priority 2 Was Executed

1. **Priority 1 re-check (`095ebfc6` SPDX remaining slots):** Read-only check of `pgextwin/private-prep` confirmed `total_count = 18` workflow runs on frozen candidate HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (12 non-NOTICE bridge/witness runs + the 6 NOTICE runs already generated in PR `#1070`). **0 new** `095ebfc6` single-slot package ZIPs exist beyond `#1070` (`n = 0`), so no additional SPDX sidecars could be genuinely generated without fabrication.
2. **Priority 2 (NOTICE final-closure determination direct input):** Executed directly from existing verified real inputs (`#1068`, `#1070`, `#1064`, and the 6 real `095ebfc6` readback receipts and inner ZIPs).

## Numerator Advancement

- **NOTICE final-closure determination direct input:** **0/83 -> 6/83 (+6)**
- **Undetermined (missing real `095ebfc6` package ZIP/receipt/SPDX):** **77/83**
- **Formal binding count:** `0` (`formalClosure = false` on all 83 slots pending owner decision, signing, and remaining formal conditions)

## Determined Slots (6/83)

Every determined slot passed all same-run `095ebfc6` checks: `buildExit = 0`, `cleanupSafe = true`, `driverWorkspaceRemoved = true`, `egressRulesRemoved = true`, `actualSdkOriginalDeleted = true`, `taskRemoved = true`, `workspaceRemoved = true`, `hasSdkPreflightEcho = true`, `guardObservedEpoch` present, `#1070` SPDX 2.3 validated (`Syft 1.54.1` + unmodified `validate-sbom.py`), and 100% byte-for-byte match on all declared `#1068` NOTICE deltas (`13/13` deltas, `19/19` ZIP license/NOTICE members re-hashed directly from the inner ZIPs).

| Slot | Version | Source Run | Recipe SHA-256 (prefix) | SPDX SHA-256 (prefix) | #1068 Deltas | ZIP Lic Members | Cleanup/Preflight | Open Formal Conditions |
| --- | --- | ---: | --- | --- | :---: | :---: | :---: | :---: |
| `pg_cron|16` | `1.6.8` | `51957702269` | `0f1ebaa3df68...` | `c75a9091c1e4...` | 3/3 | 4 | PASS | `6` held |
| `orafce|15` | `4.17.3` | `51967141901` | `ef155dc8310c...` | `3036e04367ed...` | 2/2 | 3 | PASS | `5` held |
| `orafce|16` | `4.17.3` | `51967366272` | `4c999a9630f7...` | `a87dcb8c6a0d...` | 2/2 | 3 | PASS | `5` held |
| `orafce|17` | `4.17.3` | `51967600329` | `6e6b2082f639...` | `82c0f12754ab...` | 2/2 | 3 | PASS | `5` held |
| `orafce|18` | `4.17.3` | `51967780115` | `0bf53730790c...` | `4ce6024c2333...` | 2/2 | 3 | PASS | `5` held |
| `orafce|19` | `4.17.3` | `51968000236` | `db7cbdc4ef02...` | `a882afee8b64...` | 2/2 | 3 | PASS | `5` held |

All 5 `orafce` readbacks (`15`–`19`) also carry `actualNotice61DiagnosticObservation.status = MATCH_NOTICE_61_DECLARED_NOTICE_MEMBERS_DIAGNOSTIC_ONLY` with `diagnosticPackageMetadataVerified = true`. Open formal conditions (never hidden or waived) are enumerated per slot in `notice83-final-closure-determination.json`:
- **All 6 slots:** `OWNER_FINAL_DECISION_PENDING`, `UNSIGNED_DIAGNOSTIC_ONLY_NOT_SIGNED_OR_PUBLISHED`, `FORMAL_BINDING_COUNT_ZERO`.
- **`pg_cron|16`:** `CONSUMER_RETEST_REVIEW_NEEDED`, `FINAL_RUNTIME_DEPENDENCY_BINDING_NOT_PROVIDED`, `NOTICE_AND_OTHER_MEMBERS_SEPARATE_FORMAL_REVIEW_REQUIRED`.
- **`orafce|15`–`19`:** `ORAFCE_4_17_3_VS_4_17_4_OWNER_SCOPE_BOUNDARY_PR_1064`, `PRIOR_878_WHEEL_FETCH_OBSERVATION_GAP_SEPARATE_FROM_FROZEN_INPUT`.

## Undetermined Slots (77/83)

| Extension | Missing Count | PG Majors | Determination Status |
| --- | ---: | --- | --- |
| `h3` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `http` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `hypopg` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `odbc_fdw` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pg_cron` | 4 | PG15, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pg_hint_plan` | 3 | PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pg_show_plans` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pg_squeeze` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pg_stat_monitor` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pg_tle` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pglogical` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pgmq` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pgq` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `pldebugger` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `roaringbitmap` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |
| `set_user` | 5 | PG15, PG16, PG17, PG18, PG19 | `UNDETERMINED_NO_095EBFC6_PACKAGE_ZIP_OR_RECEIPT` |

## Offline Verification

```sh
PYTHONDONTWRITEBYTECODE=1 python3 docs/notice83-final-closure-determination-0-to-6-v1/test_notice83_final_closure_determination.py
```
