# plpgsql_check Final 5 Slots Direct Dispatch-Ready Input Pack (v3)

- **Target Cohort**: `plpgsql_check|15`, `plpgsql_check|16`, `plpgsql_check|17`, `plpgsql_check|18`, `plpgsql_check|19` (5/5 **READY**)
- **Live Candidate Target**: `pgextwin/private-prep` `candidate/final-296-v1` HEAD `3525b403ee04f0a4150b42670fbd0a0f23b75715`
- **Workflow**: `.github/workflows/single-slot-final.yml` (git blob `b21d1e412b2610c6b955525b10fd0386bb34e233`, raw SHA-256 `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`)
- **Numerator**: `plpgsql_check` final ready inputs `0/5 → 5/5 (+5)`; formal `plpgsql_check` final `0/5` and formal binding `0/296` maintained.
- **Overlap Check**: 0/5 overlap with existing open Draft PRs (`#723`/`#802` pre-wiring HOLDs on stale HEADs; `#812`/`#826` wiring PRs; `#818` post-run evidence on pre-`#829` `07f7a080` lacking standard `PACKAGE-INFO.json` `package`/`upstream` fields; `#825`/`#838` `runtime_witness`).
- **Zero Fabrication**: Operator-only dynamic inputs (`live-preflight`, `sdk-receipt`, `isolation-receipt`, fresh genuine per-slot `approval.json` with `allow_pinned_plpgsql_tool_wheels_get=true` and exact 2 wheels, `sdk_preflight`, `private_input_envelope`) are never synthesized and remain `null` until Muse prepares and dispatches locally.

## Slot Matrix (5/5 READY)

| Slot | PG | Verdict | Planned Scope | Live `effective_recipe_sha256` (`3525b403`) | Prior BUILD (`07f7a080`, pre-#829) | Prior Runtime (`2f31be10`) |
| --- | --- | --- | --- | --- | ---: | ---: |
| `plpgsql_check|15` | `15.20` | **READY** | `build-final-plpgsql-check-pg15-20-private-compare-v1` | `4b02f6935dfb093d09fce68c31aa0add04cfb7f153d350eed0f22733e738dff1` | `51870398348` | `51888311992` |
| `plpgsql_check|16` | `16.16` | **READY** | `build-final-plpgsql-check-pg16-16-private-compare-v1` | `1efe272a40dcc4a7ff516d1df99241638d544fa30de0fee525c0de68e7853b49` | `51871139497` | `51888613986` |
| `plpgsql_check|17` | `17.12` | **READY** | `build-final-plpgsql-check-pg17-12-private-compare-v1` | `42c1f082a1394868ce24fb88994867600977732e98a30ebc93b1b64d200d889d` | `51871400251` | `51889022194` |
| `plpgsql_check|18` | `18.7` | **READY** | `build-final-plpgsql-check-pg18-7-private-compare-v1` | `6de8af48d294575fe15e1d006b2f93884073a2b194b0420ad9b3e2f0b77dba82` | `51871626430` | `51889418168` |
| `plpgsql_check|19` | `19.0` | **READY** | `build-final-plpgsql-check-pg19-0-private-compare-v1` | `105b34491a86ca8dc14a542fa9e2d1043c227da8e39507cb566204b48872d0e7` | `51871845553` | `51889810512` |

## Exact Single-Slot Dispatch Flow (Per Slot)

1. `python3 scripts/final-private-prep/plpgsql-check-inputs.py source-reference --slot <SLOT> --out <WORK>/source-ref.json`
2. `python3 scripts/final-private-prep/prepare-seq1-dispatch.py frame --expected-commit 3525b403ee04f0a4150b42670fbd0a0f23b75715 --slot <SLOT> --live-preflight <LIVE_PREFLIGHT> --source-reference <WORK>/source-ref.json --sdk-receipt <SDK_RECEIPT> --isolation-receipt <ISOLATION_RECEIPT> --out <WORK>/frame-dir`
3. `python3 scripts/final-private-prep/prepare-seq1-dispatch.py pack --expected-commit 3525b403ee04f0a4150b42670fbd0a0f23b75715 --slot <SLOT> --inputs <WORK>/frame-dir --approval <GENUINE_PER_SLOT_APPROVAL_JSON> --output <WORK>/dispatch-input.json`
4. `gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 --raw-field expected_commit=3525b403ee04f0a4150b42670fbd0a0f23b75715 --raw-field slot=<SLOT> --raw-field mode=build_compare --raw-field allow_pinned_get=true --raw-field sdk_preflight=<CAPSULE> --raw-field private_input_envelope=<ENVELOPE>`

## Expected Post-Run Verdict

- `readback.json`: `commit == 3525b403ee04f0a4150b42670fbd0a0f23b75715`, `mode == BUILD_COMPARE`, `formalBindingCount == 0`, `actualPlpgsqlCheckDiagnosticMetadataComparison.status == MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE_DIAGNOSTIC_ONLY`, `diagnosticPackageMetadataVerified == true`, `actualPlpgsqlCheckToolWheels.originalsDeleted == true`, `rawOriginalsUploaded == false`.
- `unsigned-inner.zip`: exact 7 members, CRC clean, standard `PACKAGE-INFO.json` containing `package`, `upstream`, `postgresql`, `candidateHead`, and `formalBindingCount == 0`.

## Offline Check

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/plpgsql-check-final-5-dispatch-ready-v3/test_plpgsql_check_final_5_ready.py
```
