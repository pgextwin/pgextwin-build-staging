#!/usr/bin/env python3
"""Offline source scope checks only: no C#, Win32, or PostgreSQL executed."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"dotnet/tests/PgExtWin.Contract.Tests"
s=(p/"WindowsApplyJournalFixture.cs").read_text()
runner=(p/"Program.cs").read_text()
install=(root/"dotnet/src/PgExtWin.Cli/InstallCommand.cs").read_text()
native=(root/"dotnet/src/PgExtWin.Cli/WindowsProtectedApplyCandidate.cs").read_text()
checks={
 "only_opt_in_test_code": s.startswith("#if PGEXTWIN_INSTALL_PLAN") and "#if PGEXTWIN_INSTALL_PLAN\nif (args is [\"--native-apply-journal-fixture-child\"" in runner,
 "no_production_activation": "WindowsApplyJournalFixture" not in install and "if(request.Apply)" in install and "install_apply_not_available" in install,
 "isolated_temp_root_marker": "Directory.CreateTempSubdirectory(Prefix)" in s and "Path.GetTempPath()" in s and "Guid.TryParseExact" in s and "Fixture marker mismatch" in s,
 "independent_journal_hash": "StrictJson.Sha256(b)!=sha" in s and "Journal scope mismatch" in s,
 "durable_journal_before_rename": s.index("native.CreateFixtureStaged(state,JournalName,journal,sha)") < s.index("private static void Commit") and "RandomAccess.FlushToDisk(h)" in native,
 "same_native_primitives": "native.CreateFixtureStaged" in s and "native.RenameHeld" in s and "Capture(h)==stamp" in s,
 "fixed_new_and_replace_and_ledger": "/extension" in s and "vector.control" in s and "vector--1.2.3.sql" in s and "OWNERS.json" in s,
 "all_rows_preflight": s.index("private static OpenRow[] Scan") < s.index("private static void Commit") and "Non-prefix journal state" in s and "Unrecognized fixture bytes/identity/ACL" in s,
 "ledger_last_distinction": "j.Payload.Append(j.Ledger)" in s and "rows[^1].Phase==2" in s and "if(committed && !explicitFixtureReverse) return true" in s,
 "reverse_held_id_rollback": "foreach(var row in rows.Reverse())" in s and "native.RenameHeld(row.Target!,row.Parent,row.Entry.Stage)" in s and "native.RenameHeld(row.Backup!,row.Parent,row.Entry.Target)" in s,
 "five_abrupt_process_points": "Environment.Exit(InterruptedExit)" in s and "point<=5" in s and "WaitForExit(60000)" in s and "child.ExitCode==InterruptedExit" in s,
 "readback_and_negative": "Verify(interrupted)" in s and "unrecognized staged bytes rejected" in s and "independent journal hash mismatch" in s,
 "windows_skip_explicit": "OperatingSystem.IsWindows()" in s and "SKIP: native Windows" in s,
 "no_real_postgresql_execution": all(x not in s for x in ["pg_ctl","CREATE EXTENSION","psql.exe","postgres.exe","InstallTrust.VerifyAsync","--apply"]),
}
for key,value in checks.items(): print(("PASS" if value else "FAIL"),key)
if not all(checks.values()): raise SystemExit(1)
print(f"{len(checks)}/{len(checks)} offline source scope checks PASS; no C# or Win32 executed")
