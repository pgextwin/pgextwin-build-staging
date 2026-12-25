# Cross-Review #661 (Round 2) — Hardened v3 Final Integrated Re-Verification Validator

Read-only adversarial false-acceptance cross-audit (Round 2) targeting PR `#661` (`rehearsal/cross-review-659-hardening-v2`, HEAD `df290c31f41faf6ffca312a47451909a1f14e751`, `scripts/validate-true-blockers-6-final-integration-v2.py`).

## Totals
- **Mutations tried**: `12` (`6` categories)
- **#661 v2 correctly rejected**: `4`
- **#661 v2 false-acceptance reproduced**: `8` (`R2-M01`–`R2-M08`)
- **Hardened v3 strictly rejected**: `12`
- **Hardened v3 false-acceptance remaining**: `0`
- **v3 Self-test**: `32/32` PASS (`+8` Round-2 regression checks `r2_m01`–`r2_m08`)
- **Real-data non-regression**: `NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2` (`formalIntegrationAllowed: false`, `deficiencies: []`)
- **Input SHA-256 immutability**: `14/14` tracked input files unchanged before and after validation

## Fixed Defects (R2-M01 – R2-M08)
1. **R2-M01 (`CAT-1_pr631_summary_and_baseline_bypass`)**: Enforce `pr631_summary.counts.trueFormalIntegrationBlockerCount == 6` and strict `trueBlockersByCategory`.
2. **R2-M02 (`CAT-1_pr631_summary_and_baseline_bypass`)**: Enforce `pr631_summary.governanceBaselineAudit` (`baselineUnchanged: true`, `296/296`, `repairPending: 0`, `0/296`, `counterEvidenceCount: 0`, `counterEvidence: []`).
3. **R2-M03 (`CAT-2_packet_structure_and_content_stripping`)**: Enforce `pr652_packet.options` has strictly 3 dict items (`A`/`B`/`C`, rejecting skipped non-dict junk) and non-empty `sourceReferences`, `postDecisionWorkOrder`, `plainLanguageExplanation`, `deferralConsequences`.
4. **R2-M04 (`CAT-2_packet_structure_and_content_stripping`)**: Enforce `category == "owner-decision"` in `#652`/`#653` `packetAudit` and `#655`/`#657` `ownerPacketBridge`.
5. **R2-M05 (`CAT-3_cross_review_nonreg_and_v1_category_drift`)**: Enforce exact expected `overallVerdict` and `deficiencies == []` in `#650`/`#653`/`#657` `realDataNonRegression`.
6. **R2-M06 (`CAT-3_cross_review_nonreg_and_v1_category_drift`)**: Enforce per-category `v1Rejected + v1FalseAcceptance == tried`, category-to-totals v1 sum reconciliation, and unique non-empty mutation IDs across `#650`/`#653`/`#657`.
7. **R2-M07 (`CAT-4_python_bool_float_equality_bypass`)**: Enforce strict `int` (non-`bool`, non-`float`) values in every `categoryCounts` / `trueBlockersByCategory` dict to block Python `True == 1` / `2.0 == 2` equality bypasses.
8. **R2-M08 (`CAT-5_rogue_chain_injection`)**: Enforce exact key set on `#646`/`#650` `integratedValidatorChain` to block rogue extra keys.

## Governance
- No owner decision made, no formal binding (`0/296`), no publication, no signing, no merge, no `workflow_dispatch`.
- Dot-side PRs and `#661`'s branch untouched.
