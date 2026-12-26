param([Parameter(Mandatory)][string]$OwnedSdkRoot,[Parameter(Mandatory)][string]$PinPath,[Parameter(Mandatory)][string]$StagePath,[Parameter(Mandatory)][string]$ResultPath,[Parameter(Mandatory)][int]$Port,[ValidateSet(15,16,17,18,19)][int]$PgMajor=16,[ValidateSet("record","analyze","timeseries","roaring","plpgsql_check","http")][string]$WitnessKind="record",[string]$FixtureRoot="")
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
if($env:GITHUB_REPOSITORY -cne 'pgextwin/private-prep' -or $env:GITHUB_REF -cne 'refs/heads/candidate/final-296-v1' -or $env:GITHUB_RUN_ATTEMPT -cne '1'){throw 'exact private runtime required'}
if($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{6,15}$'){throw 'own job id required'}
if($PgMajor -eq 19 -and $WitnessKind -cnotin @('roaring','plpgsql_check','http')){throw 'PG19 is scoped only to roaring/plpgsql_check/http witness'}
$versions=@{15="15.20";16="16.16";17="17.12";18="18.7";19="19.0"}; $numbers=@{15="150020";16="160016";17="170012";18="180007";19="190000"}
$scope=if($WitnessKind -ceq "plpgsql_check"){"witness-final-plpgsql-check-pg"+($versions[$PgMajor].Replace(".","-"))+"-bounded-v1"}elseif($WitnessKind -ceq "http"){"witness-final-http-pg"+($versions[$PgMajor].Replace(".","-"))+"-bounded-v1"}elseif($WitnessKind -ceq "roaring"){"witness-final-roaringbitmap-pg"+($versions[$PgMajor].Replace(".","-"))+"-bounded-v1"}elseif($WitnessKind -ceq "timeseries"){"witness-final-timeseries-pg"+($versions[$PgMajor].Replace(".","-"))+"-dependency-bridge-v1"}elseif($WitnessKind -ceq "analyze"){"witness-final-pgfr-analyze-pg"+($versions[$PgMajor].Replace(".","-"))+"-dependency-bridge-v1"}else{"witness-final-pgfr-record-pg"+($versions[$PgMajor].Replace(".","-"))+"-bounded-v1"}
$passStatus=if($WitnessKind -ceq "plpgsql_check"){"PASS_PLPGSQL_CHECK_LINT_AND_OWNED_DLL_WITNESS"}elseif($WitnessKind -ceq "http"){"PASS_HTTP_LOOPBACK_9REQ_11API_AND_OWNED_DLL_WITNESS"}elseif($WitnessKind -ceq "roaring"){"PASS_UPSTREAM_REGRESS_3_OF_3_AND_OWNED_LOADED_MODULE_WITNESS"}elseif($WitnessKind -ceq "timeseries"){"PASS_UPSTREAM_REGRESS_1_OF_3_POLICY_A"}elseif($WitnessKind -ceq "analyze"){"PASS_REPRESENTATIVE_PGFR_ANALYZE_REPORTS_AND_LOCKED_DEPENDENCIES"}else{"PASS_REPRESENTATIVE_PGFR_RECORD_SNAPSHOT_CRON_AND_SQL"}
$name="pgextwin-pgfr_$WitnessKind$PgMajor-$env:GITHUB_RUN_ID"
$base=Join-Path $env:ProgramData $name
$work=Join-Path $base 'work'
$out=Split-Path -Parent $ResultPath
if(!(Test-Path -LiteralPath $out -PathType Container) -or (Test-Path -LiteralPath $ResultPath) -or $Port -lt 1024 -or $Port -ge 49152){throw 'fresh private runtime result/declared port required'}
$ruleGroup="$name-egress"
if($base -cnotmatch '^[A-Za-z]:\\[A-Za-z0-9_\\-]+$' -or (Test-Path -LiteralPath $base) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) -or (Get-NetFirewallRule -Group $ruleGroup -ErrorAction SilentlyContinue)){throw 'fresh, owned Windows scratch required'}
$registered=$false;$removed=$false;$baseOwned=$false;$fwOwned=$false;$hardCleanupFailed=$false
# Diagnostic metadata only. Never copy exception messages, arguments, tokens or raw log lines.
$eg=[ordered]@{step='NOT_ENTERED';programIndex=$null;family=$null;checkedRules=0;profiles=@();mismatches=@();actualRangeCount=$null;errorType=$null;errorCategory=$null;sourceLine=$null;cimStatusCode=$null;cimNativeErrorCode=$null}
$stage=$null;$result=$null;$phase='STAGE_ORIGINALS';$preFailure=$false
$launcherStep='OWNED_BASE_CREATE';$launcherFailure=$null;$taskState=$null;$taskLastResult=$null;$enteredObserved=$null;$workerReceiptObserved=$null
try{
 New-Item -ItemType Directory -Path $base|Out-Null;$baseOwned=$true
 $launcherStep='OWNED_BASE_ACL'
 icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null
 if($LASTEXITCODE){throw 'stage ACL'}
 $launcherStep='OWNED_WORK_CREATE'
 New-Item -ItemType Directory -Path $work|Out-Null
 $launcherStep='OWNED_WORK_ACL'
 icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null
 if($LASTEXITCODE){throw 'work ACL'}
 $launcherStep='PYTHON_DISCOVERY'
 $python=(Get-Command python.exe -CommandType Application|Select-Object -First 1).Source
 # The wrapper has verified actual new package tuples and whole same-Run SDK.
 $launcherStep='SDK_PATH_CHECK'
 $sdk=(Resolve-Path -LiteralPath $OwnedSdkRoot).Path
 $expectedSdk=Join-Path $env:RUNNER_TEMP ("pgextwin-single-slot-work-"+$env:GITHUB_RUN_ID+"\pgsql")
 if($sdk -ine $expectedSdk){throw 'owned current Run SDK required'}
 $launcherStep='SDK_COPY'
 Copy-Item -LiteralPath $sdk -Destination (Join-Path $base 'pgsql') -Recurse
 $launcherStep='SDK_ACL_RESET'
 icacls.exe "$base/pgsql" /reset /T /C|Out-Null
 if($LASTEXITCODE){throw 'owned copied SDK ACL reset'}
 $launcherStep='RUNTIME_INPUT_COPY'
 Copy-Item -LiteralPath $PinPath -Destination "$base/pin.json"
 Copy-Item -LiteralPath $StagePath -Destination "$base/staged.json"
 $stage=Get-Content -Raw -LiteralPath "$base/staged.json"|ConvertFrom-Json -AsHashtable
 $pin=Get-Content -Raw -LiteralPath "$base/pin.json"|ConvertFrom-Json -AsHashtable
 if($pin.pgPort -ne $Port){throw 'runtime port pin'}
 if($pin.pgVersion -cne $versions[$PgMajor] -or $pin.serverVersionNum -cne $numbers[$PgMajor]){throw 'runtime version pin'}
 if($WitnessKind -cin @('plpgsql_check','http')){
  Copy-Item -LiteralPath "$PSScriptRoot/token.cs" -Destination $base
  $phRoot=Join-Path $PSScriptRoot '../plpgsql-http-runtime'
  foreach($f in @('probe.py','attest.ps1')){Copy-Item -LiteralPath "$phRoot/$f" -Destination $base}
 }elseif($WitnessKind -ceq 'roaring'){
  Copy-Item -LiteralPath "$PSScriptRoot/token.cs" -Destination $base
  $roarRoot=Join-Path $PSScriptRoot '../roaring-runtime'
  foreach($f in @('probe.py','runner-v2.py','roaring-owned-module-witness.py','attest.ps1')){Copy-Item -LiteralPath "$roarRoot/$f" -Destination $base}
  foreach($f in @('LICENSE','Makefile','sql/roaringbitmap.sql','sql/roaringbitmap64.sql','sql/roaringbitmap_upgrade.sql','expected/roaringbitmap.out','expected/roaringbitmap64.out','expected/roaringbitmap_upgrade.out')){
   $destination=Join-Path "$base/fixtures" $f
   [void][IO.Directory]::CreateDirectory((Split-Path -Parent $destination))
   Copy-Item -LiteralPath (Join-Path "$roarRoot/fixtures" $f) -Destination $destination
  }
 }elseif($WitnessKind -ceq 'timeseries'){
  foreach($f in @('token.cs','attest.ps1')){Copy-Item -LiteralPath "$PSScriptRoot/$f" -Destination $base}
  $tsRoot=Join-Path $PSScriptRoot '../timeseries-runtime'
  $actualFixture=(Resolve-Path -LiteralPath $FixtureRoot).Path
  $expectedFixture=Join-Path (Split-Path -Parent $expectedSdk) 'upstream'
  if($actualFixture -ine $expectedFixture){throw 'owned current Run source required'}
  foreach($f in @('probe.py','runner-v2.py')){Copy-Item -LiteralPath "$tsRoot/$f" -Destination $base}
  foreach($f in @('LICENSE','Makefile','test/sql/basic_usage.sql','test/sql/compression.sql','test/sql/incremental_views.sql','test/expected/basic_usage.out','test/expected/compression.out','test/expected/incremental_views.out')){
   $destination=Join-Path "$base/fixtures" $f
   [void][IO.Directory]::CreateDirectory((Split-Path -Parent $destination))
   Copy-Item -LiteralPath (Join-Path $actualFixture $f) -Destination $destination
  }
 }else{
  foreach($f in @('token.cs','attest.ps1')){Copy-Item -LiteralPath "$PSScriptRoot/$f" -Destination $base}
  $fixtureRoot=if($WitnessKind -ceq 'analyze'){Join-Path $PSScriptRoot '../analyze-runtime'}else{$PSScriptRoot}
  foreach($f in @('probe.py','functional.sql','functional-before-cleanup.sql','functional-cleanup.sql')){Copy-Item -LiteralPath "$fixtureRoot/$f" -Destination $base}
 }
 Copy-Item -LiteralPath "$PSScriptRoot/../reviewed/verify-egress.py" -Destination "$base/verify-egress.py"
 $launcherStep='NETSH_AND_BIND'
 $r=[ordered]@{netshObserved=$false;actualBindObserved=$false;port=$Port}
    $netsh=Join-Path $env:SystemRoot 'System32/netsh.exe'
    $dynamic=(& $netsh interface ipv4 show dynamicport tcp 2>&1|Out-String)
    if($LASTEXITCODE){throw 'NETSH_DYNAMIC'}
    $start=[regex]::Matches($dynamic,'(?im)^\s*Start Port\s*:\s*(\d+)\s*$')
    $count=[regex]::Matches($dynamic,'(?im)^\s*Number of Ports\s*:\s*(\d+)\s*$')
    if($start.Count -ne 1 -or $count.Count -ne 1){throw 'NETSH_DYNAMIC_FORMAT'}
    $a=[int]$start[0].Groups[1].Value;$n=[int]$count[0].Groups[1].Value
    if($a -lt 1 -or $n -lt 1 -or ($a+$n-1) -gt 65535){throw 'DYNAMIC_RANGE_SHAPE'}
    $phase='NETSH_EXCLUDED'
    $excluded=(& $netsh interface ipv4 show excludedportrange protocol=tcp 2>&1|Out-String)
    if($LASTEXITCODE -or $excluded -notmatch '(?i)Start Port\s+End Port' -or $excluded -notmatch '(?i)(?:port exclusion ranges|excluded port ranges)'){throw 'NETSH_EXCLUDED_FORMAT'}
    $pairs=@()
    foreach($line in ($excluded -split "\r?\n")){
        if($line -match '^\s*(\d+)\s+(\d+)\s*(\*)?\s*$'){
            $x=[int]$Matches[1];$y=[int]$Matches[2]
            if($x -lt 1 -or $x -gt $y -or $y -gt 65535){throw 'EXCLUDED_RANGE_SHAPE'}
            $pairs+=@([ordered]@{start=$x;end=$y})
        } elseif($line -match '^\s*\d'){throw 'EXCLUDED_RANGE_UNPARSED_ROW'}
    }
    $r.netshObserved=$true;$r.dynamic=[ordered]@{start=$a;end=($a+$n-1)};$r.excluded=$pairs
    if(($port -ge $a -and $port -le ($a+$n-1)) -or @($pairs|Where-Object {$port -ge $_.start -and $port -le $_.end}).Count){throw 'OBSERVED_PORT_EXCLUDED'}
    $phase='DECLARED_PORT_OCCUPANCY'
    $active=@(Get-NetTCPConnection -ErrorAction Stop|Where-Object {$_.LocalPort -eq $port})
    if($active.Count){throw 'DECLARED_PORT_OCCUPIED'}
    # Owned loopback exclusive bind; no bind(0), no fallback and no external traffic.
    $phase='OWNED_LOOPBACK_BIND'
    $listener=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$port)
    try{$listener.Server.ExclusiveAddressUse=$true;$listener.Start();$r.actualBindObserved=($listener.LocalEndpoint.Port -eq $port)}finally{$listener.Stop()}
    if(!$r.actualBindObserved){throw 'ACTUAL_BIND_NOT_OBSERVED'}
 $stage.runtimePortObservation=$r
 $launcherStep='PWSH_DISCOVERY'
 $pwsh=(Get-Command pwsh.exe -CommandType Application|Select-Object -First 1).Source
 [IO.File]::WriteAllText("$base/pwsh.txt",$pwsh)
 $launcherStep='FIREWALL'
 $phase='ISOLATED_EGRESS'
 $eg.step='PROFILE_QUERY'
 $profiles=@(Get-NetFirewallProfile -PolicyStore ActiveStore -ErrorAction Stop)
 $eg.profiles=@(foreach($p in $profiles){
  [ordered]@{profile=if(([string]$p.Name) -in @('Domain','Private','Public')){[string]$p.Name}else{'OTHER'};enabled=([string]$p.Enabled -eq 'True')}
 })
 $eg.step='PROFILE_CHECK'
 if(!$profiles.Count){throw 'effective firewall profile set empty'}
 $disabled=@($profiles|Where-Object {$_.Enabled -ne 'True'})
 if($disabled.Count){throw 'firewall disabled, cannot prove isolated egress'}
 $eg.step='PREPARE_PROGRAM_LIST'
 $program=@((Join-Path $base 'pgsql\bin\postgres.exe'),(Join-Path $base 'pgsql\bin\psql.exe'),(Join-Path $base 'pgsql\bin\pg_ctl.exe'),(Join-Path $base 'pgsql\bin\initdb.exe'))
 if($WitnessKind -cin @('timeseries','roaring')){
  $regressRelative=if($PgMajor -in @(15,16)){'bin/pg_regress.exe'}else{'lib/pgxs/src/test/regress/pg_regress.exe'}
  $diff='C:/Program Files/Git/usr/bin/diff.exe'
  if($pin.regressPath -cne $regressRelative -or $pin.gitDiff.path -cne $diff){throw 'exact Policy A tools required'}
  $program+=@((Join-Path "$base/pgsql" $regressRelative),(Get-Item -LiteralPath $diff).FullName)
 }
 # Split input syntax by family while preserving the complete original address set.
 # Never proceed on a partially created or merely persistent rule.
 $remote=[ordered]@{
  IPv4=@('0.0.0.0/2','64.0.0.0/3','96.0.0.0/4','112.0.0.0/5','120.0.0.0/6','124.0.0.0/7','126.0.0.0/8','128.0.0.0/1')
  IPv6=@('::/1','8000::/1')
 }
 $observed=@()
 for($i=0;$i -lt $program.Count;$i++){
  $families=@()
  foreach($family in @('IPv4','IPv6')){
   $eg.programIndex=$i;$eg.family=$family;$eg.step='RULE_CREATE'
   $eg.mismatches=@();$eg.actualRangeCount=$null
   $n="$name-egress-$i-$family";$fwOwned=$true
   New-NetFirewallRule -Name $n -DisplayName $n -Group $ruleGroup -Profile Any -PolicyStore PersistentStore -Direction Outbound -Action Block -Enabled True -Program $program[$i] -RemoteAddress $remote[$family]|Out-Null
   $eg.step='RULE_QUERY'
   $rr=@(Get-NetFirewallRule -Name $n -PolicyStore ActiveStore -ErrorAction Stop)
   if($rr.Count -ne 1){throw 'effective firewall rule not unique'}
   $eg.step='APPLICATION_FILTER_QUERY'
   $af=@($rr[0]|Get-NetFirewallApplicationFilter)
   if($af.Count -ne 1){throw 'effective application filter not unique'}
   $bound=[string]$af[0].Program
   $eg.step='ADDRESS_FILTER_QUERY'
   $rf=@($rr[0]|Get-NetFirewallAddressFilter)
   if($rf.Count -ne 1){throw 'effective address filter not unique'}
   $ranges=@($rf[0].RemoteAddress|ForEach-Object {[string]$_})
   $eg.step='RULE_COMPARE';$eg.actualRangeCount=$ranges.Count
   $profile=[string]$rr[0].Profile
   $profileOK=($profile -ceq 'Any' -or (($profile.Split(',')|ForEach-Object {$_.Trim()}|Sort-Object) -join ',') -ceq 'Domain,Private,Public')
   $m=@(
    if($bound -ine $program[$i]){'PROGRAM'}
    if($rr[0].Action -ne 'Block'){'ACTION'}
    if($rr[0].Direction -ne 'Outbound'){'DIRECTION'}
    if($rr[0].Enabled -ne 'True'){'ENABLED'}
    if(!$profileOK){'PROFILE'}
   )
   if(!$ranges.Count){$m+=@('RANGE_COUNT','RANGE_VALUES')}
   else{
    $rangeJson=ConvertTo-Json -InputObject @($ranges) -Compress
    $setResult=@($rangeJson|& $python -I -B "$PSScriptRoot/../reviewed/verify-egress.py" --family $family)
    $setExit=$LASTEXITCODE
    if($setExit -ne 0 -or $setResult.Count -ne 1 -or $setResult[0] -cne 'ADDRESS_SET_MATCH'){$m+='RANGE_VALUES'}
   }
   $eg.mismatches=@($m)
   if($m.Count){throw 'effective firewall rule mismatch'}
   $eg.checkedRules++
   $families+=([ordered]@{family=$family;path=$bound;name=$n;remote=$ranges;action='Block';direction='Outbound';enabled='True';profile=$profile;coverageMatched=$true})
  }
  $observed+=([ordered]@{path=$program[$i];families=$families})
 }
 $eg.step='ATTESTATION_WRITE'
 $requiredPrograms=if($WitnessKind -cin @('timeseries','roaring')){6}else{4}
 if($eg.checkedRules -ne (2*$requiredPrograms) -or $observed.Count -ne $requiredPrograms){throw 'incomplete effective firewall coverage'}
 [IO.File]::WriteAllText("$base/egress.json",([ordered]@{activeProfilesAllEnabled=$true;checkedFamilyRules=$eg.checkedRules;programs=$observed;scope='program-specific non-loopback IPv4 and all IPv6'}|ConvertTo-Json -Depth 8),[Text.UTF8Encoding]::new($false))
 $eg.step='VERIFIED'
 $phase='LOCALSERVICE_DIAGNOSTIC'
 $launcherStep='TASK_ACTION'
 $action=New-ScheduledTaskAction -Execute $python -Argument ('-I -B "'+$base+'\probe.py"') -WorkingDirectory $base
 $low=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 $launcherStep='TASK_REGISTER'
 Register-ScheduledTask -TaskName $name -Action $action -Principal $low -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -MultipleInstances IgnoreNew)|Out-Null
 $registered=$true
 $launcherStep='TASK_START'
 Start-ScheduledTask -TaskName $name
 $launcherStep='TASK_WAIT'
 $t=[Diagnostics.Stopwatch]::StartNew()
 do{
  Start-Sleep -Seconds 2
  $state=(Get-ScheduledTask -TaskName $name).State
  if($t.Elapsed.TotalSeconds -gt 45 -and !(Test-Path -LiteralPath "$work/entered")){throw 'LocalService entry missing'}
  if((Test-Path -LiteralPath "$work/entered") -and $state -notin @('Running','Queued')){break}
 }while($t.Elapsed.TotalSeconds -lt 565)
 if($state -in @('Running','Queued') -or !(Test-Path -LiteralPath "$work/work-facts.json")){throw 'no complete isolated worker receipt'}
 $launcherStep='WORKER_RECEIPT'
 $result=Get-Content -Raw -LiteralPath "$work/work-facts.json"|ConvertFrom-Json -AsHashtable
}
catch{
 $preFailure=$true
 $launcherReason=switch -CaseSensitive ([string]$_.Exception.Message) {
  'stage ACL' {'STAGE_ACL'}
  'work ACL' {'WORK_ACL'}
  'owned current Run SDK required' {'OWNED_CURRENT_RUN_SDK_REQUIRED'}
  'owned copied SDK ACL reset' {'OWNED_COPIED_SDK_ACL_RESET'}
  'runtime port pin' {'RUNTIME_PORT_PIN'}
  'NETSH_DYNAMIC' {'NETSH_DYNAMIC'}
  'NETSH_DYNAMIC_FORMAT' {'NETSH_DYNAMIC_FORMAT'}
  'DYNAMIC_RANGE_SHAPE' {'DYNAMIC_RANGE_SHAPE'}
  'NETSH_EXCLUDED_FORMAT' {'NETSH_EXCLUDED_FORMAT'}
  'EXCLUDED_RANGE_SHAPE' {'EXCLUDED_RANGE_SHAPE'}
  'EXCLUDED_RANGE_UNPARSED_ROW' {'EXCLUDED_RANGE_UNPARSED_ROW'}
  'OBSERVED_PORT_EXCLUDED' {'OBSERVED_PORT_EXCLUDED'}
  'DECLARED_PORT_OCCUPIED' {'DECLARED_PORT_OCCUPIED'}
  'ACTUAL_BIND_NOT_OBSERVED' {'ACTUAL_BIND_NOT_OBSERVED'}
  'effective firewall profile set empty' {'FIREWALL_PROFILE_SET_EMPTY'}
  'firewall disabled, cannot prove isolated egress' {'FIREWALL_PROFILE_DISABLED'}
  'effective firewall rule not unique' {'EFFECTIVE_RULE_NOT_UNIQUE'}
  'effective application filter not unique' {'EFFECTIVE_APPLICATION_FILTER_NOT_UNIQUE'}
  'effective address filter not unique' {'EFFECTIVE_ADDRESS_FILTER_NOT_UNIQUE'}
  'effective firewall rule mismatch' {'EFFECTIVE_RULE_MISMATCH'}
  'incomplete effective firewall coverage' {'INCOMPLETE_FIREWALL_COVERAGE'}
  'LocalService entry missing' {'LOCALSERVICE_ENTRY_MISSING'}
  'no complete isolated worker receipt' {'ISOLATED_WORKER_RECEIPT_MISSING'}
  default {'UNCLASSIFIED_LAUNCHER_EXCEPTION'}
 }
 $launcherKind=$_.Exception.GetType().Name
 if($launcherKind -cnotin @('RuntimeException','CmdletInvocationException','ActionPreferenceStopException','ParameterBindingException','CommandNotFoundException','ItemNotFoundException','IOException','UnauthorizedAccessException','InvalidOperationException','ArgumentException','FileNotFoundException','DirectoryNotFoundException','CimException','Win32Exception','NativeCommandExitException','OTHER')){$launcherKind='OTHER'}
 $launcherLine=0;if($null -ne $_.InvocationInfo){$launcherLine=[int]$_.InvocationInfo.ScriptLineNumber}
 $launcherFailure=[ordered]@{phase=$phase;reasonCode=$launcherReason;exceptionType=$launcherKind;scriptLine=$launcherLine}
 if($phase -ceq 'ISOLATED_EGRESS'){
  $eg.errorType=$_.Exception.GetType().FullName
  $eg.errorCategory=[string]$_.CategoryInfo.Category
  $eg.sourceLine=$_.InvocationInfo.ScriptLineNumber
  # Bounded CIM metadata only; omit raw message, arguments and instance data.
  if($_.Exception -is [Microsoft.Management.Infrastructure.CimException]){
   try{$eg.cimStatusCode=[int]$_.Exception.StatusCode}catch{}
   try{$eg.cimNativeErrorCode=[int]$_.Exception.NativeErrorCode}catch{}
  }
 }
 Write-Host "Diagnostic phase did not return a verified receipt: $phase"
 # Collect only local JSON written by the fixed LocalService job; do not emit raw output or credentials.
 if(Test-Path -LiteralPath "$work/work-facts.json"){
  try{$result=Get-Content -Raw -LiteralPath "$work/work-facts.json"|ConvertFrom-Json -AsHashtable}catch{$result=$null}
 }
}
finally{
 Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
 # Only bounded state from this Run's own task. Observation does not affect
 # cleanup control flow or treat a missing task/receipt as successful.
 try{$enteredObserved=Test-Path -LiteralPath "$work/entered";$workerReceiptObserved=Test-Path -LiteralPath "$work/work-facts.json"}catch{}
 if($registered){
  try{$s=[string](Get-ScheduledTask -TaskName $name -ErrorAction Stop).State;if($s -cin @('Disabled','Queued','Ready','Running','Unknown')){$taskState=$s}}catch{}
  try{$taskLastResult=[long](Get-ScheduledTaskInfo -TaskName $name -ErrorAction Stop).LastTaskResult}catch{}
 }
 try{
  if($registered){
   if((Get-ScheduledTask -TaskName $name).State -in @('Running','Queued')){Stop-ScheduledTask -TaskName $name;Start-Sleep -Seconds 2}
   if((Get-ScheduledTask -TaskName $name).State -notin @('Running','Queued')){Unregister-ScheduledTask -TaskName $name -Confirm:$false;$registered=$false}
  }
  $remnant=@(Get-CimInstance Win32_Process -Filter "Name='postgres.exe'"|Where-Object {$_.ExecutablePath -ieq "$base\pgsql\bin\postgres.exe"})
  $live=$registered -or $remnant.Count -gt 0
  $pidfile=Test-Path -LiteralPath "$work/db/postmaster.pid"
  if(!$live){
   if($fwOwned){
    Get-NetFirewallRule -Group $ruleGroup -ErrorAction SilentlyContinue|Remove-NetFirewallRule -ErrorAction Stop
    $fwOwned=@(Get-NetFirewallRule -Group $ruleGroup -ErrorAction SilentlyContinue).Count -gt 0
   }
   if($baseOwned -and !$pidfile){Remove-Item -LiteralPath $base -Recurse -Force}
  }
  $removed=!$registered -and !$fwOwned -and !$live -and !$pidfile -and !(Test-Path -LiteralPath $base)
 }
 catch{$hardCleanupFailed=$true;$removed=$false}
}
if(!$result){
 # A worker entered but never returned is indeterminate, never pretend that SQL was not launched.
 $status=if($phase -eq 'LOCALSERVICE_DIAGNOSTIC'){'RUN_EVIDENCE_INCOMPLETE'}else{'HOLD_NOT_RUN'}
 $launch=if($status -eq 'HOLD_NOT_RUN'){$false}else{$null}
 $result=[ordered]@{status=$status;phase=$phase;smokeStarted=$launch;actualRepresentativeSmokeRan=$launch;upstreamFullSuiteRan=$false;productAcceptance=$false}
}
if($result.status -like 'PASS*' -and ($preFailure -or $hardCleanupFailed -or !$removed)){
 $result.status='SMOKE_INCOMPLETE'
}
$all=[ordered]@{scope=$scope;repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;commit=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=1;result=$result;stage=$stage;egressProbe=$eg;launcherObservation=[ordered]@{step=$launcherStep;failure=$launcherFailure;taskState=$taskState;taskLastResult=$taskLastResult;enteredObserved=$enteredObserved;workerReceiptObserved=$workerReceiptObserved};workspaceRemoved=$removed;taskRemoved=!$registered;egressRulesRemoved=!$fwOwned;productAcceptance=$false;formalBindingCount=0}
[IO.File]::WriteAllText($ResultPath,($all|ConvertTo-Json -Depth 18),[Text.UTF8Encoding]::new($false))
Write-Host "pgfr_record retained diagnostic: $($result.status); receipt only, workspaceRemoved=$removed"
if($result.status -cne $passStatus -or !$removed){exit 1}
