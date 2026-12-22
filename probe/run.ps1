Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$false
function Hash-Exact([string]$Path){return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()}
$runId=$env:GITHUB_RUN_ID
if($runId -cnotmatch '^[1-9][0-9]{5,14}$' -or
   $env:GITHUB_RUN_ATTEMPT -cne '1' -or $env:GITHUB_REPOSITORY_ID -cne '1504524330' -or
   $env:GITHUB_REF -cne 'refs/heads/rehearsal/verify-system-stats-os-api-only-v3'){throw 'DENIED: runner context'}
$task='pgextwin-osapi-'+$runId+'-'+[Guid]::NewGuid().ToString('N')
$base=Join-Path $env:ProgramData $task
$build=Join-Path $env:RUNNER_TEMP ($task+'-build')
$out=Join-Path $env:GITHUB_WORKSPACE 'osapi-receipt'
$childJson=$null; $compilerDigest=$null; $binaryDigest=$null; $clean=$false; $createdBase=$false; $createdBuild=$false; $registered=$false
$staged=Join-Path $base 'host_api_probe.exe'
$work=Join-Path $base 'work'
$childPath=Join-Path $work 'osapi.json'
$state=$null
if((Test-Path -LiteralPath $base) -or (Test-Path -LiteralPath $build) -or (Test-Path -LiteralPath $out) -or
   (Get-ScheduledTask -TaskName $task -TaskPath '\' -ErrorAction SilentlyContinue)){throw 'DENIED: fixed workspace collision'}
try {
  [void](New-Item -ItemType Directory -Path $build); $createdBuild=$true
  $vswhere=Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
  $vs=@(& $vswhere -latest -products '*' -version '[18.0,19.0)' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath)
  if($LASTEXITCODE -ne 0 -or $vs.Count -ne 1 -or !(Test-Path -LiteralPath $vs[0] -PathType Container)){throw 'DENIED: VS2026 x64 toolchain not unique'}
  $vsTool=(Get-Content -Raw -LiteralPath (Join-Path $vs[0] 'VC\Auxiliary\Build\Microsoft.VCToolsVersion.default.txt')).Trim()
  if($vsTool -cnotmatch '^14[.][0-9]+[.][0-9]+$'){throw 'DENIED: compiler path'}
  $clPath=Join-Path $vs[0] "VC\Tools\MSVC\$vsTool\bin\Hostx64\x64\cl.exe"
  $dumpbin=Join-Path $vs[0] "VC\Tools\MSVC\$vsTool\bin\Hostx64\x64\dumpbin.exe"
  $compilerDigest=Hash-Exact $clPath
  if([string]::IsNullOrWhiteSpace($env:ProgramFiles) -or [string]::IsNullOrWhiteSpace($env:RUNNER_TOOL_CACHE)){
    throw 'DENIED: standard runner tool roots absent'
  }
  [string]$cmake=Join-Path $env:ProgramFiles 'CMake\bin\cmake.exe'
  [string]$python=Join-Path $env:RUNNER_TOOL_CACHE 'Python\3.12.10\x64\python.exe'
  foreach($knownTool in @($cmake,$python)){
    if(![IO.Path]::IsPathFullyQualified($knownTool) -or !(Test-Path -LiteralPath $knownTool -PathType Leaf)){
      throw 'DENIED: pinned runner executable path unavailable; no PATH fallback'
    }
  }
  $pythonIdentity=@(& $python -I -c 'import struct,sys;print("%d.%d.%d %d" % (*sys.version_info[:3],struct.calcsize("P")*8))')
  if($LASTEXITCODE -ne 0 -or $pythonIdentity.Count -ne 1 -or $pythonIdentity[0] -cne '3.12.10 64'){
    throw 'DENIED: runner Python version or pointer width differs'
  }
  $cmakeDigest=Hash-Exact $cmake
  $pythonDigest=Hash-Exact $python
  $versionOutput=@(& $cmake --version)
  if($LASTEXITCODE -ne 0 -or $versionOutput.Count -lt 1 -or
     $versionOutput[0] -cnotmatch '^cmake version ([0-9]+[.][0-9]+[.][0-9]+)'){
    throw 'DENIED: invalid local CMake version'
  }
  if([version]$Matches[1] -lt [version]'4.2.0'){throw 'DENIED: VS2026 generator needs CMake 4.2 or newer'}
  & $cmake -S $PSScriptRoot -B $build -G 'Visual Studio 18 2026' -A x64 -T 'v145,host=x64' "-DCMAKE_GENERATOR_INSTANCE=$($vs[0])"
  if($LASTEXITCODE -ne 0){throw 'DENIED: configure failed'}
  $cached=Get-Content -Raw -LiteralPath (Join-Path $build 'CMakeCache.txt')
  $generated=Get-Content -Raw -LiteralPath (Join-Path $build 'host_api_probe.vcxproj')
  if($cached -notmatch '(?m)^CMAKE_GENERATOR_PLATFORM:INTERNAL=x64\s*$' -or $generated -notmatch '<PlatformToolset>v145</PlatformToolset>'){throw 'DENIED: build tool target not verified'}
  $compilerMetadata=@(Get-ChildItem -LiteralPath (Join-Path $build 'CMakeFiles') -Filter CMakeCCompiler.cmake -File -Recurse)
  if($compilerMetadata.Count -ne 1){throw 'DENIED: configured C compiler file not unique'}
  $selected=Get-Content -Raw -LiteralPath $compilerMetadata[0].FullName
  if($selected -notmatch '(?m)^set\(CMAKE_C_COMPILER "([^"]+)"\)\s*$'){
    throw 'DENIED: configured C compiler path not present'
  }
  $selectedCl=[IO.Path]::GetFullPath($Matches[1].Replace('/','\'))
  if($selectedCl -ine [IO.Path]::GetFullPath($clPath) -or (Hash-Exact $selectedCl) -cne $compilerDigest){
    throw 'DENIED: configured compiler differs from selected Visual Studio x64'
  }
  & $cmake --build $build --config Release --target host_api_probe
  if($LASTEXITCODE -ne 0){throw 'DENIED: MSVC compile/link failed'}
  $exe=Join-Path $build 'Release\host_api_probe.exe'
  $headers=(& $dumpbin /headers $exe) -join "`n"
  if($LASTEXITCODE -ne 0 -or $headers -notmatch '(?im)^\s*8664\s+machine \(x64\)'){throw 'DENIED: compiled binary is not AMD64'}
  $binaryDigest=Hash-Exact $exe
  [void](New-Item -ItemType Directory -Path $base); $createdBase=$true
  $acl=Join-Path $env:SystemRoot 'System32\icacls.exe'
  & $acl $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null
  if($LASTEXITCODE -ne 0){throw 'DENIED: private scratch ACL failed'}
  [void](New-Item -ItemType Directory -Path $work)
  & $acl $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null
  if($LASTEXITCODE -ne 0){throw 'DENIED: child output ACL failed'}
  [IO.File]::Copy($exe,$staged,$false)
  if((Hash-Exact $staged) -cne $binaryDigest){throw 'DENIED: staged binary differs'}
  $action=New-ScheduledTaskAction -Execute $staged -Argument ('"'+$childPath+'"') -WorkingDirectory $work
  $principal=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
  $settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 45) -MultipleInstances IgnoreNew
  Register-ScheduledTask -TaskName $task -TaskPath '\' -Action $action -Principal $principal -Settings $settings|Out-Null
  $registered=$true
  Start-ScheduledTask -TaskName $task -TaskPath '\'
  $deadline=[Diagnostics.Stopwatch]::StartNew()
  do {
    Start-Sleep -Milliseconds 500
    $state=(Get-ScheduledTask -TaskName $task -TaskPath '\').State
    if($state -notin @('Running','Queued') -and (Test-Path -LiteralPath $childPath -PathType Leaf)){break}
  } while($deadline.Elapsed.TotalSeconds -lt 35)
  $info=Get-ScheduledTaskInfo -TaskName $task -TaskPath '\'
  if($state -in @('Running','Queued') -or $info.LastTaskResult -ne 0 -or
     !(Test-Path -LiteralPath $childPath -PathType Leaf) -or (Get-Item -LiteralPath $childPath).Length -gt 4096){
    throw ('DENIED: bounded standard-account observation failed, task exit='+$info.LastTaskResult)
  }
  $childJson=Get-Content -Raw -LiteralPath $childPath|ConvertFrom-Json -AsHashtable
  if((Hash-Exact $staged) -cne $binaryDigest -or (Hash-Exact $clPath) -cne $compilerDigest){throw 'DENIED: input rotated'}
}finally{
  if($registered){
    $current=Get-ScheduledTask -TaskName $task -TaskPath '\' -ErrorAction SilentlyContinue
    if($current -and $current.State -in @('Running','Queued')){
      Stop-ScheduledTask -TaskName $task -TaskPath '\'
      for($i=0;$i -lt 12;$i++){
        Start-Sleep -Milliseconds 500
        $current=Get-ScheduledTask -TaskName $task -TaskPath '\' -ErrorAction SilentlyContinue
        if(!$current -or $current.State -notin @('Running','Queued')){break}
      }
    }
    if($current -and $current.State -in @('Running','Queued')){throw 'DENIED: no owned task termination, scratch retained'}
    Unregister-ScheduledTask -TaskName $task -TaskPath '\' -Confirm:$false
    $registered=$false
  }
  if($createdBase){Remove-Item -LiteralPath $base -Recurse -Force}
  if($createdBuild){Remove-Item -LiteralPath $build -Recurse -Force}
  $clean=!(Test-Path -LiteralPath $base) -and !(Test-Path -LiteralPath $build) -and !(Get-ScheduledTask -TaskName $task -TaskPath '\' -ErrorAction SilentlyContinue)
}
if(!$clean -or !$childJson){throw 'DENIED: missing clean observation'}
[void](New-Item -ItemType Directory -Path $out)
$r=[ordered]@{
  schema='pgextwin.system-stats-windows-host-api-diagnostic/v1'; scope='WINDOWS_OS_API_ONLY';
  repo=$env:GITHUB_REPOSITORY; repoId='1504524330'; run=$runId; attempt=1;
  head=$env:GITHUB_SHA; ref=$env:GITHUB_REF; arch='x64'; probeBinarySha256=$binaryDigest; selectedCompilerSha256=$compilerDigest;
  sourceSha256=(Hash-Exact (Join-Path $PSScriptRoot 'host-api-probe.c'));
  taskRemoved=$true; scratchRemoved=$true; productAcceptance=$false; extensionLoaded=$false; noOtherProcessMonitoring=$true;
  metrics=$childJson
}
$result=Join-Path $out 'readback.json'
[IO.File]::WriteAllText($result,($r|ConvertTo-Json -Depth 8),[Text.UTF8Encoding]::new($false))
if((Hash-Exact $python) -cne $pythonDigest -or (Hash-Exact $cmake) -cne $cmakeDigest){throw 'DENIED: runner tool executable rotated'}
& $python -I (Join-Path $PSScriptRoot 'verify-readback.py') $result --run $runId --head $env:GITHUB_SHA --source-sha $r.sourceSha256
if($LASTEXITCODE -ne 0){throw 'DENIED: receipt failure'}
