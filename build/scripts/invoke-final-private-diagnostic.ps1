#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$SlotKey,
    [Parameter(Mandatory=$true)][ValidateSet('BUILD_COMPARE','BOUNDED_RUNTIME_WITNESS','BRIDGE_WITNESS')][string]$Mode,
    [Parameter(Mandatory=$true)][string]$FramePath,
    [Parameter(Mandatory=$true)][string]$ApprovalPath,
    [Parameter(Mandatory=$true)][string]$PreparedInputsPath,
    [Parameter(Mandatory=$true)][string]$OutputDir
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
function Sha([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function Need([bool]$ok,[string]$why) { if (-not $ok) { throw $why } }
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$buildRoot=Join-Path $root 'build'
Need ($env:GITHUB_REPOSITORY -ceq 'pgextwin/private-prep' -and $env:GITHUB_REF -ceq 'refs/heads/candidate/final-296-v1' -and $env:GITHUB_RUN_ATTEMPT -ceq '1') 'PRIVATE_CONTEXT_REQUIRED'
$head=(& git -C $root rev-parse HEAD).Trim()
Need ($LASTEXITCODE -eq 0 -and $head -ceq $env:GITHUB_SHA) 'EXACT_HEAD_REQUIRED'
$f=Get-Content -LiteralPath $FramePath -Raw | ConvertFrom-Json -AsHashtable
$a=Get-Content -LiteralPath $ApprovalPath -Raw | ConvertFrom-Json -AsHashtable
$i=Get-Content -LiteralPath $PreparedInputsPath -Raw | ConvertFrom-Json -AsHashtable
Need ($f.slot_key -ceq $SlotKey -and $a.slot_key -ceq $SlotKey -and $i.slot -ceq $SlotKey -and $f.mode -ceq $Mode -and $a.mode -ceq $Mode -and $i.mode -ceq $Mode) 'SLOT_MODE_BINDING'
Need ($a.workflow_head -ceq $head -and $f.workflow.head -ceq $head -and $a.candidate_input_manifest_sha256 -ceq (Sha $FramePath) -and $i.actualFrameSha256 -ceq (Sha $FramePath) -and $i.actualApprovalSha256 -ceq (Sha $ApprovalPath) -and $a.no_formal_actions -eq $true) 'APPROVAL_BINDING'
Need ($i.sdkArchiveSha256 -ceq $f.sdk.sha256 -and $i.sdkOriginalDeleted -eq $true -and $i.effectiveRecipeSha256 -ceq $f.effective_recipe_sha256) 'SDK_OR_RECIPE_IDENTITY'
Need ($Mode -ceq 'BUILD_COMPARE') 'HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE'
Need ($SlotKey -cmatch '^[a-z][a-z0-9_]*\|(15|16|17|18|19)$') 'SLOT_KEY'
$ext,$majorText=$SlotKey.Split('|'); $major=[int]$majorText
# The existing dependency bridge must not be weakened to obtain a package receipt.
Need ($ext -cnotin @('pgfr_record','pgfr_analyze','timeseries')) 'DEPENDENCY_RUNTIME_HOLD'
$owned=(Resolve-Path -LiteralPath $i.ownedWorkRoot).Path
$pgRoot=(Resolve-Path -LiteralPath $i.sdkRoot).Path
$out=(Resolve-Path -LiteralPath $OutputDir).Path
Need ($pgRoot.StartsWith($owned+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -and $out.StartsWith($owned+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -and @(Get-ChildItem -LiteralPath $out -Force).Count -eq 0) 'OWNED_ONE_RUN_OUTPUT_REQUIRED'
$recipe=Join-Path $buildRoot "extensions/$ext/extension.json"
$extension=Split-Path -Parent $recipe
$manifest=Get-Content -LiteralPath $recipe -Raw | ConvertFrom-Json -AsHashtable
Need ($manifest.name -ceq $ext -and $manifest.license.verifyAgainstUpstream -ne $false) 'EXACT_LICENSE_REQUIRED'
$upstream=(Resolve-Path -LiteralPath $i.upstreamDir).Path
$upCommit=(& git -C $upstream rev-parse HEAD).Trim()
Need ($LASTEXITCODE -eq 0 -and $upCommit -ceq $f.extension_upstream_commit) 'UPSTREAM_COMMIT'
Need ($i.pgPort -is [long] -or $i.pgPort -is [int]) 'PGPORT_INTEGER'
Need ($i.pgPort -ge 1024 -and $i.pgPort -lt 49152) 'PGPORT_DYNAMIC_EXCLUSION'
$meta=Get-Content -LiteralPath (Join-Path $buildRoot 'metadata/postgresql.json') -Raw | ConvertFrom-Json
$pg=@($meta.postgresql|Where-Object {$_.major -eq $major})
Need ($pg.Count -eq 1 -and $pg[0].testPort -eq $i.pgPort) 'PG_SLOT_DECLARED_PORT'
$version=(& (Join-Path $pgRoot 'bin/pg_config.exe') --version)
Need ($LASTEXITCODE -eq 0 -and $version -ceq ("PostgreSQL "+$pg[0].minor)) 'SDK_ACTUAL_VERSION'
$job=Join-Path $owned 'build-compare-work'
Need (-not (Test-Path -LiteralPath $job)) 'OWNED_FRESH_BUILD_ROOT'
[void][IO.Directory]::CreateDirectory($job)
$env:PGROOT=$pgRoot; $env:PGPORT=[string]$i.pgPort
$env:GITHUB_OUTPUT=Join-Path $job 'matrix-output.txt'
# Reuse the actual existing row/constraint resolver, not synthetic matrix data.
& (Join-Path $PSScriptRoot 'resolve-matrix.ps1') -ExtensionConfigPath $recipe -PostgreSqlConfigPath (Join-Path $buildRoot 'metadata/postgresql.json')
$matrixLine=@(Get-Content -LiteralPath $env:GITHUB_OUTPUT | Where-Object {$_.StartsWith('matrix=')})
Need ($matrixLine.Count -eq 1) 'MATRIX_OUTPUT_REQUIRED'
$m=ConvertFrom-Json ($matrixLine[0].Substring(7))
$rows=@($m.include|Where-Object {$_.major -eq $major})
Need ($rows.Count -eq 1 -and $rows[0].upstreamCommit -ceq $upCommit) 'EXACT_MATRIX_ROW'
$row=$rows[0]
Need ($manifest.build.ContainsKey('toolchain') -eq $false -or $manifest.build.toolchain.kind -cin @('winflexbison-local','pg-hint-plan-local-original','http-curl-local-original')) 'HOLD_UNDECLARED_LOCAL_TOOLCHAIN_ROUTE'
. (Join-Path $PSScriptRoot 'windows-package.ps1')
$tokens=Get-PackageTokens $ext $manifest.upstream.repository $row $upstream
$relative="build/extensions/$ext"
foreach($entry in $row.licenseFiles) { $entry.repositoryPath="$relative/$($entry.repositoryPath)" }
$licenses=Invoke-PackageLicenseVerification $row $root $upstream $job
foreach($entry in $licenses.verified.licenses) { $entry.repositoryPath=$entry.repositoryPath.Substring($relative.Length+1) }
$compiled=Join-Path $job 'compiled'; [void][IO.Directory]::CreateDirectory($compiled)
$extra=@{}; $win=$null; $tar=$null
$extraPath=Join-Path $job 'explicit-adapter-env.json'
try {
    if ($manifest.build.ContainsKey('toolchain')) {
        $k=$manifest.build.toolchain.kind
        if ($k -ceq 'winflexbison-local' -or ($k -ceq 'pg-hint-plan-local-original' -and $major -ge 17)) {
            Need (-not [string]::IsNullOrWhiteSpace($i.winflexArchive)) 'HOLD_WIN_FLEX_ORIGINAL_PROVISIONING'
            . (Join-Path $PSScriptRoot 'winflex-local-original.ps1')
            $win=Initialize-WinFlexLocalOriginal -OriginalArchive $i.winflexArchive -OwnedWorkRoot $job
            foreach($kv in $win.extra.GetEnumerator()) {$extra[$kv.Key]=$kv.Value}
        } else {
            . (Join-Path $PSScriptRoot 'final-local-tar-original.ps1')
            $kind=if($k -ceq 'http-curl-local-original'){'curl'}else{'pg-core'}
            $path=if($kind -ceq 'curl'){$i.curlArchive}else{$i.pgCoreArchive}
            Need (-not [string]::IsNullOrWhiteSpace($path)) 'HOLD_REQUIRED_LOCAL_ORIGINAL_PROVISIONING'
            $pv=if($kind -ceq 'pg-core'){$pg[0].minor}else{''}
            $tar=Initialize-FinalLocalTarOriginal -OriginalArchive $path -OwnedWorkRoot $job -Kind $kind -PgVersion $pv
            foreach($kv in $tar.extra.GetEnumerator()) {$extra[$kv.Key]=$kv.Value}
        }
    }
    if ($ext -ceq 'q3c') {
        Need (-not [string]::IsNullOrWhiteSpace($i.q3cControlLock) -and $f.ContainsKey('q3c_control_lock_sha256') -and $i.q3cControlLockSha256 -ceq $f.q3c_control_lock_sha256 -and (Sha $i.q3cControlLock) -ceq $f.q3c_control_lock_sha256) 'Q3C_EXISTING_FRAME_CONTROL_LOCK_REQUIRED'
        $extra['PGEXTWIN_Q3C_CONTROL_LOCK']=$i.q3cControlLock
        $extra['PGEXTWIN_Q3C_CONTROL_LOCK_SHA256']=$i.q3cControlLockSha256
        $extra['PGEXTWIN_Q3C_FRAME_PATH']=$FramePath
        $extra['PGEXTWIN_Q3C_FRAME_SHA256']=Sha $FramePath
        $extra['PGEXTWIN_Q3C_OWNED_ROOT']=$job
    }
    $extra | ConvertTo-Json -Compress -Depth 4 | Set-Content -LiteralPath $extraPath -Encoding utf8NoBOM
    $runner=Join-Path $job 'run-adapter.py'
    @'
import importlib, json, sys
from pathlib import Path
scripts, env, path, root, *args=sys.argv[1:]
sys.path.insert(0,scripts)
p=importlib.import_module("central-package")
r=p.run_adapter_script(path,args,extension_root=root,extra_values=json.loads(Path(env).read_text(encoding="utf-8")),timeout=1800)
# Receipt-only path; never forward raw adapter logs to artifact.
sys.exit(r.returncode)
'@ | Set-Content -LiteralPath $runner -Encoding utf8NoBOM
    if ($manifest.ContainsKey('adapter')) {
        & python $runner $PSScriptRoot $extraPath (Join-Path $extension $manifest.adapter.path) $extension -PgRoot $pgRoot -UpstreamDir $upstream -BuildOutputDir $compiled -PostgreSqlMajor $major
        Need ($LASTEXITCODE -eq 0) 'CENTRAL_ADAPTER_FAILED'
    }
} finally {
    if ($null -ne $win) { try {[void](Get-WinFlexOriginalStaticReceipt $win.archive)} finally {Remove-WinFlexLocalStage $win} }
    if ($null -ne $tar) { try {[void](Get-FinalLocalTarReceipt -Archive $tar.archive -Kind $tar.kind -PgVersion $tar.pgVersion)} finally {Remove-FinalLocalTarStage $tar} }
    if (Test-Path -LiteralPath $extraPath) { Remove-Item -LiteralPath $extraPath -Force }
}
$map=Join-Path $job 'package.json'
$manifest.packaging.schemaVersion=1; $manifest.packaging.distribution=$manifest.build.distribution
$manifest.packaging|ConvertTo-Json -Depth 16|Set-Content -LiteralPath $map -Encoding utf8NoBOM
$plan=Resolve-WindowsPackage $map $extension $upstream $compiled (Join-Path $licenses.stage $relative) $licenses.verified $tokens -LicenseSourceStage $licenses.sourceStage
# Build-only install byte join into the owned temporary SDK, never a live installation.
Copy-PackageFiles $plan $pgRoot install
$stage=Join-Path $job 'stage'; $ll=Join-Path $job 'verified-license-list.json'
Write-WindowsPackageStage $plan $stage $ll
# Do not call the release/Chocolatey-provenance finalizer on an EDB diagnostic.
@{schema='pgextwin.unsigned-diagnostic-package/v1'; extension=$ext; upstreamCommit=$upCommit;
  postgresql=@{major=$major;version=$pg[0].minor;distribution='EDB binaries';archiveSha256=$i.sdkArchiveSha256};
  candidateHead=$head;formalBindingCount=0;runtimeExecuted=$false} | ConvertTo-Json -Depth 6 |
  Set-Content -LiteralPath (Join-Path $stage 'PACKAGE-INFO.json') -Encoding utf8NoBOM
$zip=Join-Path $job 'unsigned-inner.zip'
$zipper=Join-Path $job 'zip-stage.py'
@'
from pathlib import Path
import sys,zipfile,hashlib
root=Path(sys.argv[1]); out=Path(sys.argv[2])
files=sorted(p for p in root.rglob("*") if p.is_file())
assert files and all(not p.is_symlink() and p.resolve().is_relative_to(root.resolve()) for p in files)
assert not out.exists()
with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(root).as_posix())
with zipfile.ZipFile(out) as z:assert z.testzip() is None and len(z.namelist())==len(files)
'@ | Set-Content -LiteralPath $zipper -Encoding utf8NoBOM
& python $zipper $stage $zip
Need ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $zip)) 'UNSIGNED_DIAGNOSTIC_ZIP_FAILED'
if ($ext -ceq 'q3c') {
    & python (Join-Path $PSScriptRoot 'q3c-source-byte-join.py') post-finalize --root $buildRoot --manifest (Join-Path $extension 'corresponding-source.json') --control-lock $i.q3cControlLock --control-lock-sha $i.q3cControlLockSha256 --private-frame $FramePath --private-frame-sha $i.actualFrameSha256 --upstream $upstream --owned-work $job --generated-dir (Join-Path $job 'q3c-generated') --checkpoint (Join-Path $job 'q3c-checkpoint.json') --source-zip (Join-Path $compiled 'q3c-2.0.6-corresponding-source.zip') --final-zip $zip --built-dll (Join-Path $compiled 'q3c.dll') --pg-root $pgRoot
    Need ($LASTEXITCODE -eq 0) 'Q3C_SAME_BUILD_SOURCE_JOIN_FAILED'
}
$shape=@{schema='pgextwin.final-private-build-readback/v1';repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;commit=$head;run=$env:GITHUB_RUN_ID;attempt=1;slot=$SlotKey;mode=$Mode;scope=$f.scope;formalBindingCount=0;
 stage=@{candidateInputManifestSha256=$i.actualFrameSha256;preflight=@{approvalRecordSha256=$i.actualApprovalSha256};effectiveRecipeSha256=$i.effectiveRecipeSha256;sdkSha256=$i.sdkArchiveSha256;packageSha256=(Sha $zip);packageBytes=(Get-Item -LiteralPath $zip).Length};
 result=@{status='BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY';runtimeExecuted=$false;buildExit=0;cleanupSafe=$true;normalServerStopOrNotStarted=$true};
 driverWorkspaceRemoved=$false;workspaceRemoved=$false;taskRemoved=$true;egressRulesRemoved=$true;runtimeTaskCreated=$false;runtimeEgressRulesCreated=$false}
if ($Mode -ceq 'BUILD_COMPARE' -and $SlotKey -cin @('pg_tle|17','rum|16','pg_tle|19','rum|19','pg_tle|15')) {
    # This is the bounded actual adapter report, not a raw compiler log.
    $report=Join-Path $compiled 'final-ten-recipe-readback.json'
    Need ((Test-Path -LiteralPath $report -PathType Leaf) -and (Get-Item -LiteralPath $report).Length -le 1048576) 'ACTUAL_FIXED_SLOT_RECIPE_REPORT_REQUIRED'
    $shape.actualAdapterRecipeReport=Get-Content -LiteralPath $report -Raw | ConvertFrom-Json -AsHashtable
    $shape.actualAdapterRecipeReportSha256=Sha $report
}
[IO.File]::Copy($zip,(Join-Path $out 'unsigned-inner.zip'),$false)
Remove-Item -LiteralPath $job -Recurse -Force
Need (-not (Test-Path -LiteralPath $job)) 'BUILD_WORKSPACE_CLEANUP_FAILED'
$shape.driverWorkspaceRemoved=$true
$shape|ConvertTo-Json -Depth 30|Set-Content -LiteralPath (Join-Path $out 'readback.json') -Encoding utf8NoBOM
