$ErrorActionPreference='Stop';Set-StrictMode -Version 3
if($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{6,15}$'){throw 'own job id required'}
$name="pgextwin-pv16-$env:GITHUB_RUN_ID"
$base=Join-Path $env:ProgramData $name
$work=Join-Path $base 'work'
$out=Join-Path $env:GITHUB_WORKSPACE 'ci-receipt'
$ruleGroup="$name-egress"
if($base -cnotmatch '^[A-Za-z]:\\[A-Za-z0-9_\\-]+$' -or (Test-Path -LiteralPath $base) -or (Test-Path -LiteralPath $out) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) -or (Get-NetFirewallRule -Group $ruleGroup -ErrorAction SilentlyContinue)){throw 'fresh, owned Windows scratch required'}
$registered=$false;$removed=$false;$baseOwned=$false;$fwOwned=$false;$hardCleanupFailed=$false
$stage=$null;$result=$null;$phase='STAGE_ORIGINALS';$preFailure=$false
try{
 New-Item -ItemType Directory -Path $base|Out-Null;$baseOwned=$true
 icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null
 if($LASTEXITCODE){throw 'stage ACL'}
 New-Item -ItemType Directory -Path $work|Out-Null
 icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null
 if($LASTEXITCODE){throw 'work ACL'}
 $python=(Get-Command python.exe -CommandType Application|Select-Object -First 1).Source
 & $python -I -B "$PSScriptRoot/prepare.py" $base
 if($LASTEXITCODE){throw 'fixed inputs not staged'}
 Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
 $stage=Get-Content -Raw -LiteralPath "$base/staged.json"|ConvertFrom-Json -AsHashtable
 foreach($f in @('token.cs','attest.ps1','probe.py','pin.json')){Copy-Item -LiteralPath "$PSScriptRoot/$f" -Destination $base}
 Copy-Item -LiteralPath "$PSScriptRoot/../scripts/run-upstream-regress.py" -Destination "$base/runner-v2.py"
 $pwsh=(Get-Command pwsh.exe -CommandType Application|Select-Object -First 1).Source
 [IO.File]::WriteAllText("$base/pwsh.txt",$pwsh)
 $phase='ISOLATED_EGRESS'
 $disabled=@(Get-NetFirewallProfile -PolicyStore ActiveStore|Where-Object {$_.Enabled -ne 'True'})
 if($disabled.Count){throw 'firewall disabled, cannot prove isolated egress'}
 $program=@((Join-Path $base 'pgsql\bin\postgres.exe'),(Join-Path $base 'pgsql\bin\psql.exe'),
     (Join-Path $base 'pgsql\bin\pg_regress.exe'),'C:\Program Files\Git\usr\bin\diff.exe')
 $remote=@('0.0.0.0-126.255.255.255','128.0.0.0-255.255.255.255','::/0')
 $observed=@()
 for($i=0;$i -lt $program.Count;$i++){
  $n="$name-egress-$i";$fwOwned=$true
  New-NetFirewallRule -Name $n -DisplayName $n -Group $ruleGroup -Profile Any -PolicyStore PersistentStore -Direction Outbound -Action Block -Enabled True -Program $program[$i] -RemoteAddress $remote|Out-Null
  $rr=Get-NetFirewallRule -Name $n -PolicyStore ActiveStore -ErrorAction Stop
  $bound=($rr|Get-NetFirewallApplicationFilter).Program
  $ranges=@(($rr|Get-NetFirewallAddressFilter).RemoteAddress|ForEach-Object {if($_ -ceq '::-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff'){'::/0'}else{$_}})
  if($bound -ine $program[$i] -or $rr.Action -ne 'Block' -or $rr.Direction -ne 'Outbound' -or $rr.Enabled -ne 'True' -or $ranges.Count -ne $remote.Count -or @(Compare-Object $ranges $remote).Count){throw 'effective firewall rule mismatch'}
  $observed+=([ordered]@{path=$bound;name=$n;remote=$ranges;action='Block';direction='Outbound'})
 }
 [IO.File]::WriteAllText("$base/egress.json",([ordered]@{activeProfilesAllEnabled=$true;programs=$observed;scope='program-specific non-loopback IPv4 and all IPv6'}|ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))
 $phase='LOCALSERVICE_DIAGNOSTIC'
 $action=New-ScheduledTaskAction -Execute $python -Argument ('-I -B "'+$base+'\probe.py"') -WorkingDirectory $base
 $low=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 Register-ScheduledTask -TaskName $name -Action $action -Principal $low -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -MultipleInstances IgnoreNew)|Out-Null
 $registered=$true
 Start-ScheduledTask -TaskName $name
 $t=[Diagnostics.Stopwatch]::StartNew()
 do{
  Start-Sleep -Seconds 2
  $state=(Get-ScheduledTask -TaskName $name).State
  if($t.Elapsed.TotalSeconds -gt 45 -and !(Test-Path -LiteralPath "$work/entered")){throw 'LocalService entry missing'}
  if((Test-Path -LiteralPath "$work/entered") -and $state -notin @('Running','Queued')){break}
 }while($t.Elapsed.TotalSeconds -lt 565)
 if($state -in @('Running','Queued') -or !(Test-Path -LiteralPath "$work/work-facts.json")){throw 'no complete isolated worker receipt'}
 $result=Get-Content -Raw -LiteralPath "$work/work-facts.json"|ConvertFrom-Json -AsHashtable
}
catch{
 $preFailure=$true
 Write-Host "Diagnostic phase did not return a verified receipt: $phase"
 # Collect only local JSON written by the fixed LocalService job; do not emit raw output or credentials.
 if(Test-Path -LiteralPath "$work/work-facts.json"){
  try{$result=Get-Content -Raw -LiteralPath "$work/work-facts.json"|ConvertFrom-Json -AsHashtable}catch{$result=$null}
 }
}
finally{
 Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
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
 $result=[ordered]@{status=$status;phase=$phase;suiteStarted=$launch;actualSuiteRan=$launch;productAcceptance=$false}
}
if($result.status -like 'PASS*' -and ($preFailure -or $hardCleanupFailed -or !$removed)){
 $result.status='SUITE_INCOMPLETE'
}
$all=[ordered]@{scope='PG_VARIABLES_PG16_16_PRIOR_PACKAGE_UPSTREAM_SQL_ONLY';repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;commit=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=1;result=$result;stage=$stage;workspaceRemoved=$removed;taskRemoved=!$registered;egressRulesRemoved=!$fwOwned;productAcceptance=$false;formalBindingCount=0}
New-Item -ItemType Directory -Path $out|Out-Null
[IO.File]::WriteAllText("$out/readback.json",($all|ConvertTo-Json -Depth 18),[Text.UTF8Encoding]::new($false))
Write-Host "pg_variables diagnostic: $($result.status); receipt only, workspaceRemoved=$removed"
if($result.status -cne 'PASS_UPSTREAM_REGRESS_3_OF_3' -or !$removed){exit 1}
