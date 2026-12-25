# WinFlex local-source path identity — corrective static preparation (NO-GO)

Exact base #587 `d9b28da6e67169133c2795d4e35fd208c5a2825f`, #654 HOST9 remaining WinFlexBison 2.5.24 origin delivery, one original. This verifier is separate from the #656 SDK/core archive review and #673 three source-tar observations. The historical private Muse possession/rehash is **not** a positive trusted-host intake. No actual WinFlex original, Windows execution or host receipt is supplied here.

## Reproduced existing contract mismatch

The #587 verifier admitted a fully qualified regular leaf without ensuring that the supplied address was a local drive or that all parent directories were non-reparse. Its staged-copy caller relies on this existing verifier. On virtual paths, the old byte/PE verifier reported LOCAL_ORIGINAL_STATIC_IDENTITY_ONLY for eight deliberately incompatible path metadata fixtures: UNC, device namespace, remote and unknown mapped-drive type, two parent/ancestor reparse cases and two parent/ancestor link cases. No real share, device, filesystem link or executable was touched. The tiny synthetic ZIP includes an inert format-marker PE fixture, not a functional program, and test-only pins are used within the test call.

## Minimal correction

Before reading archive bytes, maintain the explicit absolute basename contract and on Windows require a drive-qualified local address, not UNC/device/other stream. Query only the drive root type via Windows drive metadata (known local kinds accepted; remote/unknown/absent refused). Check the regular leaf and every parent directory for the already-required non-reparse property; reject a parent link or reparse observation. No actual Windows API behavior is claimed by the stub test. This accurate implementation of the existing local-source path condition does not add an admission or formal gate. It is not a replacement for the existing owned-workspace/read-only ACL, transport and actual trusted-host proof, or a guarantee against concurrent path changes; those remain the enclosing operator's conditions.

The fixed original 1,042,625-byte archive SHA, 569,344-byte root WinFlex executable SHA and static PE I386 format, ZIP/CRC/member checks, staged-copy recheck, cleanup, adapter and declared toolchain are unchanged. No download, temporary copy, build, public upload or execution. The explicit host path still must be genuinely supplied and independently verified.

## Executed self-test

    python3 -B docs/stage1-winflex-handoff-v1/test-winflex-local-path.py

Append `--prior-script <EXACT_587_SCRIPT>` for the prior reproduction. Fixed 28/28: 8 newly refused incompatible path metadata fixtures before any archive-data read, 5 normal virtual local paths, 13 existing rejection cases, one drive API-selector stub check and one production pin-set equality check. Original 26/26 reproduction/regression including all eight old incorrect path admissions. Production pin bytes are not obtained or substituted. This tests the Python verifier and API selection only; PowerShell/actual Windows and prior #587 12/12 environment/40/40 other evidence are separate historical tests, not claimed as rerun.

Actual host admission 0/9, local WinFlex final receipt 0/1, diagnosis 296/296, repair 0, formal 0/296, six true formal blockers remain open. No CI dispatch, merge, signing, publication, external contact or formal operation.
