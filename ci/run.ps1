param(
 [Parameter(Mandatory=$true)]
 [ValidateSet('pg17-12')]
 [string]$PgSlot
)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
if($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{6,15}$'){throw 'own job id required'}
$slotTag='tle17final'
$scopeLabel='PG_TLE_PG17_12_FINAL_TEN_CANARY_DIAGNOSTIC'
$name="pgextwin-$slotTag-canary-$env:GITHUB_RUN_ID"
$base=Join-Path $env:ProgramData $name
$work=Join-Path $base 'work'
$out=Join-Path $env:GITHUB_WORKSPACE 'ci-receipt'
$ruleGroup="$name-egress"
# Exact job-owned resource identity; no absence inference from suppressed query errors.
$ruleNames=@(for($i=0;$i -lt 4;$i++){foreach($family in @('IPv4','IPv6')){"$name-egress-$i-$family"}})
function Get-CanaryTaskMatches {
 Get-ScheduledTask -TaskPath '\' -ErrorAction Stop | Where-Object {$_.TaskName -ceq $name -and $_.TaskPath -ceq '\'}
}
function Get-CanaryFirewallCandidates([string]$Store) {
 Get-NetFirewallRule -PolicyStore $Store -ErrorAction Stop | Where-Object { $_.Group -ceq $ruleGroup -or $_.Name -cin $ruleNames }
}
function Assert-CanaryRuleIdentity($Rules) {
 if($null -eq $Rules){return}
 foreach($rr in $Rules){
  if($rr.Group -cne $ruleGroup -or $rr.Name -cnotin $ruleNames){throw 'unexpected owned rule identity'}
 }
}
if($base -cnotmatch '^[A-Za-z]:\\[A-Za-z0-9_\\-]+$' -or
   (Test-Path -LiteralPath $base -ErrorAction Stop) -or
   (Test-Path -LiteralPath $out -ErrorAction Stop) -or
   @(Get-CanaryTaskMatches).Count -ne 0 -or
   @(Get-CanaryFirewallCandidates 'PersistentStore').Count -ne 0 -or
   @(Get-CanaryFirewallCandidates 'ActiveStore').Count -ne 0){throw 'fresh, owned Windows scratch required'}
$registered=$false;$removed=$false;$baseOwned=$false;$fwOwned=$false;$hardCleanupFailed=$false
# Diagnostic metadata only. Never copy exception messages, arguments, tokens or raw log lines.
$eg=[ordered]@{step='NOT_ENTERED';programIndex=$null;family=$null;checkedRules=0;profiles=@();mismatches=@();actualRangeCount=$null;errorType=$null;errorCategory=$null;sourceLine=$null;cimStatusCode=$null;cimNativeErrorCode=$null}
$stage=$null;$result=$null;$phase='STAGE_ORIGINALS';$preFailure=$false
try{
 New-Item -ItemType Directory -Path $base|Out-Null;$baseOwned=$true
 icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null
 if($LASTEXITCODE){throw 'stage ACL'}
 New-Item -ItemType Directory -Path $work|Out-Null
 icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null
 if($LASTEXITCODE){throw 'work ACL'}
 $python=(Get-Command python.exe -CommandType Application|Select-Object -First 1).Source
 & $python -I -B "$PSScriptRoot/prepare.py" --slot $PgSlot $base
 if($LASTEXITCODE){throw 'fixed inputs not staged'}
 Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
 $stage=Get-Content -Raw -LiteralPath "$base/staged.json"|ConvertFrom-Json -AsHashtable
 foreach($f in @('token.cs','attest.ps1','probe.py','verify-egress.py')){Copy-Item -LiteralPath "$PSScriptRoot/$f" -Destination $base}
 Copy-Item -LiteralPath "$PSScriptRoot/../scripts/run-upstream-regress.py" -Destination "$base/runner-v2.py"
 $pwsh=(Get-Command pwsh.exe -CommandType Application|Select-Object -First 1).Source
 [IO.File]::WriteAllText("$base/pwsh.txt",$pwsh)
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
 $program=@((Join-Path $base 'pgsql\bin\postgres.exe'),(Join-Path $base 'pgsql\bin\psql.exe'),
     (Join-Path $base 'pgsql\lib\pgxs\src\test\regress\pg_regress.exe'),'C:\Program Files\Git\usr\bin\diff.exe')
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
    $setResult=@($rangeJson|& $python -I -B "$PSScriptRoot/verify-egress.py" --family $family)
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
 if($eg.checkedRules -ne 8 -or $observed.Count -ne 4){throw 'incomplete effective firewall coverage'}
 [IO.File]::WriteAllText("$base/egress.json",([ordered]@{activeProfilesAllEnabled=$true;checkedFamilyRules=$eg.checkedRules;programs=$observed;scope='program-specific non-loopback IPv4 and all IPv6'}|ConvertTo-Json -Depth 8),[Text.UTF8Encoding]::new($false))
 $eg.step='VERIFIED'
 $phase='LOCALSERVICE_CANARY_DIAGNOSTIC'
 $action=New-ScheduledTaskAction -Execute $python -Argument ('-I -B "'+$base+'\probe.py"') -WorkingDirectory $base
 $low=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 Register-ScheduledTask -TaskName $name -Action $action -Principal $low -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 18) -MultipleInstances IgnoreNew)|Out-Null
 $registered=$true
 Start-ScheduledTask -TaskName $name
 $t=[Diagnostics.Stopwatch]::StartNew()
 do{
  Start-Sleep -Seconds 2
  $state=(Get-ScheduledTask -TaskName $name).State
  if($t.Elapsed.TotalSeconds -gt 45 -and !(Test-Path -LiteralPath "$work/entered")){throw 'LocalService entry missing'}
  if((Test-Path -LiteralPath "$work/entered") -and $state -notin @('Running','Queued')){break}
 }while($t.Elapsed.TotalSeconds -lt 1020)
 if($state -in @('Running','Queued') -or !(Test-Path -LiteralPath "$work/work-facts.json")){throw 'no complete isolated worker receipt'}
 $result=Get-Content -Raw -LiteralPath "$work/work-facts.json"|ConvertFrom-Json -AsHashtable
}
catch{
 $preFailure=$true
 if($phase -ceq 'ISOLATED_EGRESS'){
  $eg.errorType=$_.Exception.GetType().FullName
  $eg.errorCategory=[string]$_.CategoryInfo.Category
  $eg.sourceLine=$_.InvocationInfo.ScriptLineNumber
  if($_.Exception -is [Microsoft.Management.Infrastructure.CimException]){
   try{$eg.cimStatusCode=[int]$_.Exception.StatusCode}catch{}
   try{$eg.cimNativeErrorCode=[int]$_.Exception.NativeErrorCode}catch{}
  }
 }
 Write-Host "Canary diagnostic phase did not return a verified receipt: $phase"
 if(Test-Path -LiteralPath "$work/work-facts.json"){
  try{$result=Get-Content -Raw -LiteralPath "$work/work-facts.json"|ConvertFrom-Json -AsHashtable}catch{$result=$null}
 }
}
finally{
 $cleanupStep='TASK';$cleanupFault=$null
 $outer=[ordered]@{taskCount=$null;ownedProcessCount=$null;unknownProcessPathCount=$null;pidFileCount=$null;persistentRuleCount=$null;activeRuleCount=$null;workspacePathAbsent=$null;allVerifiedAbsent=$false;taskQueryComplete=$false;processQueryComplete=$false;pidQueryComplete=$false;firewallQueriesComplete=$false;workspaceQueryComplete=$false}
 Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
 try{
  if($registered){
   $tasks=@(Get-CanaryTaskMatches)
   if($tasks.Count -ne 1){throw 'owned task identity missing or nonunique before retirement'}
   if($tasks[0].State -in @('Running','Queued')){Stop-ScheduledTask -TaskName $name -TaskPath '\';Start-Sleep -Seconds 2}
   $tasks=@(Get-CanaryTaskMatches)
   if($tasks.Count -eq 1 -and $tasks[0].State -notin @('Running','Queued')){
    Unregister-ScheduledTask -TaskName $name -TaskPath '\' -Confirm:$false;$registered=$false
   }
  }
  $outer.taskCount=@(Get-CanaryTaskMatches).Count
  $outer.taskQueryComplete=$true
  $cleanupStep='PROCESS'
  $allPostgres=@(Get-CimInstance Win32_Process -Filter "Name='postgres.exe'" -ErrorAction Stop)
  $remnant=@($allPostgres|Where-Object {$_.ExecutablePath -ieq "$base\pgsql\bin\postgres.exe"})
  $unknown=@($allPostgres|Where-Object {[string]::IsNullOrWhiteSpace([string]$_.ExecutablePath)})
  $outer.ownedProcessCount=$remnant.Count
  $outer.unknownProcessPathCount=$unknown.Count
  $outer.processQueryComplete=$true
  $live=$registered -or $outer.taskCount -gt 0 -or $remnant.Count -gt 0 -or $unknown.Count -gt 0
  $cleanupStep='PID_SCAN'
  $pidfiles=@(if(Test-Path -LiteralPath $work -ErrorAction Stop){
   Get-ChildItem -LiteralPath $work -Filter 'postmaster.pid' -Force -Recurse -ErrorAction Stop
  })
  $outer.pidFileCount=$pidfiles.Count
  $outer.pidQueryComplete=$true
  $pidfile=$pidfiles.Count -gt 0
  if(!$live -and !$pidfile){
   $cleanupStep='FIREWALL_QUERY_BEFORE'
   $persistent=@(Get-CanaryFirewallCandidates 'PersistentStore')
   $active=@(Get-CanaryFirewallCandidates 'ActiveStore')
   Assert-CanaryRuleIdentity $persistent
   Assert-CanaryRuleIdentity $active
   if(!$fwOwned -and ($persistent.Count -or $active.Count)){throw 'unowned firewall candidate'}
   if($fwOwned -and $persistent.Count){
    $cleanupStep='FIREWALL_REMOVE_OWNED_PERSISTENT_ONLY'
    $persistent|Remove-NetFirewallRule -ErrorAction Stop
   }
   $cleanupStep='FIREWALL_QUERY_AFTER'
   $persistent=@(Get-CanaryFirewallCandidates 'PersistentStore')
   $active=@(Get-CanaryFirewallCandidates 'ActiveStore')
   Assert-CanaryRuleIdentity $persistent
   Assert-CanaryRuleIdentity $active
   $outer.persistentRuleCount=$persistent.Count
   $outer.activeRuleCount=$active.Count
   $outer.firewallQueriesComplete=$true
   if($persistent.Count -or $active.Count){throw 'owned firewall rule still present'}
   $fwOwned=$false
   $cleanupStep='WORKSPACE'
   if($baseOwned -and !$fwOwned){Remove-Item -LiteralPath $base -Recurse -Force -ErrorAction Stop}
  }
  $cleanupStep='FINAL_PATH_QUERY'
  $outer.workspacePathAbsent=!(Test-Path -LiteralPath $base -ErrorAction Stop)
  $outer.workspaceQueryComplete=$true
  $removed=!$registered -and !$fwOwned -and !$live -and !$pidfile -and
           $outer.taskQueryComplete -and $outer.processQueryComplete -and $outer.pidQueryComplete -and
           $outer.firewallQueriesComplete -and $outer.workspaceQueryComplete -and
           $outer.taskCount -eq 0 -and $outer.ownedProcessCount -eq 0 -and $outer.unknownProcessPathCount -eq 0 -and
           $outer.pidFileCount -eq 0 -and $outer.persistentRuleCount -eq 0 -and $outer.activeRuleCount -eq 0 -and
           $outer.workspacePathAbsent
  $outer.allVerifiedAbsent=$removed
 }
 catch{
  $hardCleanupFailed=$true;$removed=$false
  $cleanupFault=[ordered]@{step=$cleanupStep;kind=$_.Exception.GetType().Name;line=$_.InvocationInfo.ScriptLineNumber}
 }
}
if(!$result){
 $status=if($phase -eq 'LOCALSERVICE_CANARY_DIAGNOSTIC'){'RUN_EVIDENCE_INCOMPLETE'}else{'HOLD_NOT_RUN'}
 $launch=if($status -eq 'HOLD_NOT_RUN'){$false}else{$null}
 $result=[ordered]@{status=$status;phase=$phase;suiteStarted=$launch;actualSuiteRan=$launch;productAcceptance=$false}
}
if($result.status -ceq 'PASS_FINAL_TEN_PG17_BOUNDED_PENDING_OUTER'){
 if($preFailure -or $hardCleanupFailed -or !$removed -or !$outer.allVerifiedAbsent){
  $result.status='SUITE_INCOMPLETE'
 }else{
  $result.status='PASS_FINAL_TEN_PG17_BOUNDED_CANARY'
 }
}elseif($result.status -like 'PASS*'){
 $result.status='SUITE_INCOMPLETE'
}
$all=[ordered]@{scope=$scopeLabel;slot=$PgSlot;repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;commit=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=1;result=$result;stage=$stage;egressProbe=$eg;cleanupFault=$cleanupFault;outerCleanupEvidence=$outer;workspaceRemoved=$removed;taskRemoved=($outer.taskQueryComplete -and $outer.taskCount -eq 0);egressRulesRemoved=($outer.firewallQueriesComplete -and $outer.persistentRuleCount -eq 0 -and $outer.activeRuleCount -eq 0);productAcceptance=$false;formalBindingCount=0}
New-Item -ItemType Directory -Path $out|Out-Null
[IO.File]::WriteAllText("$out/readback.json",($all|ConvertTo-Json -Depth 18),[Text.UTF8Encoding]::new($false))
Write-Host "pg_tle canary diagnostic ($PgSlot): $($result.status); receipt only, workspaceRemoved=$removed"
if($result.status -cne 'PASS_FINAL_TEN_PG17_BOUNDED_CANARY' -or !$removed){exit 1}
