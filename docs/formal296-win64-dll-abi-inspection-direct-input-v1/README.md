# Frozen `095ebfc6` 296-Slot Windows PE/DLL Dependency & MSVC/PG ABI Binary-Inspection Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows PE/DLL dependency & MSVC/PG ABI binary-inspection direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `f973ee238065b270c86f8576988018563bb11b492908b1ea9e31b909f782261d`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - Forbidden runtime DLL deny-list: `VCRUNTIME140D.dll, VCRUNTIME140_1D.dll, MSVCP140D.dll, ucrtbased.dll, cygwin1.dll, msys-2.0.dll`

## Contents
1. `formal296-win64-dll-abi-inspection.jsonl`: 296 canonical direct-input rows with per-slot ZIP extract commands, `dumpbin /headers` (`IMAGE_FILE_MACHINE_AMD64`), `dumpbin /dependents` (runtime & bridge DLL audit + debug/Cygwin/MSYS2 deny-list), `dumpbin /exports` (`Pg_magic_func` ABI check), provenance pins, and zeroed inspection receipt templates.
2. `formal296-win64-dll-abi-inspection-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_win64_dll_abi_inspection.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `binaryInspectedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
