#!/usr/bin/env python3
"""Offline integration interface/source check only. Does not execute or compile C#."""
import pathlib, sys, json, hashlib
root=pathlib.Path(sys.argv[1])
cli=root/"dotnet/src/PgExtWin.Cli"
t=root/"dotnet/tests/PgExtWin.Contract.Tests"
rel=root/"dotnet/src/PgExtWin.Releases"
p=(cli/"Program.cs").read_text()
v=(cli/"V1Feed.cs").read_text()
ic=(cli/"InstallCommand.cs").read_text()
par=(cli/"V1Parity.cs").read_text()
native=(cli/"WindowsProtectedApplyCandidate.cs").read_text()
runner=(t/"Program.cs").read_text()
c=(t/"CliV1ContractTests.cs").read_text()
ldv=(t/"FixtureListDownloadVerifyCandidateTests.cs").read_text()
wf=(t/"WindowsApplyJournalFixture.cs").read_text()
nt=(t/"WindowsProtectedApplyCandidateTests.cs").read_text()
dl=(rel/"PinnedBrowserDownloader.cs").read_text()
atomic=(rel/"AtomicOriginalBatchDirectory.cs").read_text()
checks={
 "shared_runner_native_once":runner.count("WindowsProtectedApplyCandidateTests.Run(Check);")==1 and runner.count("WindowsApplyJournalFixture.Run(Check);")==1,
 "shared_runner_crash_modes":runner.count("--interrupt-install-fixture")==1 and runner.count("--native-apply-journal-fixture-child")==1,
 "ldv_called_once":c.count("await FixtureListDownloadVerifyCandidateTests.RunAsync(check);")==1 and ldv.count("class FixtureListDownloadVerifyCandidateTests")==1,
 "parity_test_preserved":c.count("TestParity(check, parityFixtures);")==1 and "parity_not_available" in p and "class V1Parity" in par,
 "ldv_v1item_optional_parity": "V1Parity? Compatibility = null" in v and "new V1Item(" in ldv,
 "ldv_actual_receipt_methods":all(k in p for k in ("internal static byte[] WriteReceipt","internal static void VerifyReceiptRow","internal static V1Item FindReceiptAsset")) and all(k in ldv for k in ("V1Program.WriteReceipt","V1Program.VerifyReceiptRow","V1Program.FindReceiptAsset")),
 "ldv_feed_verification_method":"public static async Task<V1Catalog> VerifyEnvelopeAsync" in v and "V1Feed.VerifyEnvelopeAsync" in ldv and "fixture-only marker" in ldv,
 "ldv_actual_downloader_injection":"HttpMessageHandler? handler = null" in dl and "new PinnedBrowserDownloader(FixtureBuildId, handler)" in ldv,
 "ldv_atomic_stage": "internal string Commit()" in atomic and "transaction.Commit()" in ldv,
 "install_typed_seam":"VerifiedWindowsApplyInput.Prepare(target,item,grant,bytes)" in ic and "Prepare(VerifiedWindowsApplyInput input, bool replace)" in native,
 "install_failclosed":ic.index("if(request.Apply)") < ic.index("InstallTrust.Policy.FromTrustedAssembly()") < ic.index("InstallTrust.VerifyAsync") and "WindowsProtectedApplyCandidate" not in ic,
 "native_fixture_interfaces":all(k in native for k in ("CreateFixtureStaged","RenameHeld","PinFile","PinDirectory","Hash(Held")) and all(k in wf for k in ("native.CreateFixtureStaged","native.RenameHeld","native.PinFile","native.PinDirectory")),
 "fixture_only_windows_optin":all(x.startswith("#if PGEXTWIN_INSTALL_PLAN") for x in (native,wf,nt)) and "OperatingSystem.IsWindows()" in wf and "Directory.CreateTempSubdirectory(Prefix)" in wf,
 "no_real_signing_or_loader_bypass":"NOT AN AUTHENTICATED CATALOG" in ldv and "production verifier must refuse" in ldv,
 "fixed_endpoint_unchanged":"https://pgextwin.github.io/catalog/feed/v1/current.json" in v and "AllowAutoRedirect = false" in v,
 "recorded_sdk":json.loads((root/"dotnet/global.json").read_text())["sdk"]=={"version":"11.0.100","rollForward":"disable"},
}
types=["V1Parity","VerifiedWindowsApplyInput","WindowsProtectedApplyCandidate","WindowsProtectedApplyCandidateTests","WindowsApplyJournalFixture","FixtureListDownloadVerifyCandidateTests"]
allcs="\n".join(x.read_text() for x in (root/"dotnet").rglob("*.cs"))
checks["unique_new_type_defs"]=all(allcs.count("class "+x+"\n")+allcs.count("class "+x+" :")==1 for x in types)
# Confirm standalone #1446 and #1449 fixture sources were not placed into
# production namespaces or release workflows by this source-only integration.
checks["fixture_harness_not_production"]=not (cli/"fixture_harness.py").exists() and not (cli/"ldv_fixture_harness.py").exists()
for k,ok in checks.items():print(("PASS" if ok else "FAIL"),k)
if not all(checks.values()):raise SystemExit(1)
print(f"{len(checks)}/{len(checks)} static interface checks PASS; .NET/Win32 not executed")
