$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
function Get-KcacheIoFileSha256([string]$p) { (Microsoft.PowerShell.Utility\Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function Assert-KcacheIoNonReparsePath([string]$p) {
    $item=Get-Item -LiteralPath $p -Force
    if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'REPARSE_POINT_DENIED'}
}
function Get-KcacheIoFullPath([string]$p) { [IO.Path]::GetFullPath($p) }
function Get-KcacheIoOwnedScheduledTask([string]$name,[string]$taskHost,[string]$argsExact,[string]$work) {
    $t=Get-ScheduledTask -TaskName $name -TaskPath '\' -ErrorAction SilentlyContinue
    if($t){
        if(@($t.Actions).Count -ne 1 -or $t.Actions[0].Execute -cne $taskHost -or $t.Actions[0].Arguments -cne $argsExact -or $t.Actions[0].WorkingDirectory -cne $work){
            throw 'TASK_IDENTITY_DENIED'
        }
    }
    return $t
}
function Read-KcacheIoStages([string]$work,[ValidateSet('worker','probe')][string]$kind) {
    $path=Join-Path $work "$kind-stage.txt"
    if(!(Test-Path -LiteralPath $path -PathType Leaf)){return}
    Assert-KcacheIoNonReparsePath $path
    if((Get-Item -LiteralPath $path).Length -gt 512){throw 'DIAGNOSTIC_MARKER_BOUNDS'}
    $allowedWorker='^(ENTER|WRONG_SID|CWD_DENIED|PROBE_MISSING|PROBE_LAUNCH_ERROR|PROBE_STARTED|PROBE_TIMEOUT|PROBE_EXIT_[-]?[0-9]{1,10}|PROBE_DONE)$'
    $allowedProbe='^(ENTER|TOKEN_OK|TOKEN_OPEN|TOKEN_TYPE_ELEVATION_USER|TOKEN_SID|TOKEN_INTEGRITY|TOKEN_GROUPS|INTEGRITY_[0-9]{1,6}|QPC_DENIED|OUTPUT_OPEN|OUTPUT_OPEN_DENIED|VIRTUAL_ALLOC_DENIED|FIXTURE_CREATE_DENIED|FIXTURE_SEED_DENIED|FIXTURE_SEED_OK|OUTPUT_WRITE_FAILED|OUTPUT_CLOSE_FAILED|FIXTURES_DONE)$'
    $rule=if($kind -ceq 'worker'){$allowedWorker}else{$allowedProbe}
    $rows=@([IO.File]::ReadAllLines($path,[Text.UTF8Encoding]::new($false,$true)))
    if($rows.Count -gt 10 -or @($rows|Where-Object {$_ -cnotmatch $rule}).Count){throw 'DIAGNOSTIC_MARKER_DENIED'}
    return $rows
}
function Resolve-KcacheIoTrialState([bool]$entered,[bool]$terminal,[long]$result,[bool]$gotRaw,[string[]]$worker,[string[]]$probe) {
    if(!$entered){return 'SCHEDULER_INVOCATION_UNOBSERVED'}
    if(!$terminal){return 'SCHEDULER_DEADLINE'}
    if($worker -cnotcontains 'ENTER'){return 'TASK_TERMINATED_BEFORE_WORKER_ENTRY'}
    if(@($probe|Where-Object {$_ -cmatch '^TOKEN_' -and $_ -cne 'TOKEN_OK'}).Count){return 'PROBE_TOKEN_DENIED'}
    if($worker -cnotcontains 'PROBE_STARTED'){return 'WORKER_PREPROBE_FAILURE'}
    if($worker -ccontains 'PROBE_TIMEOUT'){return 'PROBE_DEADLINE'}
    if($probe -cnotcontains 'ENTER'){return 'PROBE_ENTRY_UNOBSERVED'}
    if($result -ne 0 -or $worker -cnotcontains 'PROBE_DONE' -or $probe -cnotcontains 'FIXTURES_DONE'){return 'PROBE_FAILURE_WITH_MARKERS'}
    if(!$gotRaw){return 'PROBE_RAW_OUTPUT_MISSING'}
    return 'OBSERVED_TERMINAL'
}
$base=Get-KcacheIoFullPath "$env:GITHUB_WORKSPACE"
if($base -cne (Get-KcacheIoFullPath (Join-Path $PSScriptRoot '..')) -or $env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{5,14}$' -or -not (Test-Path -LiteralPath "$base/ci-fixed-preflight.json")){throw 'BUILD_SCOPE_DENIED'}
Assert-KcacheIoNonReparsePath $base
$form=Get-Content -Raw -LiteralPath "$base/ci-fixed-preflight.json"|ConvertFrom-Json -AsHashtable
$vswhere=Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
if(!(Test-Path -LiteralPath $vswhere -PathType Leaf)){throw 'VSWHERE_MISSING'}
$vs=@(& $vswhere -latest -products '*' -version '[17.0,18.0)' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath)
if($LASTEXITCODE -or $vs.Count -ne 1 -or $vs[0] -notmatch '^[A-Za-z]:[\\A-Za-z0-9. ()_-]+$'){throw 'X64_VS_MISSING'}
$vcvars=Join-Path $vs[0] 'VC/Auxiliary/Build/vcvars64.bat'
if(!(Test-Path -LiteralPath $vcvars -PathType Leaf)){throw 'BATCH_MISSING'}
$vars=@(& $env:ComSpec /d /c ('call "'+$vcvars+'" >nul && set'))
if($LASTEXITCODE){throw 'X64_TOOLCHAIN_LOAD_FAILED'}
foreach($line in $vars){
    if($line -cmatch '^(PATH|Path|INCLUDE|LIB|LIBPATH|VCToolsInstallDir|VCToolsVersion|WindowsSdkDir|WindowsSDKVersion)=(.*)$'){
       [Environment]::SetEnvironmentVariable($Matches[1],$Matches[2],'Process')
    }
}
foreach($n in @('CL','_CL_','LINK','_LINK_')){[Environment]::SetEnvironmentVariable($n,$null,'Process')}
if($env:VCToolsVersion -cnotmatch '^14\.[0-9]{2}\.[0-9]{4,6}$' -or $env:WindowsSDKVersion -cnotmatch '^10\.0\.[0-9]{4,6}\.0\\?$'){throw 'MSVC_OR_SDK_VERSION_MISSING'}
$tools=Join-Path $env:VCToolsInstallDir 'bin/Hostx64/x64'
$cl=Join-Path $tools 'cl.exe';$dump=Join-Path $tools 'dumpbin.exe'
if(!(Test-Path -LiteralPath $cl -PathType Leaf) -or !(Test-Path -LiteralPath $dump -PathType Leaf)){throw 'X64_TOOL_NOT_FOUND'}
$build=Get-KcacheIoFullPath (Join-Path $env:RUNNER_TEMP ('wiobuild-'+$env:GITHUB_RUN_ID))
if(Test-Path -LiteralPath $build){throw 'BUILD_COLLISION'}
[void](New-Item -Path $build -ItemType Directory)
$source=Join-Path $PSScriptRoot 'win32_io_self.c'
$built=Join-Path $build 'kcache-winio-self.exe'
Push-Location -LiteralPath $build
try {
    & $cl '/nologo' '/std:c11' '/W4' '/WX' '/O2' '/MT' '/guard:cf' $source '/link' '/MACHINE:X64' '/guard:cf' '/DYNAMICBASE' '/NXCOMPAT' "/OUT:$built" 'Kernel32.lib' 'Advapi32.lib' 'Ws2_32.lib'
    if($LASTEXITCODE -or !(Test-Path -LiteralPath $built -PathType Leaf)){throw 'WINDOWS_X64_COMPILE_OR_LINK_FAILED'}
} finally {Pop-Location}
$headers=(& $dump /headers $built|Out-String)
if($LASTEXITCODE -or $headers -cnotmatch '(?im)^\s*8664 machine \(x64\)\s*$' -or $headers -cnotmatch '(?im)^\s*20B magic # \(PE32\+\)\s*$'){throw 'AMD64_EXE_HEADERS_MISSING'}
$imports=(& $dump /imports $built|Out-String)
if($LASTEXITCODE){throw 'IMPORT_READBACK_FAILED'}
foreach($v in @('GetProcessIoCounters','GetProcessTimes','QueryProcessCycleTime','GetTokenInformation')){
    if($imports -cnotmatch "\b${v}\b"){throw 'EXPECTED_IMPORT_MISSING'}
}
if($imports -cmatch '\b(StartTrace[AW]|EnableTraceEx2|NtQueryInformationProcess|OpenProcess|AdjustTokenPrivileges|WinHttpOpen|InternetOpen[AW])\b'){throw 'OUT_OF_SCOPE_IMPORT'}
Write-Host 'KCACHE_IO_V4_AMD64_REQUIRED_IMPORTS_OK'
$exeHash=Get-KcacheIoFileSha256 $built
if($exeHash -cnotmatch '^[0-9a-f]{64}$'){throw 'BUILT_EXE_DIGEST_INVALID'}
Write-Host 'KCACHE_IO_V4_BUILD_EXE_HASH_OK'
$id='kcache-win32-io-'+$env:GITHUB_RUN_ID
$stage=Get-KcacheIoFullPath (Join-Path $env:ProgramData $id)
$work=Join-Path $stage 'work'
$app=Join-Path $stage 'kcache-winio-self.exe'
$task=$id
$rawPath=Join-Path $work 'fixtures.jsonl'
$childPath=Join-Path $stage 'localservice-child.ps1'
$childSource=Join-Path $PSScriptRoot 'localservice-child.ps1'
$taskHost=(Get-Process -Id $PID).Path
if([IO.Path]::GetFileName($taskHost) -ine 'pwsh.exe' -or $stage -cnotmatch '^[A-Za-z]:[\\A-Za-z0-9. ()_-]+$'){throw 'TASK_HOST_PATH_DENIED'}
$taskArgs='-NoProfile -NonInteractive -File "'+$childPath+'"'
$childSHA=Get-KcacheIoFileSha256 $childSource
$created=$false;$registered=$false;$raw=$null;$failure=$null
$facts=[ordered]@{entered=$false;terminal=$false;state='Unknown';taskCode=$null;worker=@();probe=@();raw=$false}
$step='TASK_PREPARATION'
if((Test-Path -LiteralPath $stage) -or (Get-ScheduledTask -TaskName $task -TaskPath '\' -ErrorAction SilentlyContinue)){throw 'LAB_COLLISION'}
try {
    [void](New-Item -Path $stage -ItemType Directory);$created=$true;Assert-KcacheIoNonReparsePath $stage
    & icacls.exe $stage /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX' | Out-Null
    if($LASTEXITCODE){throw 'LAB_ACL_DENIED'}
    [void](New-Item -Path $work -ItemType Directory);Assert-KcacheIoNonReparsePath $work
    & icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M' | Out-Null
    if($LASTEXITCODE){throw 'WORK_ACL_DENIED'}
    [IO.File]::Copy($built,$app,$false);Assert-KcacheIoNonReparsePath $app
    [IO.File]::Copy($childSource,$childPath,$false);Assert-KcacheIoNonReparsePath $childPath
    if((Get-KcacheIoFileSha256 $app) -cne $exeHash -or (Get-KcacheIoFileSha256 $childPath) -cne $childSHA){throw 'STAGED_EXEC_INPUT_MISMATCH'}
    # Only the newly copied probe EXE, not a directory or installed binary.
    $step='EXE_MEDIUM_LABEL_SET'
    $daclBefore=(Get-Acl -LiteralPath $app).GetSecurityDescriptorSddlForm([Security.AccessControl.AccessControlSections]::Access)
    & icacls.exe $app /setintegritylevel M | Out-Null
    if($LASTEXITCODE){throw 'EXE_MEDIUM_LABEL_SET_DENIED'}
    $step='EXE_MEDIUM_LABEL_VERIFY'
    python -B "$PSScriptRoot/medium_label.py" "$app"
    if($LASTEXITCODE -or (Get-KcacheIoFileSha256 $app) -cne $exeHash -or (Get-Acl -LiteralPath $app).GetSecurityDescriptorSddlForm([Security.AccessControl.AccessControlSections]::Access) -cne $daclBefore){throw 'EXE_MEDIUM_LABEL_VERIFY_DENIED'}
    Write-Host 'KCACHE_IO_V4_MEDIUM_EXE_BYTES_AND_DACL_FIXED'
    $step='TASK_PREPARATION'
    $action=New-ScheduledTaskAction -Execute $taskHost -Argument $taskArgs -WorkingDirectory $work
    $principal=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
    $limits=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 48) -MultipleInstances IgnoreNew
    Register-ScheduledTask -Action $action -Principal $principal -Settings $limits -TaskName $task -TaskPath '\'|Out-Null
    $registered=$true
    [void](Get-KcacheIoOwnedScheduledTask $task $taskHost $taskArgs $work)
    $before=(Get-ScheduledTaskInfo -TaskName $task -TaskPath '\').LastRunTime
    $step='TASK_START'
    Start-ScheduledTask -TaskName $task -TaskPath '\'
    Write-Host 'KCACHE_IO_V4_SCHEDULER_START_RETURNED'
    $step='TASK_READBACK'
    $deadline=[Diagnostics.Stopwatch]::StartNew()
    do {
        Start-Sleep -Milliseconds 700
        $t=Get-KcacheIoOwnedScheduledTask $task $taskHost $taskArgs $work
        if(!$t){throw 'TASK_DISAPPEARED'}
        $info=Get-ScheduledTaskInfo -TaskName $task -TaskPath '\'
        $state=[string]$t.State
        $facts.state=if($state -cin @('Ready','Running','Queued','Disabled')){$state}else{'Unknown'}
        $facts.entered=$facts.entered -or $state -ceq 'Running' -or $info.LastRunTime -gt $before
        $facts.terminal=$facts.entered -and $state -cin @('Ready','Disabled')
        $facts.taskCode=[long]$info.LastTaskResult
        # If action terminated, never wait for a missing file until an arbitrary deadline.
        if($facts.terminal){break}
    }while($deadline.Elapsed.TotalSeconds -lt 52)
    $facts.worker=@(Read-KcacheIoStages $work 'worker')
    $facts.probe=@(Read-KcacheIoStages $work 'probe')
    $facts.raw=Test-Path -LiteralPath $rawPath -PathType Leaf
    $step=Resolve-KcacheIoTrialState $facts.entered $facts.terminal $facts.taskCode $facts.raw $facts.worker $facts.probe
    if($step -cne 'OBSERVED_TERMINAL'){throw 'WORKER_TERMINAL_DENIED'}
    $step='SUCCESS_READBACK'
    Assert-KcacheIoNonReparsePath $rawPath
    $rawItem=Get-Item -LiteralPath $rawPath -Force
    if($rawItem.Length -lt 256 -or $rawItem.Length -gt 64000 -or (Test-Path -LiteralPath (Join-Path $work 'kcache-io-disposable-fixture.bin')) -or (Get-KcacheIoFileSha256 $app) -cne $exeHash -or (Get-KcacheIoFileSha256 $childPath) -cne $childSHA){throw 'WORKSPACE_OR_EXE_READBACK_DENIED'}
    Assert-KcacheIoNonReparsePath $app
    python -B "$PSScriptRoot/medium_label.py" "$app"
    if($LASTEXITCODE -or (Get-Acl -LiteralPath $app).GetSecurityDescriptorSddlForm([Security.AccessControl.AccessControlSections]::Access) -cne $daclBefore){throw 'EXE_MEDIUM_LABEL_POSTRUN_DENIED'}
    $raw=[IO.File]::ReadAllText($rawPath,[Text.UTF8Encoding]::new($false,$true))
    Write-Host 'KCACHE_IO_V4_TASK_EXIT_AND_RAW_READY'
} catch {
    $failure=$step
    # Only fixed labels and integers. Do not log an exception body, file content or environment values.
    Write-Host "KCACHE_IO_V4_FAILURE stage=$failure entered=$($facts.entered) terminal=$($facts.terminal) state=$($facts.state) taskCode=$($facts.taskCode) worker=$($facts.worker -join ',') probe=$($facts.probe -join ',')"
} finally {
    if($registered) {
        $owned=Get-KcacheIoOwnedScheduledTask $task $taskHost $taskArgs $work
        if(!$owned){throw 'OWNED_TASK_TEARDOWN_UNCERTAIN'}
        if($owned.State -in @('Running','Queued')){
            Stop-ScheduledTask -TaskName $task -TaskPath '\'
            for($i=0;$i -lt 10;$i++){
                Start-Sleep -Milliseconds 500
                $owned=Get-KcacheIoOwnedScheduledTask $task $taskHost $taskArgs $work
                if($owned -and $owned.State -notin @('Running','Queued')){break}
            }
        }
        if(!$owned -or $owned.State -in @('Running','Queued')){throw 'OWNED_TASK_STILL_RUNNING'}
        Unregister-ScheduledTask -TaskName $task -TaskPath '\' -Confirm:$false
        if(Get-ScheduledTask -TaskName $task -TaskPath '\' -ErrorAction SilentlyContinue){throw 'OWNED_TASK_REMAINS'}
    }
    if($created){
        $running=@(Get-CimInstance -ClassName Win32_Process -Filter "Name='kcache-winio-self.exe'")
        if(@($running|Where-Object {!$_.ExecutablePath -or (Get-KcacheIoFullPath $_.ExecutablePath) -ieq $app}).Count){throw 'PROBE_PROCESS_EXIT_UNCERTAIN'}
        Assert-KcacheIoNonReparsePath $stage
        if(Test-Path -LiteralPath $work){
            Assert-KcacheIoNonReparsePath $work
            $children=@(Get-ChildItem -LiteralPath $work -Force)
            if(@($children|Where-Object {$_.PSIsContainer -or $_.Name -notin @('fixtures.jsonl','kcache-io-disposable-fixture.bin','worker-stage.txt','probe-stage.txt') -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)}).Count){throw 'WORK_CHILDREN_UNEXPECTED'}
            foreach($f in $children){Remove-Item -LiteralPath $f.FullName -Force}
            Remove-Item -LiteralPath $work -Force
        }
        $children=@(Get-ChildItem -LiteralPath $stage -Force)
        if(@($children|Where-Object {$_.PSIsContainer -or $_.Name -notin @('kcache-winio-self.exe','localservice-child.ps1') -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)}).Count){throw 'STAGE_CHILDREN_UNEXPECTED'}
        foreach($f in $children){Remove-Item -LiteralPath $f.FullName -Force}
        Remove-Item -LiteralPath $stage -Force
        if(Test-Path -LiteralPath $stage){throw 'STAGE_REMAINS'}
    }
}
if($null -ne $failure){
    if($failure -cnotmatch '^[A-Z_]{4,44}$' -or (Test-Path -LiteralPath "$base/ci-failure")){throw 'FAILURE_RECEIPT_REJECTED'}
    $report=[ordered]@{schema='pgextwin.kcache-io-self.failure/v1';run=$env:GITHUB_RUN_ID;attempt='1';commit=$env:GITHUB_SHA;ref=$env:GITHUB_REF;phase=$failure;scheduler=$facts;workspaceRemoved=$true;productAcceptance=$false;physicalIoProven=$false}
    $json=$report|ConvertTo-Json -Depth 6 -Compress
    if($json.Length -gt 2500){throw 'FAILURE_RECEIPT_BOUNDS'}
    [void](New-Item -Path "$base/ci-failure" -ItemType Directory)
    [IO.File]::WriteAllText("$base/ci-failure/readback.json",$json,[Text.UTF8Encoding]::new($false))
    Add-Content -LiteralPath $env:GITHUB_OUTPUT -Value 'failure_evidence=true' -Encoding UTF8
    throw 'KCACHE_IO_V4_DIAGNOSTIC_HOLD'
}
if($null -eq $raw){throw 'NO_PROBE_OBSERVATIONS'}
foreach($b in @('RUNNER_OS','RUNNER_ARCH','RUNNER_ENVIRONMENT','ImageVersion')) {
    if([string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable($b))){throw 'RUNNER_LABEL_MISSING'}
}
$meta=[ordered]@{schema='pgextwin.kcache-io-self/v2';repo=$env:GITHUB_REPOSITORY;repoId=$env:GITHUB_REPOSITORY_ID;run=$env:GITHUB_RUN_ID;attempt=$env:GITHUB_RUN_ATTEMPT;ref=$env:GITHUB_REF;commit=$env:GITHUB_SHA;tree=$env:EXPECTED_TREE;runner='windows-2022';runnerImageVersion=$env:ImageVersion;msvc=$env:VCToolsVersion;sdk=$env:WindowsSDKVersion.TrimEnd('\');exeSha256=$exeHash;sourceSha256=(Get-KcacheIoFileSha256 $source);preflight=$form;machine='AMD64/PE32+';linkImports=@('GetProcessIoCounters','GetProcessTimes','QueryProcessCycleTime','GetTokenInformation');lifecycle=@{taskRemoved=$true;processExited=$true;workspaceRemoved=$true};exeMediumLabelVerifiedBefore=$true;exeMediumLabelVerifiedAfter=$true;stageDaclPreserved=$true;productAcceptance=$false;legacySqlUnchanged=$true;etwExecuted=$false;postgresExecuted=$false;additionalChargeVerified=$false}
[IO.File]::WriteAllText("$base/ci-io-meta.json",($meta|ConvertTo-Json -Depth 6 -Compress),[Text.UTF8Encoding]::new($false))
if(Test-Path -LiteralPath "$base/ci-receipt"){throw 'RECEIPT_COLLISION'}
[void](New-Item -Path "$base/ci-receipt" -ItemType Directory)
$raw | python -B "$PSScriptRoot/receipt.py" "$base/ci-io-meta.json" "$base/ci-receipt/readback.json"
if($LASTEXITCODE){throw 'OBSERVATIONS_READBACK_DENIED'}
