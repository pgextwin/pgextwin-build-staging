param([Parameter(Mandatory)][ValidateSet(18)][int]$Major)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. "$PSScriptRoot\bounded-native.ps1"
. "$PSScriptRoot\sql-evidence.ps1"
$root=[IO.Path]::GetFullPath("$PSScriptRoot\..")
$ref='refs/heads/rehearsal/verify-pg-stat-kcache-localservice-pg18-v7'
if(-not [OperatingSystem]::IsWindows() -or $env:RUNNER_ARCH -cne 'X64' -or $env:RUNNER_ENVIRONMENT -cne 'github-hosted' -or
   $env:GITHUB_REPOSITORY -cne 'pgextwin/pgextwin-build-staging' -or $env:GITHUB_REPOSITORY_ID -cne '1504524330' -or $env:GITHUB_REF -cne $ref -or $env:GITHUB_EVENT_NAME -cne 'workflow_dispatch' -or $env:GITHUB_RUN_ATTEMPT -cne '1' -or $env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{5,14}$'){throw 'Unexpected diagnostic context'}
$pin=(Get-Content -LiteralPath "$PSScriptRoot\pg-inputs.json" -Raw | ConvertFrom-Json -AsHashtable)["$Major"]
$vol=Join-Path $env:RUNNER_TEMP ("kcache-ls-v7-$env:GITHUB_RUN_ID-pg$Major")
$out=Join-Path $root 'ci-receipt'
$orig=Join-Path $vol $pin.file
$evidenceDir=Join-Path $root 'ci-diagnostic'
$evidencePath=Join-Path $evidenceDir 'failure-readback.json'
$report=[ordered]@{schema='pgextwin.kcache.public-sql-diagnostics/v1';scope='PG18_CPU_ONLY_DIAGNOSTIC';repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;head=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=$env:GITHUB_RUN_ATTEMPT;major=$Major;productAcceptance=$false;parentStage='PREPARE';result='incomplete';phases=[ordered]@{}}
[void](New-Item -Path $evidenceDir -ItemType Directory)
$script:evidenceWriteFailure=$false
function Save-PublicDiagnostic {
 $body=$report | ConvertTo-Json -Depth 12 -Compress
 if([Text.Encoding]::UTF8.GetByteCount($body) -gt 4096){throw 'Public SQL diagnostic limit'}
 $tmp="$evidencePath.tmp"
 [IO.File]::WriteAllText($tmp,$body,[Text.UTF8Encoding]::new($false))
 [IO.File]::Move($tmp,$evidencePath,$true)
}
function Capture-Diagnostic([string]$scope,[string]$work,[string]$phase,$taskCode,$taskState) {
 # Evidence failure must never prevent safe teardown or yield success.
 try {
  $report.phases[$scope]=Make-KcachePublicScope $work $scope $phase $taskCode $taskState
  Save-PublicDiagnostic
 } catch {
  $script:evidenceWriteFailure=$true
  Write-Host 'KCACHE_PG18_V7 PUBLIC_DIAGNOSTIC_WRITE_FAILED cleanup_continues=true'
 }
}
Save-PublicDiagnostic

function Sha([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function Stage-Status([string]$msg) { Write-Host "KCACHE_PG18_V7 $msg" }
function Verify-SDK([string]$pg) {
 $exact=(Get-Content -LiteralPath "$PSScriptRoot\verified-sdk-members.json" -Raw | ConvertFrom-Json -AsHashtable)["$Major"]
 if($exact.sha256 -cne $pin.sha256 -or $exact.version -cne $pin.version -or $exact.archive -cne $pin.file){throw 'SDK readback not tied to archive'}
 $fixed=@('bin/postgres.exe','bin/pg_config.exe','bin/initdb.exe','bin/pg_ctl.exe','bin/pg_isready.exe','bin/psql.exe','include/server/postgres.h','lib/postgres.lib','lib/pg_stat_statements.dll','share/extension/pg_stat_statements.control',$pin.header)
 $read=[ordered]@{}
 foreach($p in $fixed) {
  $f=Join-Path $pg $p
  if(-not (Test-Path -LiteralPath $f -PathType Leaf)){throw "Required SDK/runtime member missing: $p"}
  $atoms=@($exact.sdkAtoms | Where-Object {$_.path -ceq $p})
  $current=Sha $f
  if($atoms.Count -ne 1 -or $atoms[0].sha256 -cne $current -or $atoms[0].bytes -ne (Get-Item -LiteralPath $f).Length){throw "Official member changed: $p"}
  $read.Add($p,$current)
 }
 return $read
}
function Invoke-Scope([ValidateSet('BASELINE','KCACHE')][string]$scope,[string]$pg,[string]$dll){
 $name="kcache-v7-$env:GITHUB_RUN_ID-pg$Major-$scope"
 $stage=Join-Path $env:ProgramData $name
 $work=Join-Path $stage work
 $stagePg=Join-Path $stage pgsql
 $exe=Join-Path $stagePg bin/postgres.exe
 $data=Join-Path $work data
 $pidFile=Join-Path $data postmaster.pid
 if((Test-Path -LiteralPath $stage) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)){throw 'Refusing existing local job/workspace'}
 [void](New-Item -ItemType Directory -Path $stage)
 $registered=$false;$cleanup=$false;$res=$null;$stageHash=$null;$before='ENTRY';$last=$null;$state='Unknown'
 try{
  & icacls.exe $stage /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX' | Out-Null
  if($LASTEXITCODE){throw 'Stage ACL error'}
  [void](New-Item -ItemType Directory -Path $work)
  & icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M' | Out-Null
  if($LASTEXITCODE){throw 'Work ACL error'}
  Copy-Item -LiteralPath $pg -Destination $stagePg -Recurse
  if((Sha $exe) -cne (Sha "$pg\bin\postgres.exe")){throw 'Staged postgres executable changed'}
  if(Test-Path -LiteralPath "$stagePg\lib\pg_stat_kcache.dll"){throw 'Stock archive unexpectedly contains pg_stat_kcache'}
  if($scope -ceq 'KCACHE') {
   Copy-Item -LiteralPath $dll -Destination "$stagePg\lib\pg_stat_kcache.dll"
   $stageHash=Sha "$stagePg\lib\pg_stat_kcache.dll"
   if($stageHash -cne (Sha $dll)){throw 'Staged DLL changed'}
   $extDir=Join-Path $root upstream
   foreach($p in @('pg_stat_kcache.control','pg_stat_kcache--2.3.2.sql')){
    $from=Join-Path $extDir $p
    $to=Join-Path "$stagePg\share\extension" $p
    if(Test-Path -LiteralPath $to){throw 'Stock archive unexpectedly contains extension SQL/control'}
    Copy-Item -LiteralPath $from -Destination $to
    if((Sha $to) -cne (Sha $from)){throw 'Staged SQL/control changed'}
   }
  }
  foreach($s in @('kcache-child.ps1','localservice-token.cs','bounded-native.ps1','sql-evidence.ps1','functional-traced.sql')){Copy-Item -LiteralPath (Join-Path $PSScriptRoot $s) -Destination $stage}
  Write-AtomicJson "$stage\scope.json" @{scope=$scope;major=$Major;version=$pin.version;serverVersionNum=$pin.serverVersionNum}
  $action=New-ScheduledTaskAction -Execute (Get-Command pwsh.exe).Source -Argument ('-NoProfile -NonInteractive -File "'+$stage+'\kcache-child.ps1"') -WorkingDirectory $work
  $principal=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
  $settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 5) -MultipleInstances IgnoreNew
  Register-ScheduledTask -Action $action -Principal $principal -Settings $settings -TaskName $name | Out-Null
  $registered=$true
  Start-ScheduledTask -TaskName $name
  $elapsed=[Diagnostics.Stopwatch]::StartNew();$before='';$seen=$false;$state='Unknown'
  do {
   Start-Sleep -Seconds 2
   $state=(Get-ScheduledTask -TaskName $name).State
   $last=(Get-ScheduledTaskInfo -TaskName $name).LastTaskResult
   $ph=@(Get-ChildItem -LiteralPath $work -File -Filter 'phase-??.json' | Sort-Object Name)
   if($ph.Count -gt 7){throw 'Unexpected child phase count'}
   if($ph.Count -gt 0 -and $ph[-1].Length -le 1024){
    $phase=(Get-Content -LiteralPath $ph[-1].FullName -Raw | ConvertFrom-Json).phase
    if($phase -cnotin @('ENTRY','INITDB','PG_START','PG_READY','SQL','STOP','DONE')){throw 'Invalid bounded child phase'}
    $seen=$true
    if($phase -cne $before){ Stage-Status "pg=$Major scope=$scope phase=$phase state=$state";$before=$phase }
   }
   if(($seen -or $elapsed.Elapsed.TotalSeconds -ge 35) -and $state -notin @('Running','Queued')){break}
  } while($elapsed.Elapsed.TotalSeconds -lt 285)
  if($state -in @('Running','Queued') -or $last -ne 0 -or $before -cne 'DONE' -or -not (Test-Path -LiteralPath "$work\complete.json")) {throw "Scoped task failed or timed out: $scope phase=$before state=$state code=$last"}
  $ev=Get-Content -LiteralPath "$work\complete.json" -Raw | ConvertFrom-Json
  if($ev.scope -cne $scope -or $ev.major -ne $Major -or $ev.sid -cne 'S-1-5-19' -or $ev.postgresSid -cne 'S-1-5-19' -or $ev.elevated -cne $false -or $ev.postgresElevated -cne $false -or $ev.sql -cne $true -or $ev.stopped -cne $true -or $ev.pass -cne $true){throw 'Scoped receipt mismatch'}
  foreach($token in @('SHELL','POSTGRES_START','POSTGRES_READY')){
   $evp=Get-Content -LiteralPath "$work\token-$token.json" -Raw | ConvertFrom-Json
   if($evp.step -cne $token -or $evp.passed -cne $true -or $evp.apiStage -cne 'VERIFIED' -or $evp.win32 -ne 0 -or $evp.processExited -cne $false){throw 'Scoped token evidence failed'}
  }
  $owned=Get-Content -LiteralPath "$work\owned.json" -Raw | ConvertFrom-Json
  $p=Get-Process -Id $owned.pid -ErrorAction SilentlyContinue
  if(($p -and $p.StartTime.ToUniversalTime().ToString('o') -ceq $owned.startedUtc) -or (Test-Path -LiteralPath $pidFile)){throw 'Owned PG is still present'}
  $res=[ordered]@{taskRemoved=$false;workspaceRemoved=$false;scope=$scope;sid=$ev.sid;postgresSid=$ev.postgresSid;elevated=$false;postgresElevated=$false;tokenEvidence=@('SHELL','POSTGRES_START','POSTGRES_READY');sql=$true;stopped=$true;dllSHA256=$stageHash}
 } finally {
  Capture-Diagnostic $scope $work $before $last ([string]$state)
  if($registered -and (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)){
   $state=(Get-ScheduledTask -TaskName $name).State
   if($state -in @('Running','Queued')){
    Stop-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    $stop=[Diagnostics.Stopwatch]::StartNew()
    do{Start-Sleep -Milliseconds 800;$state=(Get-ScheduledTask -TaskName $name).State}while($state -in @('Running','Queued') -and $stop.Elapsed.TotalSeconds -lt 10)
   }
   if($state -notin @('Running','Queued')){Unregister-ScheduledTask -TaskName $name -Confirm:$false}
  }
  Capture-Diagnostic $scope $work $before $last ([string]$state)
  if($report.phases.Contains($scope)){
   $boundedJson=$report.phases[$scope] | ConvertTo-Json -Depth 9 -Compress
   Stage-Status "pg=$Major safe_child_readback=$boundedJson"
  }
  $cleanup=-not (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)
  if($cleanup -and (Test-Path -LiteralPath "$work\owned.json")){
   $o=Get-Content -LiteralPath "$work\owned.json" -Raw | ConvertFrom-Json
   $p=Get-Process -Id $o.pid -ErrorAction SilentlyContinue
   if($p -and $p.StartTime.ToUniversalTime().ToString('o') -ceq $o.startedUtc){
    if(Test-Path -LiteralPath $pidFile){
     try{
      $vals=[IO.File]::ReadAllLines($pidFile)
      if($vals.Count -ge 2 -and [int]$vals[0] -eq $p.Id -and [IO.Path]::GetFullPath($vals[1]) -ieq [IO.Path]::GetFullPath($data) -and $p.Path -ieq $exe){
       [void](Invoke-LimitedNative "$stagePg\bin\pg_ctl.exe" @('-D',$data,'-m','fast','-t','12','-w','stop') 16 'OWNED_PARENT_CLEANUP')
      }
     }catch{Stage-Status "pg=$Major scope=$scope fallback_unverified=true"}
    }
    # Parent fallback is cleanup only; it never converts a failure into a pass.
    if(-not $p.HasExited){$cleanup=$false}
   }
  }
  if($cleanup -and -not (Test-Path -LiteralPath $pidFile)){Remove-Item -LiteralPath $stage -Recurse -Force}
 }
 if(-not $cleanup -or (Test-Path -LiteralPath $stage) -or $null -eq $res){throw 'Task/owned PG/workspace removal not verified'}
 if($script:evidenceWriteFailure){throw 'Required SQL diagnostic was not safely persisted'}
 $res.taskRemoved=$true;$res.workspaceRemoved=$true
 return $res
}
if(Test-Path -LiteralPath $vol){throw 'Refusing existing input root'}
[void](New-Item -Path $vol -ItemType Directory)
try {
 $url='https://get.enterprisedb.com/postgresql/'+$pin.file
 Invoke-WebRequest -Uri $url -OutFile $orig -MaximumRedirection 0 -TimeoutSec 240
 if((Get-Item -LiteralPath $orig).Length -ne $pin.bytes -or (Sha $orig) -cne $pin.sha256){throw 'Official EDB ZIP differs from immutable input'}
 Expand-Archive -LiteralPath $orig -DestinationPath "$vol\edb"
 $pg=Join-Path $vol 'edb/pgsql'
 $sdk=Verify-SDK $pg
 $report.parentStage='BASELINE';Save-PublicDiagnostic
 $baseline=Invoke-Scope 'BASELINE' $pg ''
 Stage-Status "pg=$Major baseline=verified"
 $report.parentStage='NATIVE_BUILD';Save-PublicDiagnostic
 $build=Join-Path $vol build
 & "$root\extensions\pg_stat_kcache\adapter.ps1" -PgRoot $pg -UpstreamDir "$root\upstream" -BuildOutputDir $build -PostgreSqlMajor $Major | Out-Host
 $dll=Join-Path $build 'pg_stat_kcache.dll'
 if(-not (Test-Path -LiteralPath $dll -PathType Leaf)){throw 'Native build produced no target DLL'}
 $report.parentStage='KCACHE';Save-PublicDiagnostic
 $smoke=Invoke-Scope 'KCACHE' $pg $dll
 $readback=[ordered]@{schema='pgextwin.kcache.localservice-diagnostic/v2';scope='PG18_CPU_ONLY_DIAGNOSTIC';productAcceptance=$false;repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;sha=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=$env:GITHUB_RUN_ATTEMPT;major=$Major;version=$pin.version;image=$env:ImageVersion;edbZipSHA256=$pin.sha256;sdk=$sdk;baseline=$baseline;smoke=$smoke;cpuPositive=$true;ioNotMeasured=$true}
} catch {
 $report.result='failed';Save-PublicDiagnostic
 throw
} finally {
 if(Test-Path -LiteralPath $vol){Remove-Item -LiteralPath $vol -Recurse -Force}
}

if(Test-Path -LiteralPath $vol){throw 'Temporary input root survived'}
[void](New-Item -Path $out -ItemType Directory)
Write-AtomicJson "$out\readback.json" $readback
$report.parentStage='COMPLETE';$report.result='passed';Save-PublicDiagnostic
