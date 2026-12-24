$ErrorActionPreference='Stop'
$repo=(Resolve-Path "$PSScriptRoot\..").Path
$p=Get-Content "$PSScriptRoot\pins.json" -Raw|ConvertFrom-Json
$l=Get-Content "$PSScriptRoot\lane.json" -Raw|ConvertFrom-Json
$s=$p.sdk.([string]$l.major)
$name="pgextwin-semver-$env:GITHUB_RUN_ID";$base="C:\ProgramData\$name";$w="$base\work"
if($env:GITHUB_RUN_ID -notmatch '^[0-9]{6,16}$' -or (Test-Path $base) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)){throw 'scratch not fresh'}
if($env:GITHUB_REF_NAME -cne $l.ref -or $env:SV_EXT -cne $l.scope -or $env:SV_EXPECTED -cne $env:GITHUB_SHA){throw 'identity mismatch'}
$x=$env:SV_PREFLIGHT.Split(':'); $epoch=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
if($x.Count -ne 5 -or $x[0] -cne 'semver-v5' -or $x[1] -cne $l.scope -or $x[2] -cne $env:GITHUB_SHA -or $x[3] -cne $s.sha256 -or $x[4] -notmatch '^\d{10}$' -or $epoch-[long]$x[4] -notin (0..900)){throw 'DENY stale or mismatched preflight receipt'}
function hashcheck($path,$hash,$bytes){
 $name=[IO.Path]::GetFileName($path)
 if(!(Test-Path -LiteralPath $path -PathType Leaf)){throw "pin missing: $name"}
 $actualBytes=(Get-Item -LiteralPath $path).Length
 $actualSHA=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
 if(($null -ne $bytes -and $actualBytes -ne $bytes) -or $actualSHA -ine $hash){throw "pin mismatch: $name actualBytes=$actualBytes actualSHA256=$actualSHA expectedBytes=$bytes expectedSHA256=$hash"}
}
$owned=$false;$task=$false
function Read-Evidence([string]$file){
 if((Test-Path -LiteralPath $file -PathType Leaf) -and (Get-Item -LiteralPath $file).Length -le 131072){try{Get-Content -LiteralPath $file -Raw|ConvertFrom-Json}catch{}}
}
function Tail-Own([string]$file){
 if(Test-Path -LiteralPath $file -PathType Leaf){$t=(Get-Content -LiteralPath $file -Tail 12|Out-String);if($t.Length -gt 4096){$t=$t.Substring($t.Length-4096)};return $t}
}
function Own-Procs {
 @(Get-CimInstance Win32_Process -Filter "Name='postgres.exe' OR Name='pg_ctl.exe' OR Name='initdb.exe' OR Name='psql.exe' OR Name='pg_regress.exe'"|Where-Object {$_.ExecutablePath -and $_.ExecutablePath.StartsWith("$base\pgsql\",[StringComparison]::OrdinalIgnoreCase)}|ForEach-Object {@{name=$_.Name;pid=$_.ProcessId;path=$_.ExecutablePath}})
}
function Task-Facts{
 $ti=Get-ScheduledTaskInfo -TaskName $name
 return [ordered]@{state=[string](Get-ScheduledTask -TaskName $name).State;lastTaskResult=[string]$ti.LastTaskResult;lastRunTime=$ti.LastRunTime.ToString('o')}
}
$r=[ordered]@{run=$env:GITHUB_RUN_ID;attempt=1;commit=$env:GITHUB_SHA;ref=$l.ref;pg=$s.release;phase='STAGE';ok=$false;productAcceptance=$false;redistribution=$false}
try{
 New-Item -ItemType Directory -Path $base|Out-Null;$owned=$true
 & icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null;if($LASTEXITCODE){throw 'stage ACL'}
 New-Item -ItemType Directory -Path $w|Out-Null
 & icacls.exe $w /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null;if($LASTEXITCODE){throw 'work ACL'}
 $up="$base\upstream";Copy-Item "$repo\upstream" $up -Recurse;Copy-Item "$repo\ci" "$base\ci" -Recurse;Copy-Item "$repo\extensions\semver\tests\smoke.sql" "$base\ci\smoke.sql"
 hashcheck "$up\src\semver.c" $p.after $null
 hashcheck "$repo\overlay\semver-0.43.0-msvc.patch" $p.patchSha $null
 hashcheck $p.diff.path $p.diff.sha256 $p.diff.bytes
 $r.phase='SDK'
 & curl.exe --silent --show-error --fail --proto '=https' --tlsv1.2 --max-time 210 --output "$base\sdk.zip" $s.url
 if($LASTEXITCODE){throw 'official temporary GET failed'}
 hashcheck "$base\sdk.zip" $s.sha256 $s.bytes
 [IO.Compression.ZipFile]::ExtractToDirectory("$base\sdk.zip",$base)
 Remove-Item -LiteralPath "$base\sdk.zip" -Force
 hashcheck "$base\pgsql\bin\psql.exe" $s.psql.sha256 $s.psql.bytes; hashcheck (Join-Path $base $s.regress.path) $s.regress.sha256 $s.regress.bytes
 $r.sdkSha256=$s.sha256;$r.regressSha256=$s.regress.sha256;$r.phase='BUILD_MSVC'
 & "$repo\extensions\semver\adapter.ps1" -PgRoot "$base\pgsql" -UpstreamDir $up -BuildOutputDir "$base\build" -PostgreSqlMajor $l.major
 $dll="$base\build\semver.dll";$h=(Get-FileHash $dll).Hash.ToLowerInvariant()
 $b=[IO.File]::ReadAllBytes($dll);$q=[BitConverter]::ToInt32($b,0x3c);if([BitConverter]::ToUInt32($b,$q) -ne 0x4550 -or [BitConverter]::ToUInt16($b,$q+4) -ne 0x8664){throw 'not AMD64'}
 $r.declaredExportsChecked=57;$r.builtDllSha256=$h
 $spec=(Get-Content "$repo\extensions\semver\extension.json" -Raw|ConvertFrom-Json)
 $updates=@(Get-ChildItem "$up\sql\semver--*.sql" -File);if($updates.Count -ne 24 -or @(Compare-Object @($updates.Name) @($spec.packaging.files[3].requiredMatches)).Count){throw 'wrong upgrade SQL files'}
 $share="$base\pgsql\share\extension"
 Copy-Item $dll "$base\pgsql\lib\semver.dll";hashcheck "$base\pgsql\lib\semver.dll" $h $null
 Copy-Item "$up\semver.control" $share;Copy-Item "$base\build\semver--0.43.0.sql" $share;foreach($f in $updates){Copy-Item $f.FullName $share}
 $r.phase='LOCALSERVICE'
 $pw=(Get-Command pwsh.exe -CommandType Application|Select-Object -First 1).Source
 $py=(Get-Command python.exe -CommandType Application|Select-Object -First 1).Source
 [IO.File]::WriteAllText("$base\ci\host.json",(@{pwsh=$pw;python=$py}|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
 $a=New-ScheduledTaskAction -Execute $py -Argument ('-I -B "'+$base+'\ci\launcher.py" "'+$base+'"') -WorkingDirectory $w
 $pr=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 Register-ScheduledTask -TaskName $name -Action $a -Principal $pr -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 8))|Out-Null;$task=$true
 Start-ScheduledTask -TaskName $name;$sw=[Diagnostics.Stopwatch]::StartNew()
 do{
  Start-Sleep -Seconds 2;$tf=Task-Facts;$r.task=$tf
  $entry=Test-Path -LiteralPath "$w\launcher-entered.json" -PathType Leaf
  $active=$tf.state -in 'Queued','Running'
  if($entry -and !$active){break}
  if($sw.Elapsed.TotalSeconds -ge 45 -and !$entry){throw 'LOCALSERVICE_ENTRY_NOT_OBSERVED'}
 }while($sw.Elapsed.TotalSeconds -lt 485)
 if($active){throw 'LOCALSERVICE_ACTIVE_TIMEOUT'}
 if(!(Test-Path -LiteralPath "$w\worker.json" -PathType Leaf)){throw 'LOCALSERVICE_EXIT_WITHOUT_WORKER_RECEIPT'}
 $exitFact=Read-Evidence "$w\launcher-exit.json"
 if($null -eq $exitFact -or $exitFact.childStarted -ne $true -or $exitFact.exitCode -ne 0 -or $r.task.lastTaskResult -cne '0'){throw 'LOCALSERVICE_CHILD_FAILED_OR_RECEIPT_INCOMPLETE'}
 $r.worker=Get-Content "$w\worker.json" -Raw|ConvertFrom-Json
 if(!$r.worker.ok -or !$r.worker.normalShutdown -or $r.worker.module.sha256 -cne $h){throw 'worker did not pass; see receipt'}
 $r.phase='DONE';$r.ok=$true
}catch{$r.error=$_.Exception.Message;$r.errorId=$_.FullyQualifiedErrorId;$r.errorLine=$_.InvocationInfo.ScriptLineNumber;Write-Host "Failure at $($r.phase): $($r.error)"}
finally{
 try{
 if($task){
  try{
   $r.task=Task-Facts
   $r.launcherEntered=Read-Evidence "$w\launcher-entered.json"
   $r.launcherChild=Read-Evidence "$w\launcher-child.json"
   $r.launcherExit=Read-Evidence "$w\launcher-exit.json"
   $r.workerLastPhase=Read-Evidence "$w\worker-phase.json"
   $r.serverLaunched=Read-Evidence "$w\server-launched.json"
   $r.serverOwner=Read-Evidence "$w\server-owner.json"
   $r.serverReady=Read-Evidence "$w\server-ready.json"
   $r.serverStopped=Read-Evidence "$w\server-stopped.json"
   $r.moduleProgress=Read-Evidence "$w\module-progress.json"
   $r.moduleError=Read-Evidence "$w\module-error.json"
   if(!$r.Contains('worker')){$r.worker=Read-Evidence "$w\worker.json"}
   $r.launcherStdoutTail=Tail-Own "$w\launcher.stdout"
   $r.launcherStderrTail=Tail-Own "$w\launcher.stderr"
   if(!$r.ok){$r.moduleLogTails=[ordered]@{};foreach($f in @('moduleprobe.log','module-psql.stderr','module-first.stderr','module-second.stderr')){
     if(Test-Path -LiteralPath "$w\$f" -PathType Leaf){$r.moduleLogTails[$f]=Tail-Own "$w\$f"}
   }}
   if($null -eq $r.worker){
    $r.lastLogTails=[ordered]@{}
    foreach($f in @('init.log','start.log','server.log','server-helper-start.log','server-helper-stop.log','smoke.log','boundary.log','load.log','regress.log','stop.log')){
      if(Test-Path -LiteralPath "$w\$f" -PathType Leaf){$r.lastLogTails[$f]=Tail-Own "$w\$f"}
    }
   }
  }catch{$r.observationError=$_.Exception.Message}
  try{$r.ownedProcessesBeforeCleanup=@(Own-Procs)}catch{$r.processObservationError=$_.Exception.Message}
  if((Get-ScheduledTask -TaskName $name).State -in 'Running','Queued'){Stop-ScheduledTask -TaskName $name;Start-Sleep -Seconds 2}
  $r.finalTaskState=[string](Get-ScheduledTask -TaskName $name).State
  if($r.finalTaskState -in 'Running','Queued'){throw 'owned scheduled task remains active'}
  Unregister-ScheduledTask -TaskName $name -Confirm:$false
 }
 $live=@(Own-Procs);$r.ownedProcessesAfterCleanup=$live
 $r.postmasterPidFilePresent=Test-Path -LiteralPath "$w\db\postmaster.pid"
 if($owned -and !$live.Count -and !$r.postmasterPidFilePresent){Remove-Item -LiteralPath $base -Recurse -Force}
 $r.cleaned=(!(Test-Path $base) -and !(Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue))
 }catch{$r.cleaned=$false;$r.cleanupError=$_.Exception.Message}
 if($r.ok -and $r.cleaned){$r.status='DIAGNOSTIC_PASS'}
 elseif($r.phase -notin @('BUILD_MSVC','LOCALSERVICE','DONE')){$r.status='HOLD_NOT_RUN'}
 elseif($r.phase -eq 'BUILD_MSVC'){$r.status='BUILD_FAILED'}
 elseif($null -ne $r.launcherExit -and $r.launcherExit.childStarted -eq $false){$r.status='HOLD_NOT_RUN'}
 elseif($null -ne $r.worker -and $r.worker.ok -eq $false){
   if($r.worker.phase -in @('TOKEN','INITDB','LOCALSERVER_START')){$r.status='HOLD_NOT_RUN'}
   elseif($r.worker.suiteStarted -eq $true){$r.status='SUITE_OR_LAUNCH_FAILED'}
   else{$r.status='PRE_SUITE_FAILED'}
 }
 else{$r.status='RUN_EVIDENCE_INCOMPLETE'}
 if(!$r.cleaned){$r.status='CLEANUP_INCOMPLETE';$r.ok=$false}
 New-Item -ItemType Directory -Path "$repo\ci-receipt" -Force|Out-Null;$r|ConvertTo-Json -Depth 10|Set-Content "$repo\ci-receipt\readback.json"
}
if(!$r.ok -or !$r.cleaned){exit 1}
