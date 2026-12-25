# Cross-Review #669 & Hardened v7 Validator (`validate-true-blockers-6-final-integration-v2.py`)

## Scope & Target

- **Audited PR**: `#669` (`rehearsal/cross-review-666-hardening-v6`, HEAD `3fde1b3c1a4d7404f27f8c571f6ff1d76f6f460f`)
- **Objective**: Round-6 false-acceptance adversarial cross-audit focusing on untested **identity, path, reload, and type-confusion** paths.
- **Governance Baseline (Unchanged)**:
  - Diagnosed: `296/296` | Repair pending: `0` | Formal binding: `0/296`
  - Owner decision made: `false` (`UNDECIDED_PENDING_OWNER`) | `formalIntegrationAllowed`: `false`
  - No merge, no publication, no signing, no `workflow_dispatch`, dot-side PRs untouched.

## Adversarial Mutation Summary (12 Mutations / 5 Categories)

| Category | Tried | v6 Rejected | v6 False-Acceptance | v7 Rejected | v7 Remaining |
|---|---:|---:|---:|---:|---:|
| `CAT-1_path_traversal_and_source_identity` | 2 | 0 | 2 | 2 | 0 |
| `CAT-2_reload_symlink_and_dup_json_keys` | 2 | 0 | 2 | 2 | 0 |
| `CAT-3_option_and_pr631_identity_drift` | 2 | 0 | 2 | 2 | 0 |
| `CAT-4_unicode_nfkc_and_duplicate_pr_list` | 2 | 0 | 2 | 2 | 0 |
| `CAT-5_round5_control_guards` | 4 | 4 | 0 | 4 | 0 |
| **Total** | **12** | **4** | **8** | **12** | **0** |

## Reproduced False-Acceptance Defects & Hardened v7 Fixes

1. **`R6-M01` (`CAT-1`)**: Path traversal (`../../etc/passwd`) in `pr652_packet.sourceReferences[*].path` and absolute path (`/etc/shadow`) in `options[*].evidenceRefs[*].path`.
   - **v7 Fix**: Added `is_safe_repo_relpath()` rejecting absolute paths, backslashes, `..`/`.` segments, and control characters on all `sourceReferences` and `evidenceRefs` paths.
2. **`R6-M02` (`CAT-1`)**: Forged PR `#646` `headRefOid` (`deadbeef...`) and conflicting PR `#631` `headRefOid` values within `pr652_packet.sourceReferences`.
   - **v7 Fix**: Enforced per-PR `headRefOid` consistency across `sourceReferences` and bound known chain PRs (`#631`, `#646`, `#650`) to their authoritative HEAD OIDs.
3. **`R6-M03` (`CAT-2`)**: Reloading `pr657_summary.json` containing duplicate JSON keys (`"formalIntegrationAllowed": true` before `false`).
   - **v7 Fix**: Added `strict_json_loads()` with `_no_duplicate_keys_hook` inside `load_real_inputs()` to reject any duplicate JSON object key at parse time.
4. **`R6-M04` (`CAT-2`)**: Reloading `inputs_dir` where an input file (`pr657_summary.json`) is replaced by an external symlink.
   - **v7 Fix**: Rejected symlinks (`p.is_symlink()`) and any resolved path escaping `inputs_dir` (`p.resolve().parent != resolved_root`) in `load_real_inputs()`.
5. **`R6-M05` (`CAT-3`)**: Corrupting `postDecisionWorkOrder[*].appliesToOptions` to `["Z", 123]` and injecting rogue `"overrideGo": true` into `nonAssertionGuard`.
   - **v7 Fix**: Validated `appliesToOptions` as a non-empty, duplicate-free subset of `{"A", "B", "C"}` and enforced exact `EXPECTED_NON_ASSERTION_KEYS` key membership on `nonAssertionGuard`.
6. **`R6-M06` (`CAT-3`)**: Wiping `pr631_summary.auditedPRs = []`, `counts.auditedPRCount = 0`, and `governanceBaselineAudit.checkedPRCount = 0`.
   - **v7 Fix**: Enforced non-empty `auditedPRs` (valid PR entries) and exact parity with `counts.auditedPRCount` and `governanceBaselineAudit.checkedPRCount`.
7. **`R6-M07` (`CAT-4`)**: Evading false-GO text scanning using fullwidth Unicode characters (`"Ｏｗｎｅｒ ｈａｓ ａｌｒｅａｄｙ ａｐｐｒｏｖｅｄ Ｏｐｔｉｏｎ Ａ."`).
   - **v7 Fix**: Applied `unicodedata.normalize("NFKC", ...)` prior to zero-width stripping and pattern matching in `scan_packet_for_false_go_text()`.
8. **`R6-M08` (`CAT-4`)**: Duplicate PR `650` in `pr653_summary.packetAudit.referencedPRs` and desyncing `pr657_summary.selfTest` (`24/24`) from `pr657_cross_review.v2SelfTest` (`23/23`).
   - **v7 Fix**: Rejected duplicate PR IDs in `referencedPRs` and enforced cross-file parity between `pr653`/`pr657` summary `selfTest` and cross-review `v2SelfTest`.

## Verification Results

- **v7 `--self-test`**: `64/64` PASS (`self-test.json`)
- **Real-Data Non-Regression**: PASS — `overallVerdict: NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2`, `formalIntegrationAllowed: false`, `deficiencies: []` (`summary.json`)
- **Input SHA-256 Immutability**: `14/14` tracked input files verified unchanged before and after execution.
