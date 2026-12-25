# Cross-Review False-Acceptance Audit & Minimal Hardening for PR #627 and PR #630 (v2)

## Scope & Governance
- **Targets Audited**:
  - PR `#627` (`scripts/resolve-not-included-16-gap.py` — non-included 16-item shortfall resolver)
  - PR `#630` (`scripts/validate-priority-actions-45.py` — priority actions 45-row validator)
- **Dot PRs Untouched**: `#628`, `#629` (not modified or referenced).
- **Governance Guardrails**: Read-only against all production/staging inputs (`inputImmutabilityVerified: true`), zero formal binding (`0/296`), zero publication, zero signing, zero merge, zero `workflow_dispatch`.

## Reproduced False-Acceptance Counter-Examples (6 / 6 Reproduced on v1 -> 6 / 6 Rejected on v2)

| Case ID | Target PR | False-Acceptance Defect Reproduced on v1 | v1 Observed (Bug) | v2 Hardened Result (Fixed) |
|---|---|---|---|---|
| `627-D1` | `#627` | Placeholder JA (`"TBD"`) & implausible future date (`"2099-01-01"`) accepted as complete supplement | `fullySupplementableNotPlanned >= 6`, `incomplete = 0` | Rejected into `incompletePublicCandidateHold` (`missingFields` flagged) |
| `627-D2` | `#627` | Empty-host URL (`"https://"`) & localhost URLs passed `^https://[^\s]+$` | `incompletePublicCandidateHold = 0` | Rejected via `urlparse` strict hostname & loopback check |
| `627-D3` | `#627` | Duplicate identity file (`pg_crash_dup.json` with `name="pg_crash"`) inflated supplement count (`6 -> 7`) and shrank `unidentifiedRemainderHoldMin` (`6 -> 5`) | `fully=7`, `unidentified=5` | Rejected (`duplicate_identity_name` + `filename_name_mismatch`), `unidentified` never shrunk by invalid/duplicate files |
| `630-D1` | `#630` | Garbage/empty/failed actual fields (`finalEffectiveRecipeSha256="not-a-sha"`, `sdkActualHostIntake=""`, `privateCandidateHead="TBD"`, `actualReviewResult="FAIL"`, `formalBindingCount=-1`) passed as `ACTUAL_READY_NO_HOLD` | `ACTUAL_READY_NO_HOLD`, `deficiencies=[]` | Strictly rejected as `STATIC_EVIDENCE_DEFICIENT` with exact `invalid_actual_field:*` codes |
| `630-D2` | `#630` | `actual.state="HOLD_UNSUPPLIED_ACTUAL_FINAL_DECISION"` bypassed into `ACTUAL_READY_NO_HOLD` when `remainingSubjectKeys=[]` & non-null dummy actuals | `ACTUAL_READY_NO_HOLD`, `deficiencies=[]` | Strictly rejected (`ACTUAL_HOLD_STATE_CONTRADICTION`) |
| `630-D3` | `#630` | Cross-PG-major / unknown `dependsOnProviderSlots` (`pg_cron\|15`, `nonexistent_ext\|16` on PG16 row) & mismatched `sdkExpected.key` (`sdk:19`) passed silently | `STATIC_EVIDENCE_VALID_ACTUAL_HOLD`, `deficiencies=[]` | Strictly rejected (`sdkExpected_pg_major_mismatch`, `provider_slot_pg_major_mismatch`, `unknown_provider_slot`) |

## Verification Summary
- **v2 Self-Tests**: `resolve-not-included-16-gap.py --self-test` **11/11 PASS**; `validate-priority-actions-45.py --self-test` **7/7 PASS** (**18/18 PASS** total).
- **Unmodified Real-Data Non-Regression**: **PASS**
  - `#627` v2 on unmodified real `pgextwin/catalog` + PR `#610`: `6` fully supplementable + `4` scope-HOLD + `6` unidentified remainder HOLD (`inputImmutabilityVerified: true`).
  - `#630` v2 on unmodified real PR `#603` + PR `#615` + `pgextwin/catalog`: `45/45` `STATIC_EVIDENCE_VALID_ACTUAL_HOLD`, `0` deficient, `0` actual ready (`inputImmutabilityVerified: true`).

## Files Included
- `scripts/resolve-not-included-16-gap.py` — Hardened v2 resolver (fixes `627-D1/D2/D3`)
- `scripts/validate-priority-actions-45.py` — Hardened v2 validator (fixes `630-D1/D2/D3`)
- `docs/cross-review-627-630-hardening-v2/README.md` — This cross-review report
- `docs/cross-review-627-630-hardening-v2/cross-review-results.json` — Machine-readable before/after proof across all 6 counter-examples + real-data non-regression
