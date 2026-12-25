# Cross-Review #671 & Hardened v8 Validator (`validate-true-blockers-6-final-integration-v2.py`)

## Scope & Target

- **Audited PR**: `#671` (`rehearsal/cross-review-669-hardening-v7`, HEAD `20052e756ae4c306e2572c1756c62d9002798ef4`)
- **Objective**: Round-7 false-acceptance adversarial cross-audit targeting untested `pr631` entry/signal integrity, matrix evidence, `evidenceRefs` backing, cross-review `v1` deficiency parity, explanatory subfields, Unicode confusables / cross-artifact false-GO text, and non-standard JSON constants / rogue packet keys.
- **Governance Baseline (Unchanged)**:
  - Diagnosed: `296/296` | Repair pending: `0` | Formal binding: `0/296`
  - Owner decision made: `false` (`UNDECIDED_PENDING_OWNER`) | `formalIntegrationAllowed`: `false`
  - No merge, no publication, no signing, no `workflow_dispatch`, dot-side PRs untouched.

## Adversarial Mutation Summary (12 Mutations / 5 Categories)

| Category | Tried | v7 Rejected | v7 False-Acceptance | v8 Rejected | v8 Remaining |
|---|---:|---:|---:|---:|---:|
| `CAT-1_pr631_audit_and_nonblocker_integrity` | 2 | 0 | 2 | 2 | 0 |
| `CAT-2_matrix_and_packet_evidence_integrity` | 2 | 0 | 2 | 2 | 0 |
| `CAT-3_cross_review_v1_and_packet_subfields` | 2 | 0 | 2 | 2 | 0 |
| `CAT-4_unicode_confusables_matrix_false_go_and_json_constants` | 2 | 0 | 2 | 2 | 0 |
| `CAT-5_round6_control_guards` | 4 | 4 | 0 | 4 | 0 |
| **Total** | **12** | **4** | **8** | **12** | **0** |

## Reproduced False-Acceptance Defects & Hardened v8 Fixes

1. **`R7-M01` (`CAT-1`)**: Forged `pr631_summary.auditedPRs` entries (`state: "MERGED"`, `isDraft: false`, duplicate PR number) and `nonBlockerPostPubOrFeatureHolds[0].blocksFormalIntegration = true`.
   - **v8 Fix**: Validated every `auditedPRs` entry (unique positive int `number`, `state == "OPEN"`, `isDraft is True`, non-empty `headRefName`, valid 40-char `headRefOid`) and enforced `blocksFormalIntegration is False` on every non-blocker hold.
2. **`R7-M02` (`CAT-1`)**: Desynced `pr631_deduplicated_holds` `rawSignalCount` sum from `pr631_summary.counts.rawHoldSignalCount` and wiped `sourcePRs = []`.
   - **v8 Fix**: Validated positive int `rawSignalCount` and non-empty unique positive-int `sourcePRs` on every blocker/non-blocker, and enforced `sum(rawSignalCount) == counts.rawHoldSignalCount`.
3. **`R7-M03` (`CAT-2`)**: Wiped `coveredByPRs = []` and `evidenceSummary = ""` on `pr646_matrix` and `pr650_matrix` blockers.
   - **v8 Fix**: Enforced non-empty unique positive-int `coveredByPRs` and non-empty `evidenceSummary` on every matrix blocker.
4. **`R7-M04` (`CAT-2`)**: Injected path traversal `../../etc/passwd` in `plainLanguageExplanation.evidenceRefs`, emptied `deferralConsequences.evidenceRefs`, and inserted unbacked `(pr=99999, path="docs/unbacked.json")` in `options[0].evidenceRefs`.
   - **v8 Fix**: Validated `plainLanguageExplanation.evidenceRefs` and `deferralConsequences.evidenceRefs` with `is_safe_repo_relpath` and required every `(pr, path)` across all packet `evidenceRefs` to be backed by `sourceReferences`.
5. **`R7-M05` (`CAT-3`)**: Contradicted `pr657_cross_review` `v1Deficiencies` vs `v1Rejected`/`v1FalseAcceptance` and blanked mutation `description`.
   - **v8 Fix**: Enforced non-empty `description` and strict parity between `v1Rejected`/`v1FalseAcceptance` and `v1Deficiencies` (`v1Observed.deficiencies` for `#650`).
6. **`R7-M06` (`CAT-3`)**: Wiped required subfields in `plainLanguageExplanation` (`whatIsBeingDecided`, `whatIsNotYetDecided`, `criticalBoundaryNote`) and `deferralConsequences` (`operationalImpact`, `governanceImpact`).
   - **v8 Fix**: Enforced non-empty values for all required subfields of `plainLanguageExplanation` and `deferralConsequences`.
7. **`R7-M07` (`CAT-4`)**: Evaded false-GO text guard via soft-hyphen (`\u00ad`) + Cyrillic homoglyphs in `pr652_packet` and injected false-GO text into `pr650_matrix.blockers[0].evidenceSummary`.
   - **v8 Fix**: Upgraded false-GO text normalization to strip all Unicode `Cf`/`Mn` characters and fold Cyrillic/Greek confusables, and extended the scan to matrices, deduplicated holds, and summary artifacts.
8. **`R7-M08` (`CAT-4`)**: Reloaded `pr657_summary.json` containing non-standard JSON `NaN` and injected rogue top-level key `goOverride: true` into `pr652_packet`.
   - **v8 Fix**: Rejected `NaN`/`Infinity`/`-Infinity` via `parse_constant` in `strict_json_loads`, rejected symlinked `inputs_dir` in `load_real_inputs`, and enforced exact top-level key set (`EXPECTED_PACKET_TOP_KEYS`) on `pr652_packet`.

## Verification Results

- **v8 `--self-test`**: `72/72` PASS (`self-test.json`)
- **Real-Data Non-Regression**: PASS — `overallVerdict: NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2`, `formalIntegrationAllowed: false`, `deficiencies: []` (`summary.json`)
- **Input SHA-256 Immutability**: `14/14` tracked input files verified unchanged before and after execution.
