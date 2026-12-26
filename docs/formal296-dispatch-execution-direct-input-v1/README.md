# Frozen-`095ebfc6` Formal-296 Dispatch-Execution Direct-Input Pack

**DRAFT ONLY / NO WORKFLOW DISPATCH / NO FORMAL INCLUSION / NO PUBLICATION / NO SIGNING / NO MERGE / FROZEN HEAD `095ebfc6` UNCHANGED.**

## Numerator Impact
- **Frozen-`095ebfc6` formal-296 dispatch-ready direct-input coverage**: **`0/296 -> 296/296` (`+296`)**
- **Unchanged formal/actual counts (strictly `0`)**: `dispatchExecutedCount = 0/296`, `formalIntegrationCount = 0/296`, `formalPublishedCount = 0/296`, `formalSignedCount = 0/296`, `upstreamSentCount = 0/79`.

## Priority & Non-Duplication Check
- **(a) NOTICE final individual determinations (`6/83 -> (6+n)/83`)**: `n = 0` (`pgextwin/private-prep` remains at `18/18` completed runs on frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`; no new ZIPs/receipts; `#930` NOTICE-bound ready batch not restarted).
- **(b) True-blocker technical closure (`5/6 -> 6/6`)**: Blocked (sole remaining 6th item is dot-owned `HOLD-OWN-01`).
- **(c) Dispatch-execution direct-input pack (`0/296 -> 296/296`, `+296`)**: Verified against open PRs through `#1115` — zero overlap with `#1074` (3-file summary index), `#1087`, `#1096`, `#1105`, `#1107`, `#1114`, or `#1115`.

## Verbatim Workflow Contract (`pgextwin/private-prep`, `candidate/final-296-v1`)
- **Primary workflow**: `.github/workflows/single-slot-final.yml` (inputs: `expected_commit`, `allow_pinned_get`, `slot`, `mode`, `sdk_preflight`, `private_input_envelope`)
- **Batch alternative**: `.github/workflows/batch-slot-final.yml` (`width` 1..5, `packets`, artifact `wave-{{RUN_ID}}-a1-{{LANE_INDEX}}` containing `readback.json` + `unsigned-inner.zip`)
- **Runtime-only placeholders**: `{{SDK_PREFLIGHT_CAPSULE_B64}}`, `{{PRIVATE_INPUT_ENVELOPE_B64}}`, `{{RUN_ID}}`, `{{LANE_INDEX}}`
- **Grounding**: Frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`effective-recipes.json` SHA-256 `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`), `#1087`, `#1105`
- **JSONL SHA-256**: `65c51741d568a5610c2dcc7851dabb38d15bc0eca4ac040fca71c3923ddfa5a8`
- **Counts**: `296` total slots (`{'build_compare': 288, 'runtime_witness': 8}`), `83` NOTICE/SPDX slots, `4` `HOLD-OWN-01` Policy A gated slots.

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/formal296-dispatch-execution-direct-input-v1/test_formal296_dispatch_execution.py
```
