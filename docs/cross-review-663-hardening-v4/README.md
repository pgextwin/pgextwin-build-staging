# Cross-Review #663 (Round 3) — Hardened v4 Final Integrated Re-Verification Validator

Read-only adversarial false-acceptance cross-audit (Round 3) targeting PR `#663` (`rehearsal/cross-review-661-hardening-v3`, HEAD `9e0a68d5599fdf7783f6547b6101bd6f1f0f3733`, `scripts/validate-true-blockers-6-final-integration-v2.py`).

## Totals
- **Mutations tried**: `12` (`6` categories)
- **#663 v3 correctly rejected**: `4`
- **#663 v3 false-acceptance reproduced**: `8` (`R3-M01`–`R3-M08`)
- **Hardened v4 strictly rejected**: `12`
- **Hardened v4 false-acceptance remaining**: `0`
- **v4 Self-test**: `40/40` PASS (`+8` Round-3 regression checks `r3_m01`–`r3_m08`)
- **Real-data non-regression**: `NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2` (`formalIntegrationAllowed: false`, `deficiencies: []`)
- **Input SHA-256 immutability**: `14/14` tracked input files unchanged before and after validation

## Fixed Defects (R3-M01 – R3-M08)
1. **R3-M01 (`CAT-1_packet_body_shell_and_whitespace_bypass`)**: Enforce non-empty option body fields (`title`, `description`, `reversibility`, `pros`, `cons`, `prerequisites`, `evidenceRefs`) on all 3 options (`A`/`B`/`C`) in `#652` packet.
2. **R3-M02 (`CAT-1_packet_body_shell_and_whitespace_bypass`)**: Enforce structured non-empty `sourceReferences` (PRs `{631, 646, 650}` + non-empty `path`), `postDecisionWorkOrder` (`stepOrder` + `action`), `plainLanguageExplanation.summary`, and `deferralConsequences.summary` in `#652` packet.
3. **R3-M03 (`CAT-2_packet_audit_count_drift`)**: Enforce `packetAudit.postDecisionStepsCount`, `sourceReferencesCount` (matching packet lengths), and `referencedPRs` (`{631, 646, 650}`) in `#652`/`#653` summaries.
4. **R3-M04 (`CAT-3_cross_review_mutation_and_nonreg_drift`)**: Enforce per-mutation `category` membership in `countsByCategory`, mutually exclusive boolean `v1Rejected`/`v1FalseAcceptance` flags, and mutations-to-`countsByCategory` reconciliation across `#650`/`#653`/`#657`.
5. **R3-M05 (`CAT-3_cross_review_mutation_and_nonreg_drift`)**: Enforce nested `realDataNonRegression.coverageAudit` (`#650`/`#657`) and `realDataNonRegression.packetAudit` (`#653`).
6. **R3-M06 (`CAT-4_non_cross_sha_and_schema_tamper`)**: Enforce valid non-degenerate 64-hex SHA-256 on ALL recorded input hash entries and `trackedInputFilesCount` consistency across summaries.
7. **R3-M07 (`CAT-5_blocker_nonblocker_overlap`)**: Enforce strict disjointness between `#631` true blockers and `nonBlockerPostPubOrFeatureHolds`, plus `deduplicatedUniqueHoldCount == 6 + len(nonBlockers)`.
8. **R3-M08 (`CAT-4_non_cross_sha_and_schema_tamper`)**: Enforce exact expected `schema` identifiers across all 14 input artifacts.

## Governance
- Baseline unchanged: diagnosed `296/296`, repair pending `0`, formal binding `0/296`.
- No owner decision made, no publication, no signing, no merge, no `workflow_dispatch`.
- Dot-side PRs (`#662` etc.) and `#663`'s branch untouched.
