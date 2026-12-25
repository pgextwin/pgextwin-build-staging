# Cross-Review #665 (Round 4) — Hardened v5 Final Integrated Re-Verification Validator

Read-only adversarial false-acceptance cross-audit (Round 4) targeting PR `#665` (`rehearsal/cross-review-663-hardening-v4`, HEAD `ce403341bb0a70ce4a0be7622f99db92b6073f2b`, `scripts/validate-true-blockers-6-final-integration-v2.py`).

## Totals
- **Mutations tried**: `12` (`6` categories)
- **#665 v4 correctly rejected**: `4`
- **#665 v4 false-acceptance reproduced**: `8` (`R4-M01`–`R4-M08`)
- **Hardened v5 strictly rejected**: `12`
- **Hardened v5 false-acceptance remaining**: `0`
- **v5 Self-test**: `48/48` PASS (`+8` Round-4 regression checks `r4_m01`–`r4_m08`)
- **Real-data non-regression**: `NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2` (`formalIntegrationAllowed: false`, `deficiencies: []`)
- **Input SHA-256 immutability**: `14/14` tracked input files unchanged before and after validation

## Fixed Defects (R4-M01 – R4-M08)
1. **R4-M01 (`CAT-1_option_element_and_steporder_hollowing`)**: Enforce non-empty string elements in option `pros`/`cons`/`prerequisites` and valid `{pr, path}` dicts in option `evidenceRefs`.
2. **R4-M02 (`CAT-1_option_element_and_steporder_hollowing`)**: Enforce non-empty `pr652_packet.title` and strictly sequential `1..N` `stepOrder` in `postDecisionWorkOrder`.
3. **R4-M03 (`CAT-2_pr631_nonblocker_dup_and_raw_math`)**: Enforce zero internal duplicate IDs in `#631` `nonBlockerPostPubOrFeatureHolds` and `rawHoldSignalCount - duplicatesRemoved == deduplicatedUniqueHoldCount` arithmetic.
4. **R4-M04 (`CAT-3_cross_review_evidence_hollowing`)**: Enforce non-empty per-mutation v2 rejection evidence (`v2Deficiencies` / `v2Observed.deficiencies`) and `realDataNonRegression.trackedInputFilesCount` consistency.
5. **R4-M05 (`CAT-4_pr_list_type_and_mode_tamper`)**: Enforce strictly positive integer elements in `packetAudit.referencedPRs` and `citedPRsInBody`.
6. **R4-M06 (`CAT-4_pr_list_type_and_mode_tamper`)**: Enforce exact expected read-only `mode` strings across all 7 PR summaries.
7. **R4-M07 (`CAT-5_sibling_sha_parity_and_false_go_text`)**: Enforce sibling PR input SHA-256 parity (`#646 == #650`, `#652 == #653`, `#655 == #657`).
8. **R4-M08 (`CAT-5_sibling_sha_parity_and_false_go_text`)**: Enforce false-GO / premature-approval text guard on `pr652_packet` `title`, `plainLanguageExplanation.summary`, and `deferralConsequences.summary`.

## Governance
- Baseline unchanged: diagnosed `296/296`, repair pending `0`, formal binding `0/296`.
- No owner decision made, no publication, no signing, no merge, no `workflow_dispatch`.
- Dot-side PRs (`#664` etc.) and `#665`'s branch untouched.
