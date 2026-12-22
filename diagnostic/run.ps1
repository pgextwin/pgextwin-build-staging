$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
function Get-KcacheIoFileSha256([string]$p) { (Microsoft.PowerShell.Utility\Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function Assert-KcacheIoNonReparsePath([string]$p) {
    $item=Get-Item -LiteralPath $p -Force
    if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'REPARSE_POINT_DENIED'}
}
function Get-KcacheIoFullPath([string]$p) { [IO.Path]::GetFullPath($p) }
function Get-KcacheIoOwnedScheduledTask([string]$name,[string]$app,[string]$work) {
    $t=Get-ScheduledTask -TaskName $name -TaskPath '\' -ErrorAction SilentlyContinue
    if($t){
        if(@($t.Actions).Count -ne 1 -or $t.Actions[0].Execute -cne $app -or $t.Actions[0].Arguments -cne '--self-fixtures' -or $t.Actions[0].WorkingDirectory -cne $work){
            throw 'TASK_IDENTITY_DENIED'
        }
    }
    return $t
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
Write-Host 'KCACHE_IO_V2_AMD64_REQUIRED_IMPORTS_OK'
$exeHash=Get-KcacheIoFileSha256 $built
if($exeHash -cnotmatch '^[0-9a-f]{64}$'){throw 'BUILT_EXE_DIGEST_INVALID'}
Write-Host 'KCACHE_IO_V2_BUILD_EXE_HASH_OK'
$id='kcache-win32-io-'+$env:GITHUB_RUN_ID
$stage=Get-KcacheIoFullPath (Join-Path $env:ProgramData $id)
$work=Join-Path $stage 'work'
$app=Join-Path $stage 'kcache-winio-self.exe'
$task=$id
$rawPath=Join-Path $work 'fixtures.jsonl'
$created=$false;$registered=$false;$raw=$null
if((Test-Path -LiteralPath $stage) -or (Get-ScheduledTask -TaskName $task -TaskPath '\' -ErrorAction SilentlyContinue)){throw 'LAB_COLLISION'}
try {
    [void](New-Item -Path $stage -ItemType Directory);$created=$true;Assert-KcacheIoNonReparsePath $stage
    & icacls.exe $stage /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX' | Out-Null
    if($LASTEXITCODE){throw 'LAB_ACL_DENIED'}
    [void](New-Item -Path $work -ItemType Directory);Assert-KcacheIoNonReparsePath $work
    & icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M' | Out-Null
    if($LASTEXITCODE){throw 'WORK_ACL_DENIED'}
    [IO.File]::Copy($built,$app,$false);Assert-KcacheIoNonReparsePath $app
    if((Get-KcacheIoFileSha256 $app) -cne $exeHash){throw 'STAGED_EXE_MISMATCH'}
    $action=New-ScheduledTaskAction -Execute $app -Argument '--self-fixtures' -WorkingDirectory $work
    $principal=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
    $limits=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 45) -MultipleInstances IgnoreNew
    Register-ScheduledTask -Action $action -Principal $principal -Settings $limits -TaskName $task -TaskPath '\'|Out-Null
    $registered=$true
    [void](Get-KcacheIoOwnedScheduledTask $task $app $work)
    Start-ScheduledTask -TaskName $task -TaskPath '\'
    Write-Host 'KCACHE_IO_V2_LOCALSERVICE_TASK_STARTED'
    $deadline=[Diagnostics.Stopwatch]::StartNew()
    do {
        Start-Sleep -Milliseconds 750
        $t=Get-KcacheIoOwnedScheduledTask $task $app $work
        if(!$t){throw 'TASK_DISAPPEARED'}
        if($t.State -notin @('Running','Queued') -and (Test-Path -LiteralPath $rawPath -PathType Leaf)){break}
    }while($deadline.Elapsed.TotalSeconds -lt 50)
    $terminal=Get-ScheduledTaskInfo -TaskName $task -TaskPath '\'
    if($t.State -ne 'Ready' -or $terminal.LastTaskResult -ne 0 -or !(Test-Path -LiteralPath $rawPath -PathType Leaf)){throw 'LOCALSERVICE_TASK_FAILED_OR_TIMED_OUT'}
    Assert-KcacheIoNonReparsePath $rawPath
    $rawItem=Get-Item -LiteralPath $rawPath -Force
    if($rawItem.Length -lt 256 -or $rawItem.Length -gt 64000 -or (Test-Path -LiteralPath (Join-Path $work 'kcache-io-disposable-fixture.bin')) -or (Get-KcacheIoFileSha256 $app) -cne $exeHash){throw 'WORKSPACE_OR_EXE_READBACK_DENIED'}
    $raw=[IO.File]::ReadAllText($rawPath,[Text.UTF8Encoding]::new($false,$true))
    Write-Host 'KCACHE_IO_V2_TASK_EXIT_AND_RAW_READY'
} finally {
    if($registered) {
        $owned=Get-KcacheIoOwnedScheduledTask $task $app $work
        if(!$owned){throw 'OWNED_TASK_TEARDOWN_UNCERTAIN'}
        if($owned.State -in @('Running','Queued')){
            Stop-ScheduledTask -TaskName $task -TaskPath '\'
            for($i=0;$i -lt 10;$i++){
                Start-Sleep -Milliseconds 500
                $owned=Get-KcacheIoOwnedScheduledTask $task $app $work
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
            if(@($children|Where-Object {$_.PSIsContainer -or $_.Name -notin @('fixtures.jsonl','kcache-io-disposable-fixture.bin') -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)}).Count){throw 'WORK_CHILDREN_UNEXPECTED'}
            foreach($f in $children){Remove-Item -LiteralPath $f.FullName -Force}
            Remove-Item -LiteralPath $work -Force
        }
        $children=@(Get-ChildItem -LiteralPath $stage -Force)
        if(@($children|Where-Object {$_.PSIsContainer -or $_.Name -cne 'kcache-winio-self.exe' -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)}).Count){throw 'STAGE_CHILDREN_UNEXPECTED'}
        foreach($f in $children){Remove-Item -LiteralPath $f.FullName -Force}
        Remove-Item -LiteralPath $stage -Force
        if(Test-Path -LiteralPath $stage){throw 'STAGE_REMAINS'}
    }
}
if($null -eq $raw){throw 'NO_PROBE_OBSERVATIONS'}
foreach($b in @('RUNNER_OS','RUNNER_ARCH','RUNNER_ENVIRONMENT','ImageVersion')) {
    if([string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable($b))){throw 'RUNNER_LABEL_MISSING'}
}
$meta=[ordered]@{schema='pgextwin.kcache-io-self/v1';repo=$env:GITHUB_REPOSITORY;repoId=$env:GITHUB_REPOSITORY_ID;run=$env:GITHUB_RUN_ID;attempt=$env:GITHUB_RUN_ATTEMPT;ref=$env:GITHUB_REF;commit=$env:GITHUB_SHA;tree=$env:EXPECTED_TREE;runner='windows-2022';runnerImageVersion=$env:ImageVersion;msvc=$env:VCToolsVersion;sdk=$env:WindowsSDKVersion.TrimEnd('\');exeSha256=$exeHash;sourceSha256=(Get-KcacheIoFileSha256 $source);preflight=$form;machine='AMD64/PE32+';linkImports=@('GetProcessIoCounters','GetProcessTimes','QueryProcessCycleTime','GetTokenInformation');lifecycle=@{taskRemoved=$true;processExited=$true;workspaceRemoved=$true};productAcceptance=$false;legacySqlUnchanged=$true;etwExecuted=$false;postgresExecuted=$false;additionalChargeVerified=$false}
[IO.File]::WriteAllText("$base/ci-io-meta.json",($meta|ConvertTo-Json -Depth 6 -Compress),[Text.UTF8Encoding]::new($false))
if(Test-Path -LiteralPath "$base/ci-receipt"){throw 'RECEIPT_COLLISION'}
[void](New-Item -Path "$base/ci-receipt" -ItemType Directory)
$raw | python -B "$PSScriptRoot/receipt.py" "$base/ci-io-meta.json" "$base/ci-receipt/readback.json"
if($LASTEXITCODE){throw 'OBSERVATIONS_READBACK_DENIED'}
