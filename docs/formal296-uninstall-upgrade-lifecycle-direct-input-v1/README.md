# Frozen `095ebfc6` 296-Slot Clean-Uninstall, Upgrade & Reverse-Teardown Lifecycle Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot clean-uninstall, upgrade (`ALTER EXTENSION ... UPDATE`) & reverse-teardown lifecycle direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `a1954cecaff93d543cf13c48393f2e1a966abc66c210d9f185217350ca9f9736`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Phase-1 teardown slots (consumers / standalone): `284`
  - Phase-2 teardown slots (bridge providers uninstalled after consumers): `12`
  - Bridge-consumer slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-uninstall-upgrade-lifecycle.jsonl`: 296 canonical direct-input rows with per-slot `pgextwin.exe upgrade` / `pgextwin.exe uninstall` templates, `ALTER EXTENSION ... UPDATE` / `DROP EXTENSION IF EXISTS ... CASCADE` SQL templates, reverse-teardown dependency ordering (`mustUninstallConsumersBeforeThisSlot`), PowerShell residual DLL/`.control` absence checks, post-uninstall server health queries, provenance pins, and zeroed lifecycle receipt templates.
2. `formal296-uninstall-upgrade-lifecycle-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_uninstall_upgrade_lifecycle.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `lifecycleExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
