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
# A failed actual Run previously lost the entire child error behind a generic
# nonzero result. Emit only fixed phase/code/exception category and a line
# number on failure; do not emit the raw error, path, source or command.
$driverPhase='PRIVATE_CONTEXT'
try {
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$buildRoot=Join-Path $root 'build'
Need ($env:GITHUB_REPOSITORY -ceq 'pgextwin/private-prep' -and $env:GITHUB_REF -ceq 'refs/heads/candidate/final-296-v1' -and $env:GITHUB_RUN_ATTEMPT -ceq '1') 'PRIVATE_CONTEXT_REQUIRED'
$head=(& git -C $root rev-parse HEAD).Trim()
Need ($LASTEXITCODE -eq 0 -and $head -ceq $env:GITHUB_SHA) 'EXACT_HEAD_REQUIRED'
$driverPhase='FRAME_AND_APPROVAL'
$f=Get-Content -LiteralPath $FramePath -Raw | ConvertFrom-Json -AsHashtable
$a=Get-Content -LiteralPath $ApprovalPath -Raw | ConvertFrom-Json -AsHashtable
$i=Get-Content -LiteralPath $PreparedInputsPath -Raw | ConvertFrom-Json -AsHashtable
Need ($f.slot_key -ceq $SlotKey -and $a.slot_key -ceq $SlotKey -and $i.slot -ceq $SlotKey -and $f.mode -ceq $Mode -and $a.mode -ceq $Mode -and $i.mode -ceq $Mode) 'SLOT_MODE_BINDING'
Need ($a.workflow_head -ceq $head -and $f.workflow.head -ceq $head -and $a.candidate_input_manifest_sha256 -ceq (Sha $FramePath) -and $i.actualFrameSha256 -ceq (Sha $FramePath) -and $i.actualApprovalSha256 -ceq (Sha $ApprovalPath) -and $a.no_formal_actions -eq $true) 'APPROVAL_BINDING'
Need ($i.sdkArchiveSha256 -ceq $f.sdk.sha256 -and $i.sdkOriginalDeleted -eq $true -and $i.effectiveRecipeSha256 -ceq $f.effective_recipe_sha256) 'SDK_OR_RECIPE_IDENTITY'
# The wrapper observed the current Run's guard after its bound PGPORT receipt
# and exact genuine SDK capsule checks. Do not recreate an epoch from a
# historical receipt or approval time here. The whole SDK byte check above
# remains a different observation from the preflight capsule.
$producerPreflight=@{approvalRecordSha256=$i.actualApprovalSha256}
if ($Mode -ceq 'BUILD_COMPARE') {
    $guard=$i.actualGuardObservedEpoch
    $capsule=$i.actualSdkPreflight
    Need ((($guard -is [int]) -or ($guard -is [long])) -and $guard -gt 0 -and $capsule -is [string] -and $capsule -ceq $i.semanticInputs.sdk_preflight) 'ACTUAL_BUILD_PREFLIGHT_BINDING'
    $expectedCapsule=('v1:{0}:{1}:{2}:{3}:{4}' -f $f.scope,$head,$a.recorded_epoch,$i.actualApprovalSha256,$i.sdkArchiveSha256)
    Need ($capsule -ceq $expectedCapsule) 'ACTUAL_BUILD_PREFLIGHT_CAPSULE'
    $producerPreflight.issuedEpoch=$a.recorded_epoch
    $producerPreflight.guardObservedEpoch=$guard
    $producerPreflight.sdkPreflight=$capsule
}
Need ($SlotKey -cmatch '^[a-z][a-z0-9_]*\|(15|16|17|18|19)$') 'SLOT_KEY'
$ext,$majorText=$SlotKey.Split('|'); $major=[int]$majorText
$analyzeMaterialization=($SlotKey -cin @('pgfr_analyze|15','pgfr_analyze|16','pgfr_analyze|17','pgfr_analyze|18') -and $Mode -ceq 'BRIDGE_WITNESS')
$timeseriesMaterialization=($SlotKey -cin @('timeseries|15','timeseries|16','timeseries|17','timeseries|18') -and $Mode -ceq 'BRIDGE_WITNESS')
Need ($Mode -ceq 'BUILD_COMPARE' -or $analyzeMaterialization -or $timeseriesMaterialization) 'HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE'
# Runtime execution itself remains outside this driver. Exact analyze BRIDGE_WITNESS
# calls only materialize their own SQL package here; other than those, the owner-approved
# fixed record15/16/17/18 BUILD_COMPARE exceptions require a real same-major newly produced cron ZIP,
# staged exact provider and SDK maps from the same owned Run, not an old ZIP
# or a runtime-certification claim.
if ($analyzeMaterialization) {
    $b=$i.actualAnalyzeBridgeBuildInputs
    $selectedCount=@{15=14;16=14;17=15;18=16}[$major]
    Need ($null -ne $b -and $f.provider_inputs.Count -eq 2 -and $f.provider_inputs[0].provider_slot_key -ceq ("pg_cron|"+$majorText) -and $f.provider_inputs[1].provider_slot_key -ceq ("pgfr_record|"+$majorText) -and
      $a.allow_pinned_provider_artifact_get -eq $true -and $a.allow_pinned_record_artifact_get -eq $true -and $a.allow_pinned_source_get -eq $true -and
      $a.provider_input_sha256 -ceq $f.actual_provider_descriptor_sha256 -and $a.record_output_descriptor_sha256 -ceq $f.actual_record_output_descriptor_sha256 -and
      $b.provider.status -ceq 'ACTUAL_PINNED_PROVIDER_INPUT_BYTES' -and $b.provider.actualProviderOuterSha256 -ceq $f.provider_inputs[0].provider_outer_sha256 -and $b.provider.actualProviderInnerSha256 -ceq $f.provider_inputs[0].actual_final_inner_sha256 -and $b.provider.innerOwnedOriginalDeleted -eq $true -and
      $b.record.status -ceq 'ACTUAL_PINNED_RECORD_INPUT_BYTES' -and $b.record.actualOuterSha256 -ceq $f.actual_record_output.producer_outer_sha256 -and $b.record.actualInnerSha256 -ceq $f.actual_record_output.actual_inner_sha256 -and $b.record.outerInMemoryOnly -eq $true -and
      $b.providerInstalledMembers.Count -eq 10 -and $b.recordInstalledMembers.Count -eq 2 -and $b.selectedSdkMembers.Count -eq $selectedCount -and $f.sdk.selected_member_count -eq $selectedCount -and $f.actual_final_package -eq $null) 'DEPENDENCY_RUNTIME_HOLD'
} elseif ($timeseriesMaterialization) {
    $b=$i.actualTimeseriesBridgeBuildInputs
    Need ($null -ne $b -and $f.actual_final_package -eq $null -and $f.provider_inputs.Count -eq 2 -and $f.provider_inputs[0].provider_slot_key -ceq ("pg_cron|"+$majorText) -and $f.provider_inputs[1].provider_slot_key -ceq ("pg_partman|"+$majorText) -and
      $a.allow_pinned_timeseries_provider_artifact_get -eq $true -and $a.timeseries_provider_grants.Count -eq 2 -and $f.timeseries_provider_descriptor_sha256.Count -eq 2 -and
      $b.providers.Count -eq 2 -and $b.cronInstalledMembers.Count -eq 10 -and $b.partmanInstalledMembers.Count -eq 104) 'DEPENDENCY_RUNTIME_HOLD'
    for ($idx=0;$idx -lt 2;$idx++) {
        $p=$b.providers[$idx]
        Need ($p.status -ceq 'ACTUAL_PINNED_TIMESERIES_PROVIDER_BYTES' -and $p.providerSlot -ceq $f.provider_inputs[$idx].provider_slot_key -and
            $p.actualOuterSha256 -ceq $f.provider_inputs[$idx].provider_outer_sha256 -and $p.actualInnerSha256 -ceq $f.provider_inputs[$idx].actual_final_inner_sha256 -and $p.descriptorSha256 -ceq $f.timeseries_provider_descriptor_sha256[$idx] -and
            $a.timeseries_provider_grants[$idx].provider_descriptor_sha256 -ceq $p.descriptorSha256 -and $p.outerInMemoryOnly -eq $true -and $p.providerRuntimeCertified -eq $false) 'DEPENDENCY_RUNTIME_HOLD'
    }
} elseif ($ext -cin @('pgfr_record','pgfr_analyze','timeseries')) {
    $bridge=$i.actualRecordBridgeBuildInputs
    $selectedCount=@{15=14;16=14;17=15;18=16}[$major]
    Need ($SlotKey -cin @('pgfr_record|15','pgfr_record|16','pgfr_record|17','pgfr_record|18') -and $Mode -ceq 'BUILD_COMPARE' -and $null -ne $bridge -and
          $f.provider_inputs.Count -eq 1 -and $f.provider_inputs[0].provider_slot_key -ceq ("pg_cron|"+$majorText) -and
          $a.allow_pinned_provider_artifact_get -eq $true -and $a.provider_input_sha256 -ceq $f.actual_provider_descriptor_sha256 -and
          $bridge.providerDescriptorSha256 -ceq $f.actual_provider_descriptor_sha256 -and
          $bridge.provider.status -ceq 'ACTUAL_PINNED_PROVIDER_INPUT_BYTES' -and
          $bridge.provider.actualProviderOuterSha256 -ceq $f.provider_inputs[0].provider_outer_sha256 -and
          $bridge.provider.actualProviderInnerSha256 -ceq $f.provider_inputs[0].actual_final_inner_sha256 -and
          $bridge.provider.innerOwnedOriginalDeleted -eq $true -and $bridge.provider.providerRuntimeCertified -eq $false -and
          $bridge.providerInstalledMembers.Count -eq 10 -and $bridge.selectedSdkMembers.Count -eq $selectedCount -and $f.sdk.selected_member_count -eq $selectedCount) 'DEPENDENCY_RUNTIME_HOLD'
}
$driverPhase='OWNED_INPUTS'
$owned=(Resolve-Path -LiteralPath $i.ownedWorkRoot).Path
$pgRoot=(Resolve-Path -LiteralPath $i.sdkRoot).Path
$out=(Resolve-Path -LiteralPath $OutputDir).Path
Need ($pgRoot.StartsWith($owned+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -and $out.StartsWith($owned+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -and @(Get-ChildItem -LiteralPath $out -Force).Count -eq 0) 'OWNED_ONE_RUN_OUTPUT_REQUIRED'
# Only the fixed PG15 pgsentinel slot uses the separately selected old v1 recipe.
# Other pgsentinel majors and every other extension remain on their current path.
$relative=if ($SlotKey -ceq 'pgsentinel|15' -and $Mode -ceq 'BUILD_COMPARE') { 'build/variants/pgsentinel-pg15' } else { "build/extensions/$ext" }
$recipe=Join-Path $root "$relative/extension.json"
$extension=Split-Path -Parent $recipe
$manifest=Get-Content -LiteralPath $recipe -Raw | ConvertFrom-Json -AsHashtable
Need ($manifest.name -ceq $ext -and $manifest.license.verifyAgainstUpstream -ne $false) 'EXACT_LICENSE_REQUIRED'
if ($analyzeMaterialization -or $timeseriesMaterialization) { Need ($manifest.build.distribution -ceq 'sql-only' -and -not $manifest.build.ContainsKey('toolchain')) 'DEPENDENCY_RUNTIME_HOLD' }
$upstream=(Resolve-Path -LiteralPath $i.upstreamDir).Path
$upCommit=(& git -C $upstream rev-parse HEAD).Trim()
Need ($LASTEXITCODE -eq 0 -and $upCommit -ceq $f.extension_upstream_commit) 'UPSTREAM_COMMIT'
Need ($i.pgPort -is [long] -or $i.pgPort -is [int]) 'PGPORT_INTEGER'
Need ($i.pgPort -ge 1024 -and $i.pgPort -lt 49152) 'PGPORT_DYNAMIC_EXCLUSION'
$meta=Get-Content -LiteralPath (Join-Path $buildRoot 'metadata/postgresql.json') -Raw | ConvertFrom-Json
$pg=@($meta.postgresql|Where-Object {$_.major -eq $major})
Need ($pg.Count -eq 1 -and $pg[0].testPort -eq $i.pgPort) 'PG_SLOT_DECLARED_PORT'
$driverPhase='EXACT_SDK_VERSION'
$version=(& (Join-Path $pgRoot 'bin/pg_config.exe') --version)
Need ($LASTEXITCODE -eq 0 -and $version -ceq ("PostgreSQL "+$pg[0].minor)) 'SDK_ACTUAL_VERSION'
$job=Join-Path $owned 'build-compare-work'
Need (-not (Test-Path -LiteralPath $job)) 'OWNED_FRESH_BUILD_ROOT'
[void][IO.Directory]::CreateDirectory($job)
$env:PGROOT=$pgRoot; $env:PGPORT=[string]$i.pgPort
$driverPhase='MATRIX_RESOLUTION'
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
$driverPhase='LICENSE_BYTES'
. (Join-Path $PSScriptRoot 'windows-package.ps1')
$tokens=Get-PackageTokens $ext $manifest.upstream.repository $row $upstream
foreach($entry in $row.licenseFiles) { $entry.repositoryPath="$relative/$($entry.repositoryPath)" }
$licenses=Invoke-PackageLicenseVerification $row $root $upstream $job
foreach($entry in $licenses.verified.licenses) { $entry.repositoryPath=$entry.repositoryPath.Substring($relative.Length+1) }
$compiled=Join-Path $job 'compiled'; [void][IO.Directory]::CreateDirectory($compiled)
$extra=@{}; $win=$null; $tar=$null
$extraPath=Join-Path $job 'explicit-adapter-env.json'
try {
    $driverPhase='LOCAL_TOOLCHAIN'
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
    if ($SlotKey -ceq 'pllua|16') {
        # Only the explicitly authorized same-Run original, no private fallback.
        $g=$a.pllua_lua_pin; $x=$i.actualPlluaLuaOriginal
        Need ($Mode -ceq 'BUILD_COMPARE' -and $a.ContainsKey('allow_pinned_pllua_lua_get') -and $a.allow_pinned_pllua_lua_get -eq $true -and $null -ne $g -and $null -ne $x) 'EXACT_PLLUA_LOCAL_LUA_REQUIRED'
        $luaPath=(Join-Path $owned 'lua-5.4.9.tar.gz')
        Need ($x.path -ceq $luaPath -and $g.url -ceq 'https://www.lua.org/ftp/lua-5.4.9.tar.gz' -and $g.bytes -eq 373429 -and $g.sha256 -ceq '2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6' -and
          $x.download.origin -ceq $g.url -and $x.download.bytes -eq $g.bytes -and $x.download.sha256 -ceq $g.sha256 -and
          (Get-Item -LiteralPath $luaPath).Length -eq $g.bytes -and (Sha $luaPath) -ceq $g.sha256) 'EXACT_PLLUA_LOCAL_LUA_REQUIRED'
        $extra['PGEXTWIN_PLLUA_LUA_ARCHIVE']=$luaPath
    }
    if ($ext -ceq 'plpgsql_check') {
        # This private build may not fall back to the existing ordinary
        # adapter's online pip install; a genuine per-slot wheel grant and
        # actual exact owned files are required before the adapter starts.
        Need ($Mode -ceq 'BUILD_COMPARE' -and $a.ContainsKey('allow_pinned_plpgsql_tool_wheels_get') -and $a.allow_pinned_plpgsql_tool_wheels_get -eq $true -and $a.plpgsql_tool_wheels.Count -eq 2 -and $null -ne $i.actualPlpgsqlCheckToolWheels) 'EXACT_PLPGSQL_CHECK_LOCAL_WHEELS_REQUIRED'
        $wheelDir=(Resolve-Path -LiteralPath $i.actualPlpgsqlCheckToolWheels.ownedRoot).Path
        Need ($wheelDir -ceq (Join-Path $owned 'plpgsql-tool-wheels') -and $i.actualPlpgsqlCheckToolWheels.records.Count -eq 2) 'EXACT_PLPGSQL_CHECK_LOCAL_WHEELS_REQUIRED'
        $wheelNames=@('meson-1.8.3-py3-none-any.whl','ninja-1.11.1.4-py3-none-win_amd64.whl')
        for ($j=0;$j -lt 2;$j++) {
            $g=$a.plpgsql_tool_wheels[$j];$download=$i.actualPlpgsqlCheckToolWheels.records[$j]
            $wheelPath=Join-Path $wheelDir $wheelNames[$j]
            Need ($g.filename -ceq $wheelNames[$j] -and $download.filename -ceq $g.filename -and $download.download.origin -ceq $g.url -and $download.download.sha256 -ceq $g.sha256 -and $download.download.bytes -eq $g.bytes -and
                (Get-Item -LiteralPath $wheelPath).Length -eq $g.bytes -and (Sha $wheelPath) -ceq $g.sha256) 'EXACT_PLPGSQL_CHECK_LOCAL_WHEELS_REQUIRED'
        }
        $extra['PGEXTWIN_PLPGSQL_CHECK_WHEEL_ROOT']=$wheelDir
    }
    if ($ext -cin @('orafce','pg_stat_monitor')) {
        # #817 slot grant + exact two local wheel receipts before adapter.
        # No global PyPI tool install or network dependency resolution.
        $x=$i.actualNotice61ExternalInputs
        Need ($Mode -ceq 'BUILD_COMPARE' -and $a.ContainsKey('allow_pinned_meson_ninja_get') -and $a.allow_pinned_meson_ninja_get -eq $true -and $a.meson_ninja_pins.Count -eq 2 -and $null -ne $x -and $x.kind -ceq 'meson-ninja-pypi-wheels') 'EXACT_NOTICE61_LOCAL_WHEELS_REQUIRED'
        $wheelDir=(Resolve-Path -LiteralPath $x.ownedRoot).Path
        Need ($wheelDir -ceq (Join-Path $owned 'notice61-tool-wheels') -and $x.records.Count -eq 2) 'EXACT_NOTICE61_LOCAL_WHEELS_REQUIRED'
        $wheelNames=@('meson-1.8.3-py3-none-any.whl','ninja-1.11.1.4-py3-none-win_amd64.whl')
        $wheelSizes=@(1014616,296461)
        $wheelShas=@('ef02b806ce0c5b6becd5bb5dc9fa67662320b29b337e7ace73e4354500590233','4617b3c12ff64b611a7d93fd9e378275512bb36eff8babff7c83f5116b4f8d66')
        for ($j=0;$j -lt 2;$j++) {
            $g=$a.meson_ninja_pins[$j];$download=$x.records[$j]
            $wheelPath=Join-Path $wheelDir $wheelNames[$j]
            Need ($g.filename -ceq $wheelNames[$j] -and $g.bytes -eq $wheelSizes[$j] -and $g.sha256 -ceq $wheelShas[$j] -and
                $download.filename -ceq $g.filename -and $download.download.origin -ceq $g.url -and $download.download.sha256 -ceq $g.sha256 -and $download.download.bytes -eq $g.bytes -and
                (Get-Item -LiteralPath $wheelPath).Length -eq $g.bytes -and (Sha $wheelPath) -ceq $g.sha256) 'EXACT_NOTICE61_LOCAL_WHEELS_REQUIRED'
        }
        $extra['PGEXTWIN_NOTICE61_WHEEL_ROOT']=$wheelDir
    }
    if ($ext -ceq 'h3') {
        $x=$i.actualNotice61ExternalInputs;$pin=$a.h3_core_pin
        Need ($Mode -ceq 'BUILD_COMPARE' -and $a.ContainsKey('allow_pinned_h3_core_fetch_get') -and $a.allow_pinned_h3_core_fetch_get -eq $true -and $null -ne $x -and $x.kind -ceq 'h3-core-cmake-fetchcontent' -and
            $pin.repository -ceq 'uber/h3' -and $pin.version -ceq '4.2.0' -and $pin.sha256 -ceq '438db46fc2b388785d2a0d8e26aa5509739240a7b50b2510c416778d871a4e11' -and
            $pin.url -ceq 'https://github.com/uber/h3/archive/refs/tags/v4.2.0.tar.gz' -and $pin.downloadUrl -ceq 'https://codeload.github.com/uber/h3/tar.gz/refs/tags/v4.2.0') 'EXACT_NOTICE61_LOCAL_H3_CORE_REQUIRED'
        $coreDir=(Resolve-Path -LiteralPath $x.ownedRoot).Path
        Need ($coreDir -ceq (Join-Path $owned 'notice61-h3-core')) 'EXACT_NOTICE61_LOCAL_H3_CORE_REQUIRED'
        $coreArchive=Join-Path $coreDir 'h3-4.2.0.tar.gz';$coreSource=Join-Path $coreDir 'source'
        Need ($x.download.origin -ceq $pin.downloadUrl -and $x.download.upstreamArchiveUrl -ceq $pin.url -and $x.download.sha256 -ceq $pin.sha256 -and
            (Get-Item -LiteralPath $coreArchive).Length -eq $x.download.bytes -and (Sha $coreArchive) -ceq $pin.sha256 -and
            (Sha (Join-Path $coreSource 'LICENSE')) -ceq 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4' -and
            (Sha (Join-Path $coreSource 'CMakeLists.txt')) -ceq 'aefb0b15ef17c011324dc6da82ec6adefa00af9b3b0092ed139d66723391c1a3') 'EXACT_NOTICE61_LOCAL_H3_CORE_REQUIRED'
        $extra['PGEXTWIN_NOTICE61_H3_CORE_ROOT']=$coreSource
    }
    if ($ext -ceq 'q3c') {
        $driverPhase='Q3C_CONTROL'
        Need (-not [string]::IsNullOrWhiteSpace($i.q3cControlLock) -and $f.ContainsKey('q3c_control_lock_sha256') -and $i.q3cControlLockSha256 -ceq $f.q3c_control_lock_sha256 -and (Sha $i.q3cControlLock) -ceq $f.q3c_control_lock_sha256) 'Q3C_EXISTING_FRAME_CONTROL_LOCK_REQUIRED'
        $extra['PGEXTWIN_Q3C_CONTROL_LOCK']=$i.q3cControlLock
        $extra['PGEXTWIN_Q3C_CONTROL_LOCK_SHA256']=$i.q3cControlLockSha256
        $extra['PGEXTWIN_Q3C_FRAME_PATH']=$FramePath
        $extra['PGEXTWIN_Q3C_FRAME_SHA256']=Sha $FramePath
        $extra['PGEXTWIN_Q3C_OWNED_ROOT']=$job
    }
    $driverPhase='ADAPTER_PREPARATION'
    $extra | ConvertTo-Json -Compress -Depth 4 | Set-Content -LiteralPath $extraPath -Encoding utf8NoBOM
    $runner=Join-Path $job 'run-adapter.py'
    @'
import importlib, json, re, sys
from pathlib import Path
scripts, env, path, root, *args=sys.argv[1:]
sys.path.insert(0,scripts)
try:
    p=importlib.import_module("central-package")
    r=p.run_adapter_script(path,args,extension_root=root,extra_values=json.loads(Path(env).read_text(encoding="utf-8")),timeout=1800)
except Exception as exc:
    kind=type(exc).__name__
    if kind not in ["ValueError","RuntimeError","FileNotFoundError","PermissionError","TimeoutExpired","OSError","UnicodeError","UnicodeDecodeError","OTHER"]:kind="OTHER"
    print("PGEXTWIN_ADAPTER_FAILURE_V1 "+json.dumps({"exceptionType":kind},separators=(",",":")))
    raise
# Only an observed exit code and an unambiguous existing native stage token
# are returned. Raw adapter stdout/stderr are never printed or uploaded.
if r.returncode!=0:
    obs={"adapterExitCode":r.returncode}
    clean=re.sub(r"\x1b\[[0-9;]*[A-Za-z]","",r.stderr or "")
    facts=set(re.findall(r"\b(PG_VERSION|PATCH_EXACT|PATCH_SOURCE_VERIFY|WINFLEX_GENERATE|MSVC_COMPILE|MSVC_LINK|DLL_EXPORTS|DLL_HEADERS|DLL_IMPORTS|POSTGRES_EXPORTS) failed \(exit (-?[0-9]{1,10})\)",clean))
    if len(facts)==1:
        stage,status=next(iter(facts));status=int(status)
        if -2147483648<=status<=4294967295:obs.update(nativeStage=stage,nativeExitCode=status)
    # Only this actual failed pg_tle adapter has the explicit inner marker.
    if Path(root).name=="pg_tle" and Path(path).name=="adapter.ps1":
        try:
            inner=importlib.import_module("pg-tle-failure-observation").captured(r.stdout)
        except (ImportError,OSError,ValueError,TypeError):
            inner=None
        obs["pgTleAdapterDetailObserved"]=inner is not None
        if inner is not None:obs["pgTleAdapterDetail"]=inner
    if Path(root).name=="http" and Path(path).name=="adapter.ps1":
        inner=None;parse_status="PARSE_UNAVAILABLE"
        try:
            h=importlib.import_module("http-failure-observation")
            inner=h.captured(r.stdout)
            if inner is None:parse_status,inner=h.parse_after_failure(path)
            else:parse_status="NOT_REQUIRED"
        except (ImportError,OSError,ValueError,TypeError):pass
        obs["httpAdapterDetailObserved"]=inner is not None
        obs["httpAdapterParseObservation"]=parse_status
        if inner is not None:obs["httpAdapterDetail"]=inner
    print("PGEXTWIN_ADAPTER_FAILURE_V1 "+json.dumps(obs,separators=(",",":")))
sys.exit(r.returncode)
'@ | Set-Content -LiteralPath $runner -Encoding utf8NoBOM
    $driverPhase='ADAPTER_EXECUTION'
    if ($manifest.ContainsKey('adapter')) {
        & python $runner $PSScriptRoot $extraPath (Join-Path $extension $manifest.adapter.path) $extension -PgRoot $pgRoot -UpstreamDir $upstream -BuildOutputDir $compiled -PostgreSqlMajor $major
        Need ($LASTEXITCODE -eq 0) 'CENTRAL_ADAPTER_FAILED'
    }
} finally {
    $phaseBeforeCleanup=$driverPhase
    $driverPhase='TOOL_STAGE_CLEANUP'
    if ($null -ne $win) { try {[void](Get-WinFlexOriginalStaticReceipt $win.archive)} finally {Remove-WinFlexLocalStage $win} }
    if ($null -ne $tar) { try {[void](Get-FinalLocalTarReceipt -Archive $tar.archive -Kind $tar.kind -PgVersion $tar.pgVersion)} finally {Remove-FinalLocalTarStage $tar} }
    if (Test-Path -LiteralPath $extraPath) { Remove-Item -LiteralPath $extraPath -Force }
    $driverPhase=$phaseBeforeCleanup
}
$driverPhase='PACKAGE_PLAN'
$map=Join-Path $job 'package.json'
$manifest.packaging.schemaVersion=1; $manifest.packaging.distribution=$manifest.build.distribution
$manifest.packaging|ConvertTo-Json -Depth 16|Set-Content -LiteralPath $map -Encoding utf8NoBOM
$plan=Resolve-WindowsPackage $map $extension $upstream $compiled (Join-Path $licenses.stage $relative) $licenses.verified $tokens -LicenseSourceStage $licenses.sourceStage
# Build-only install byte join into the owned temporary SDK, never a live installation.
$driverPhase='PACKAGE_STAGE'
Copy-PackageFiles $plan $pgRoot install
$stage=Join-Path $job 'stage'; $ll=Join-Path $job 'verified-license-list.json'
Write-WindowsPackageStage $plan $stage $ll
# Do not call the release/Chocolatey-provenance finalizer on an EDB diagnostic.
@{schema='pgextwin.unsigned-diagnostic-package/v1'; extension=$ext; upstreamCommit=$upCommit;
  postgresql=@{major=$major;version=$pg[0].minor;distribution='EDB binaries';archiveSha256=$i.sdkArchiveSha256};
  candidateHead=$head;formalBindingCount=0;runtimeExecuted=$false} | ConvertTo-Json -Depth 6 |
  Set-Content -LiteralPath (Join-Path $stage 'PACKAGE-INFO.json') -Encoding utf8NoBOM
$driverPhase='UNSIGNED_ZIP'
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
    $driverPhase='Q3C_SOURCE_JOIN'
    & python (Join-Path $PSScriptRoot 'q3c-source-byte-join.py') post-finalize --root $buildRoot --manifest (Join-Path $extension 'corresponding-source.json') --control-lock $i.q3cControlLock --control-lock-sha $i.q3cControlLockSha256 --private-frame $FramePath --private-frame-sha $i.actualFrameSha256 --upstream $upstream --owned-work $job --generated-dir (Join-Path $job 'q3c-generated') --checkpoint (Join-Path $job 'q3c-checkpoint.json') --source-zip (Join-Path $compiled 'q3c-2.0.6-corresponding-source.zip') --final-zip $zip --built-dll (Join-Path $compiled 'q3c.dll') --pg-root $pgRoot
    Need ($LASTEXITCODE -eq 0) 'Q3C_SAME_BUILD_SOURCE_JOIN_FAILED'
}
$driverPhase='DRIVER_READBACK'
$shape=@{schema='pgextwin.final-private-build-readback/v1';repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;commit=$head;run=$env:GITHUB_RUN_ID;attempt=1;slot=$SlotKey;mode=$Mode;scope=$f.scope;formalBindingCount=0;
 stage=@{candidateInputManifestSha256=$i.actualFrameSha256;preflight=$producerPreflight;effectiveRecipeSha256=$i.effectiveRecipeSha256;sdkSha256=$i.sdkArchiveSha256;packageSha256=(Sha $zip);packageBytes=(Get-Item -LiteralPath $zip).Length};
 result=@{status='BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY';runtimeExecuted=$false;buildExit=0;cleanupSafe=$true;normalServerStopOrNotStarted=$true};
 driverWorkspaceRemoved=$false;workspaceRemoved=$false;taskRemoved=$true;egressRulesRemoved=$true;runtimeTaskCreated=$false;runtimeEgressRulesCreated=$false}
$driverPhase='ADAPTER_REPORT'
if ($Mode -ceq 'BUILD_COMPARE' -and $SlotKey -cin @('pg_tle|17','rum|16','pg_tle|19','rum|19','pg_tle|15','pg_tle|16','pg_tle|18','rum|15','rum|17','rum|18')) {
    # This is the bounded actual adapter report, not a raw compiler log.
    $report=Join-Path $compiled 'final-ten-recipe-readback.json'
    Need ((Test-Path -LiteralPath $report -PathType Leaf) -and (Get-Item -LiteralPath $report).Length -le 1048576) 'ACTUAL_FIXED_SLOT_RECIPE_REPORT_REQUIRED'
    $shape.actualAdapterRecipeReport=Get-Content -LiteralPath $report -Raw | ConvertFrom-Json -AsHashtable
    $shape.actualAdapterRecipeReportSha256=Sha $report
}
if ($Mode -ceq 'BUILD_COMPARE' -and $ext -ceq 'http') {
    $report=Join-Path $compiled 'http-build-readback.json'
    Need ((Test-Path -LiteralPath $report -PathType Leaf) -and (Get-Item -LiteralPath $report).Length -le 65536) 'ACTUAL_HTTP_BUILD_REPORT_REQUIRED'
    $shape.actualHttpBuildObservation=Get-Content -LiteralPath $report -Raw | ConvertFrom-Json -AsHashtable
    $shape.actualHttpBuildObservationSha256=Sha $report
}
if ($Mode -ceq 'BUILD_COMPARE' -and $ext -ceq 'pg_hint_plan' -and $major -ge 17) {
    $report=Join-Path $compiled 'hint-build-readback.json'
    Need ((Test-Path -LiteralPath $report -PathType Leaf) -and (Get-Item -LiteralPath $report).Length -le 65536) 'ACTUAL_HINT_BUILD_REPORT_REQUIRED'
    $shape.actualHintBuildObservation=Get-Content -LiteralPath $report -Raw | ConvertFrom-Json -AsHashtable
    $shape.actualHintBuildObservationSha256=Sha $report
}
$driverPhase='DRIVER_WORKSPACE_CLEANUP'
[IO.File]::Copy($zip,(Join-Path $out 'unsigned-inner.zip'),$false)
Remove-Item -LiteralPath $job -Recurse -Force
Need (-not (Test-Path -LiteralPath $job)) 'BUILD_WORKSPACE_CLEANUP_FAILED'
$shape.driverWorkspaceRemoved=$true
$driverPhase='DRIVER_READBACK'
$shape|ConvertTo-Json -Depth 30|Set-Content -LiteralPath (Join-Path $out 'readback.json') -Encoding utf8NoBOM
} catch {
    $reason=[string]$_.Exception.Message
    if ($reason -cnotin @('PRIVATE_CONTEXT_REQUIRED','EXACT_HEAD_REQUIRED','SLOT_MODE_BINDING','APPROVAL_BINDING','SDK_OR_RECIPE_IDENTITY','HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE','SLOT_KEY','DEPENDENCY_RUNTIME_HOLD','OWNED_ONE_RUN_OUTPUT_REQUIRED','EXACT_LICENSE_REQUIRED','UPSTREAM_COMMIT','PGPORT_INTEGER','PGPORT_DYNAMIC_EXCLUSION','PG_SLOT_DECLARED_PORT','SDK_ACTUAL_VERSION','OWNED_FRESH_BUILD_ROOT','MATRIX_OUTPUT_REQUIRED','EXACT_MATRIX_ROW','HOLD_UNDECLARED_LOCAL_TOOLCHAIN_ROUTE','HOLD_WIN_FLEX_ORIGINAL_PROVISIONING','HOLD_REQUIRED_LOCAL_ORIGINAL_PROVISIONING','EXACT_PLLUA_LOCAL_LUA_REQUIRED','EXACT_PLPGSQL_CHECK_LOCAL_WHEELS_REQUIRED','Q3C_EXISTING_FRAME_CONTROL_LOCK_REQUIRED','CENTRAL_ADAPTER_FAILED','UNSIGNED_DIAGNOSTIC_ZIP_FAILED','Q3C_SAME_BUILD_SOURCE_JOIN_FAILED','ACTUAL_PG_TLE_RECIPE_REPORT_REQUIRED','ACTUAL_FIXED_SLOT_RECIPE_REPORT_REQUIRED','ACTUAL_HINT_BUILD_REPORT_REQUIRED','BUILD_WORKSPACE_CLEANUP_FAILED')) {
        $reason='UNCLASSIFIED_DRIVER_EXCEPTION'
    }
    $kind=$_.Exception.GetType().Name
    if ($kind -cnotin @('RuntimeException','CmdletInvocationException','ActionPreferenceStopException','ParameterBindingException','CommandNotFoundException','ItemNotFoundException','IOException','UnauthorizedAccessException','InvalidOperationException','ArgumentException','FileNotFoundException','DirectoryNotFoundException','NativeCommandExitException','ParserError','ParseException','OTHER')) { $kind='OTHER' }
    $errorId=[string]$_.FullyQualifiedErrorId
    if ($errorId -cnotin @('PRIVATE_CONTEXT_REQUIRED','EXACT_HEAD_REQUIRED','SLOT_MODE_BINDING','APPROVAL_BINDING','SDK_OR_RECIPE_IDENTITY','HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE','SLOT_KEY','DEPENDENCY_RUNTIME_HOLD','OWNED_ONE_RUN_OUTPUT_REQUIRED','EXACT_LICENSE_REQUIRED','UPSTREAM_COMMIT','PGPORT_INTEGER','PGPORT_DYNAMIC_EXCLUSION','PG_SLOT_DECLARED_PORT','SDK_ACTUAL_VERSION','OWNED_FRESH_BUILD_ROOT','MATRIX_OUTPUT_REQUIRED','EXACT_MATRIX_ROW','HOLD_UNDECLARED_LOCAL_TOOLCHAIN_ROUTE','HOLD_WIN_FLEX_ORIGINAL_PROVISIONING','HOLD_REQUIRED_LOCAL_ORIGINAL_PROVISIONING','EXACT_PLLUA_LOCAL_LUA_REQUIRED','EXACT_PLPGSQL_CHECK_LOCAL_WHEELS_REQUIRED','Q3C_EXISTING_FRAME_CONTROL_LOCK_REQUIRED','CENTRAL_ADAPTER_FAILED','UNSIGNED_DIAGNOSTIC_ZIP_FAILED','Q3C_SAME_BUILD_SOURCE_JOIN_FAILED','ACTUAL_PG_TLE_RECIPE_REPORT_REQUIRED','ACTUAL_FIXED_SLOT_RECIPE_REPORT_REQUIRED','ACTUAL_HINT_BUILD_REPORT_REQUIRED','BUILD_WORKSPACE_CLEANUP_FAILED','UNCLASSIFIED_DRIVER_EXCEPTION','PropertyNotFoundStrict','MethodNotFound','PropertyAssignmentException','ParameterBindingFailed','ParameterBindingValidationException','ParameterBindingException','CommandNotFoundException','NativeCommandExitException','RuntimeException','InvalidOperation','ItemNotFoundException','PathNotFound','PathNotFound,Microsoft.PowerShell.Commands.GetContentCommand','PathNotFound,Microsoft.PowerShell.Commands.ResolvePathCommand','PathNotFound,Microsoft.PowerShell.Commands.GetItemCommand','PathNotFound,Microsoft.PowerShell.Commands.RemoveItemCommand','OTHER')) { $errorId='OTHER' }
    $line=0
    if ($null -ne $_.InvocationInfo) { $line=[int]$_.InvocationInfo.ScriptLineNumber }
    $obs=[ordered]@{driverPhase=$driverPhase;reason=$reason;exceptionType=$kind;errorId=$errorId;scriptLine=$line}
    [Console]::Out.WriteLine('PGEXTWIN_DRIVER_FAILURE_V1 '+($obs|ConvertTo-Json -Compress))
    exit 1
}
