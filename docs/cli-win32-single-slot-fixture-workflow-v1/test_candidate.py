"""Offline structural checks; does not run PowerShell, Actions, Windows or .NET."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile
import xml.etree.ElementTree as ET
import yaml

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def balanced_powershell(text):
    # Delimiter sanity only, not an AST/parser/runtime.
    stack = []
    opens = {"(":")", "[":"]", "{":"}"}
    quote = None
    i = 0
    while i < len(text):
        c = text[i]
        if quote:
            if c == quote:
                if i + 1 < len(text) and text[i+1] == quote:
                    i += 2
                    continue
                quote = None
        elif c == "#":
            end = text.find("\n", i)
            if end < 0:
                break
            i = end
        elif c in ("'", '"'):
            quote = c
        elif c in opens:
            stack.append(opens[c])
        elif c in opens.values():
            if not stack or stack.pop() != c:
                return False
        i += 1
    return not stack and quote is None

def check_candidate(wf, ps, manifest, source, integration=None, old_workflow=None):
    checks = {}
    def check(name, value):
        if name in checks:
            raise AssertionError("duplicate check")
        checks[name] = bool(value)
    data = yaml.load(wf, Loader=yaml.BaseLoader)
    job = data["jobs"]["fixture"]
    steps = job["steps"]
    uses = [s["uses"] for s in steps if "uses" in s]
    expected_uses = [
        "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        "actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73",
        "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9",
    ]
    check("only_manual_dispatch", list(data["on"]) == ["workflow_dispatch"])
    check("single_full_commit_input", list(data["on"]["workflow_dispatch"]["inputs"]) == ["expected_commit"] and
        data["on"]["workflow_dispatch"]["inputs"]["expected_commit"]["type"] == "string" and
        data["on"]["workflow_dispatch"]["inputs"]["expected_commit"]["required"] == "true")
    check("one_windows_job_no_matrix", list(data["jobs"]) == ["fixture"] and job["runs-on"] == "windows-2022" and "strategy" not in job)
    check("read_only_token_no_oidc", data["permissions"] == {"contents":"read"} and "permissions" not in job and "secrets." not in wf)
    check("private_repository_identity_guard", all(s in job["if"] for s in [
        "github.event.repository.private", "pgextwin/catalog-clean-candidate", "1512723737",
        "github.run_attempt == 1", "github.sha == inputs.expected_commit", "github.event_name == 'workflow_dispatch'"]))
    check("no_concurrency_cancel", data["concurrency"]["cancel-in-progress"] == "false")
    check("fixed_actions_no_signing", uses == expected_uses and all(re.search(r"@[0-9a-f]{40}$", u) for u in uses))
    check("checkout_fixed_event_commit_no_credentials", steps[1]["with"] == {
        "ref":"${{ github.sha }}", "fetch-depth":"1", "persist-credentials":"false", "submodules":"false", "lfs":"false"})
    check("exact_sdk_no_cache", steps[2]["with"] == {"dotnet-version":"11.0.100", "cache":"false"})
    check("single_receipt_only_artifact", len([s for s in steps if s.get("uses", "").startswith("actions/upload-artifact@")]) == 1 and
        steps[-1]["with"]["path"] == "${{ runner.temp }}/pgextwin-cli-fixture-receipt.json" and steps[-1]["if"] == "${{ always() }}" and
        steps[-1]["with"]["retention-days"] == "7")
    check("receipt_initialized_before_setup", "status='not_started'" in steps[0]["run"] and "expected_commit" not in steps[0]["run"])
    check("runner_script_fixed", steps[3]["run"] == "./tools/cli-fixture/run-cli-contract-fixtures.ps1")
    check("full_sha_rechecked", "^[0-9a-f]{40}$" in ps and "$checkedOut -cne $env:EXPECTED_COMMIT" in ps)
    check("source_only_commit_archive", '"--output=$archive" $checkedOut -- global.json dotnet' in ps and "Test-FixtureSource $source0 $manifest" in ps and "Test-FixtureSource $source1 $manifest" in ps)
    check("separate_modes_and_scratch", "(Invoke-ContractMode 'false' $source0 $home0 $dotnet)" in ps and
        "(Invoke-ContractMode 'true' $source1 $home1 $dotnet)" in ps and "Expand-Archive -LiteralPath $archive -DestinationPath $source0" in ps and
        "Expand-Archive -LiteralPath $archive -DestinationPath $source1" in ps)
    check("public_build_dependency_only", "'--source','https://api.nuget.org/v3/index.json'" in ps and
        "<packageSources><clear/><add key=" in ps and "Sigstore/1.1.1" in ps and "Get-ResolvedPackages" in ps and "transitiveVersionsPreLocked = $false" in ps)
    check("build_no_restore_and_no_authorities", "'--no-restore'" in ps and all(p in ps for p in [
        "-p:InstallApprovalWorkflow=", "-p:InstallBuildWorkflow=", "-p:InstallSequenceFloor=", "-p:OfflineTrustRootPath=", "-p:OfflineTrustRootSha256="]))
    check("no_argument_test_entry", "Invoke-Isolated -Program $exe -Argv @()" in ps and
        "PgExtWin.Contract.Tests/bin/Release/net11.0/PgExtWin.Contract.Tests.exe" in ps and
        "PASS: ([1-9][0-9]*) CLI v1 contract checks" in ps)
    check("isolated_process_environment", "$start.Environment.Clear()" in ps and
        "NUGET_PACKAGES" in ps and "DOTNET_CLI_HOME" in ps and "$start.UseShellExecute = $false" in ps)
    check("temporary_program_firewall_block", "New-NetFirewallRule -Name $name" in ps and "-Direction Outbound -Action Block -Program $program" in ps and
        "Get-NetFirewallRule -Name $name -PolicyStore ActiveStore" in ps and
        ps.index("$row.temporaryFirewallBlocked = $true") < ps.index("Invoke-Isolated -Program $exe") and
        "Remove-NetFirewallRule -Name $name" in ps and "Set-NetFirewallProfile" not in ps)
    check("result_not_raw_logs", "Diagnostic-Codes" in ps and "$receipt | ConvertTo-Json" in ps and
        "Write-Host" not in ps and "Write-Output $test" not in ps and "Write-Output $build" not in ps and
        "formalBindingCount = 0" in ps and "realProductionFeedVerified = $false" in ps)
    check("bounded_children_and_cleanup", "$process.Kill($true)" in ps and "Remove-Item -LiteralPath $scratch -Recurse -Force" in ps and
        "$receipt.status = if ($ok) { 'pass' } else { 'fail' }" in ps)
    check("powershell_delimiters_only", balanced_powershell(ps))
    check("manifest_scope", manifest["fixtureOnly"] is True and manifest["productionRun"] is False and
        manifest["realSignature"] is False and manifest["realPgApply"] is False and
        manifest["sdkVersion"] == "11.0.100" and manifest["fixtureModes"] == [False,True] and
        manifest["transitiveLockRecorded"] is False)
    pins = manifest["reviewedSeedPostimages"]
    actual = ["global.json"] + sorted(p.relative_to(source).as_posix() for p in (source/"dotnet").rglob("*") if p.is_file())
    matches = sum((source/p).is_file() and digest((source/p).read_bytes()) == h for p,h in pins.items())
    check("exact_integrated_seed_source_paths", len(pins) == 32 and set(actual) == set(pins))
    check("exact_integrated_seed_source_hashes", matches == len(pins))
    overrides = manifest["privateCleanRecordedOverrides"]
    check("clean_preimage_distinction", set(overrides) == {
        "dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj",
        "dotnet/tests/PgExtWin.Contract.Tests/InstallCandidateTests.cs"} and
        all(overrides[p] != pins[p] and re.fullmatch("[0-9a-f]{64}", overrides[p]) for p in overrides))
    check("sdk_from_both_actual_global_json", all(json.loads((source/p).read_bytes())["sdk"] == {
        "version":"11.0.100","rollForward":"disable"} for p in ["global.json","dotnet/global.json"]))
    packages = [(n.attrib.get("Include"),n.attrib.get("Version")) for p in (source/"dotnet").rglob("*.csproj")
        for n in ET.parse(p).iter("PackageReference")]
    check("existing_direct_package_and_no_lock", packages == [("Sigstore","1.1.1")] and not list((source/"dotnet").rglob("packages.lock.json")))
    entry = (source/"dotnet/tests/PgExtWin.Contract.Tests/Program.cs").read_text()
    contract = (source/"dotnet/tests/PgExtWin.Contract.Tests/CliV1ContractTests.cs").read_text()
    check("actual_fixture_entrypoints", all(s in entry for s in ["await CliV1ContractTests.RunAsync(Check)",
        "WindowsProtectedApplyCandidateTests.Run(Check)", "WindowsApplyJournalFixture.Run(Check)",
        "#if PGEXTWIN_INSTALL_PLAN", "await InstallCandidateTests.RunAsync(Check)"]) and
        "FixtureListDownloadVerifyCandidateTests.RunAsync(check" in contract)
    check("no_production_connection_in_workflow_candidate", all(s not in wf+ps for s in [
        "https://pgextwin.github.io/", "gh release", "actions/attest@", "id-token: write",
        "workflow_run:", "pull_request:", "Get-Secret", "Enable-NetFirewall"]))
    if integration is not None:
        latest = {}
        for step in integration["integration"]["applyOrder"]:
            for row in step["rows"]:
                if row["path"].startswith("dotnet/"):
                    latest[row["path"]] = row["after"]
        check("all_integrated_changed_dotnet_postimages", len(latest) > 0 and all(pins.get(p) == h for p,h in latest.items()))
    if old_workflow is not None:
        check("existing_action_pins_reused", all(u in old_workflow for u in expected_uses))
    # Real git archive of the fixed local base, in memory; scope/argv test
    # only, not a claim that unapplied private source already exists.
    zraw = subprocess.run(["git","-C",str(source),"archive","--format=zip","HEAD","--","global.json","dotnet"],
        check=True, capture_output=True).stdout
    with zipfile.ZipFile(io.BytesIO(zraw)) as z:
        names = [x for x in z.namelist() if not x.endswith("/")]
        check("git_archive_exact_source_scope", z.testzip() is None and "global.json" in names and
            all(n == "global.json" or n.startswith("dotnet/") for n in names))
    return {"passed":sum(checks.values()),"total":len(checks),"checks":checks,"sourcePinsMatched":matches,
        "sourcePinsExpected":len(pins),"actualCleanReadback":False,"powershellExecuted":False,
        "windowsExecuted":False,"dotnetExecuted":False,"dispatchExecuted":False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="isolated exact #1452 reviewed seed postimage")
    parser.add_argument("--integration", type=Path)
    parser.add_argument("--old-workflow", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent/"candidate"
    result = check_candidate((root/".github/workflows/cli-contract-fixtures.yml").read_text(),
        (root/"tools/cli-fixture/run-cli-contract-fixtures.ps1").read_text(),
        json.loads((root/"tools/cli-fixture/source-pins.json").read_bytes()), args.source,
        json.loads(args.integration.read_bytes()) if args.integration else None,
        args.old_workflow.read_text() if args.old_workflow else None)
    print(json.dumps(result,indent=2))
    if result["passed"] != result["total"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
