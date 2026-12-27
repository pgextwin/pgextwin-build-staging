#!/usr/bin/env python3
"""Offline source/contract checks only. This is not execution of C# or Win32."""
import pathlib, sys, ctypes
root=pathlib.Path(sys.argv[1])
cli=root/"dotnet/src/PgExtWin.Cli"
tests=root/"dotnet/tests/PgExtWin.Contract.Tests"
s=(cli/"WindowsProtectedApplyCandidate.cs").read_text()
f=(tests/"WindowsProtectedApplyCandidateTests.cs").read_text()
cmd=(cli/"InstallCommand.cs").read_text()
runner=(tests/"Program.cs").read_text()
checks={
 "apply_failclosed_before_trust": cmd.index("if(request.Apply)") < cmd.index("InstallTrust.Policy.FromTrustedAssembly()") < cmd.index("InstallTrust.VerifyAsync") and '"install_apply_not_available"' in cmd,
 "no_production_native_call": "WindowsProtectedApplyCandidate" not in cmd and "SwapFixtureOnly" not in cmd,
 "opt_in_guards": s.startswith("#if PGEXTWIN_INSTALL_PLAN") and f.startswith("#if PGEXTWIN_INSTALL_PLAN") and "#if PGEXTWIN_INSTALL_PLAN\nawait InstallCandidateTests.RunAsync(Check);\nWindowsProtectedApplyCandidateTests.Run(Check);" in runner,
 "verified_typed_input": "Prepare(VerifiedWindowsApplyInput input, bool replace)" in s and "InstallCandidate.ReadWindowsTarget" in s,
 "grant_rechecked": "input.Grant.Files.TryGetValue" in s and "StrictJson.Sha256(f.Bytes) != pin" in s and "seen.Count != input.Grant.Files.Count" in s,
 "no_follow_directory_chain": "OpenReparsePoint | (directory ? BackupSemantics" in s and "PinDirectory(parentPath)" in s and "ShareRead | ShareWrite : pinOnly ? ShareRead : 0u" in s,
 "volume_fileid_link": "GetFileInformationByHandle" in s and "id.Volume" in s and "f.Links != 1" in s and "GetIdentity(x.Handle, x.Directory) != x.Id" in s,
 "exact_canonical_path": "GetFinalPathNameByHandleW" in s and "Held canonical Win32 path differs" in s,
 "stream_rejection": "GetFileInformationByHandleEx" in s and '!= "::$DATA"' in s and "next != 0" in s,
 "handle_owner_dacl": "GetSecurityInfo(h, 1, OwnerAndDacl" in s and "ReadOwnerDacl(x.Handle) != x.OwnerDacl" in s and "original.OwnerDacl != staged.OwnerDacl" in s,
 "postgres_executable_handles": 'new[] { "pg_config.exe", "postgres.exe" }' in s and "pinOnly:true" in s and "RequirePostgresStopped()" in s,
 "loaded_module_query_only": "RmRegisterResources" in s and "RmGetList" in s and "RmShutdown" not in s and "RmRestart" not in s and ".Kill(" not in s,
 "existing_ownership_and_sequence": "ParseOwnership" in s and "input.Grant.Sequence < ownership.Sequence" in s and "ProtectedApplyDecision.Decide" in s and "existing ownership record" in s,
 "existing_pending_recovery": '"JOURNAL.json"' in s and '"pending"' in s and "Interrupted transaction requires reviewed recovery" in s,
 "durable_create_new_fixture": "CreateFixtureStaged" in s and "CreateNew, OpenReparsePoint | WriteThrough" in s and "RandomAccess.FlushToDisk(h)" in s and "Hash(pin) != expectedHash" in s,
 "rename_no_overwrite": "SetFileInformationByHandle(file.Handle, FileRenameInfo" in s and "RenameBuffer(parent.Handle.DangerousGetHandle()" in s and "Flags remain all zero" in s,
 "same_retained_rollback": "RenameHeld(staged, parent, tempName)" in s and "RenameHeld(original, parent, targetName)" in s and "Hash(original) != oldHash" in s and "Hash(staged) != newHash" in s,
 "no_delete_or_path_move_in_candidate": all(x not in s for x in ["File.Delete(", "File.Replace(", "File.Move(", "Directory.Delete(", "Directory.Move("]),
 "fixture_use_only": 'Directory.CreateTempSubdirectory("pgextwin-win32-apply-fixture-")' in f and "OperatingSystem.IsWindows()" in f and 'SKIP: native Windows' in f and 'fixture interruption' in f,
 "fixture_negatives_and_readback": "CreateHardLinkW" in f and "additional NTFS data stream denied" in f and "held IDs and ACL" in f and "independent fixture readback" in f,
}
# Independent ABI layout sanity on the local pointer size; not a Win32 API test.
class RenameHeader(ctypes.Structure):
    _fields_=[("flags",ctypes.c_uint32),("root",ctypes.c_void_p),("name_length",ctypes.c_uint32)]
checks["local_abi_layout_reference"]=(RenameHeader.root.offset,RenameHeader.name_length.offset)==((8,16) if ctypes.sizeof(ctypes.c_void_p)==8 else (4,8))
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL"),name)
if not all(checks.values()): raise SystemExit(1)
print(f"{len(checks)}/{len(checks)} offline source/ABI checks PASS; C#/Windows not executed")
