# Formal-Integration 296-Slot Pre-Integration Gate Direct-Input Pack (`0/296 -> 296/296`, `+296`)

## Numerator Impact
- **Formal-integration pre-integration gate direct-input coverage**: **`0/296 -> 296/296` (+296)**
- **Formal integration itself (unchanged)**: **`0/296`** (`formalIntegrationCount = 0`, `allPreIntegrationGatesCleared = false` for all 296 slots).

## Non-Duplication & Delta Scope
- Grounded directly in `#1095` (`muse/formal296-sequence-simulation-v1`, HEAD `06fb051a01a7b78e0a5253ceae9a95390ec2af86`, `result.json` SHA-256 `a1e7c9a92024f95af53b0e12608a4d469937346c991851e3a87eee5763e295f3`) and `#1087` (`catalog-v4-postbuild-assembly-296`, HEAD `70d4cbf4057613ed3d848c4dc4e1c26c605400b8`).
- Does not duplicate `#1085` (ordinary180 admission design), `#1086` (execution sequence CSV), `#1087` (post-build catalog-v4 assembly), or `#1095` (tabletop simulator); translates all 296 slots (`21 simulation-pass` + `275 blocked`) into uniform, machine-checkable **pre-integration gate checklists (`GATE_01`–`GATE_10`)**, **go/no-go predicates**, and **`formalIntegrationDecisionRecord` templates**.

## Breakdown by `#1095` Bucket (296 Slots)

| `#1095` Bucket | Slots |
|---|---:|
| `notice` | 83 |
| `ordinary` | 180 |
| `priority` | 12 |
| `simulation-pass` | 21 |

## Gate Coverage Across All 296 Slots

| Gate ID | Applicable Slots |
|---|---:|
| `GATE_01_OWNER_FINAL_CONFIRMATION_PR1088` | 296 |
| `GATE_02_CLEAN_REPOS_REAL_IDS_PR1090_PR1102` | 296 |
| `GATE_03_FROZEN_095EBFC6_GENUINE_RUN_AND_RECEIPT` | 296 |
| `GATE_04_EFFECTIVE_RECIPE_AND_SDK_SHA256_MATCH` | 296 |
| `GATE_05_PRIORITY12_PRODUCER_EVIDENCE_PR1089` | 12 |
| `GATE_06_NOTICE83_PRODUCER_BINDING_AND_SYFT_SPDX23_PR1099` | 83 |
| `GATE_07_ORDINARY180_SELECTOR_ADOPTION_PR1085_PR1094` | 180 |
| `GATE_08_PLLUA16_ADAPTER_PREPARATION_PIN_PR1080` | 1 |
| `GATE_09_BRIDGE_CENTRAL_PROVIDER_RECEIPTS_PR1082` | 12 |
| `GATE_10_HOLD_OWN_01_OWNER_POLICY_A_APPROVAL` | 4 |

## Pack Integrity & Offline Verification
- **Frozen HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`
- **Gates JSONL SHA-256**: `1592650b914d886472267f5a0721a835978ae4b477a24d6162e59fb4103cc5c8`
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/formal296-preintegration-gate-direct-input-v1/test_formal296_preintegration_gates.py
```
