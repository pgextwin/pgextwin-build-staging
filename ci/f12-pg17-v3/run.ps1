$ErrorActionPreference='Stop';Set-StrictMode -Version 3
if($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{6,15}$'){throw 'run id required'}
$pin=Get-Content -Raw -LiteralPath "$PSScriptRoot/pin.json"|ConvertFrom-Json
$name="scope14-pg17-f12-$env:GITHUB_RUN_ID"
$base=Join-Path $env:ProgramData $name
$work=Join-Path $base 'work'
$rcpt=Join-Path $env:GITHUB_WORKSPACE 'ci-receipt'
if($base -cnotmatch '^[a-zA-Z]:\\[a-zA-Z0-9\\_-]+$' -or (Test-Path $base) -or (Test-Path $rcpt) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)){throw 'non-fresh or unsafe diagnostic path'}
$registered=$false;$safe=$false;$readback=$null
try {
 New-Item -ItemType Directory -Path $base|Out-Null
 icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null
 if($LASTEXITCODE){throw 'ACL stage'}
 New-Item -ItemType Directory -Path $work|Out-Null
 icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null
 if($LASTEXITCODE){throw 'ACL work'}
 $python=(Get-Command python.exe -CommandType Application|Select-Object -First 1).Source
 & $python -I -B "$PSScriptRoot/prep.py" $base
 if($LASTEXITCODE){throw 'fixed artifacts, notices or SDK failed'}
 foreach($f in @('token.cs','attest.ps1','probe.py','rules.py','pin.json')){Copy-Item -LiteralPath "$PSScriptRoot/$f" -Destination $base}
 $pwsh=(Get-Command pwsh.exe -CommandType Application|Select-Object -First 1).Source
 [IO.File]::WriteAllText("$base/pwsh.txt",$pwsh)
 $action=New-ScheduledTaskAction -Execute $python -Argument ('-I -B "'+$base+'\probe.py"') -WorkingDirectory $base
 $low=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 Register-ScheduledTask -TaskName $name -Action $action -Principal $low -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 12) -MultipleInstances IgnoreNew)|Out-Null
 $registered=$true
 Start-ScheduledTask -TaskName $name
 $clock=[Diagnostics.Stopwatch]::StartNew()
 do {
  Start-Sleep -Seconds 2
  $s=(Get-ScheduledTask -TaskName $name).State
  if($clock.Elapsed.TotalSeconds -gt 45 -and !(Test-Path "$work/entered")){throw 'LocalService did not enter'}
  if((Test-Path "$work/entered") -and $s -notin @('Running','Queued')){break}
 }while($clock.Elapsed.TotalSeconds -lt 650)
 if(Test-Path "$work/failure.txt"){
  $diag=[IO.File]::ReadAllText("$work/failure.txt").Trim()
  if ($diag -cmatch '^[A-Z0-9: /_-]{1,180}$'){Write-Host ('F12_PHASE '+$diag)}
 }
 # Emit only bounded typed, owned-test sync observations. Never dump raw logs/DSN.
 if(Test-Path "$work/sync-evidence.txt"){
  $sampleFile=Get-Item -LiteralPath "$work/sync-evidence.txt"
  if($sampleFile.Length -le 8192){
   $samples=@([IO.File]::ReadAllLines($sampleFile.FullName))
   $lsn='(?:NA|[0-9A-F]{1,8}/[0-9A-F]{1,8})'
   $slot='[AIN],'+$lsn+','+$lsn+',(?:NA|[0-9]{1,10})'
   $re='^(BOOTSTRAP|PRECUTOVER|CUTOVER) P='+$slot+' S='+$slot+' R='+$lsn+' W=(WAIT|NO_WAIT_OBSERVED)$'
   if($samples.Count -le 24){foreach($sample in $samples){if($sample -cmatch $re){Write-Host ('F12_SYNC '+$sample)}}}
  }
 }
 if($s -in @('Running','Queued') -or (Get-ScheduledTaskInfo -TaskName $name).LastTaskResult -ne 0 -or !(Test-Path "$work/work-facts.json")){throw 'restricted task failed or timed out'}
 $readback=Get-Content -Raw -LiteralPath "$work/work-facts.json"|ConvertFrom-Json -AsHashtable
 $stage=Get-Content -Raw -LiteralPath "$base/staged.json"|ConvertFrom-Json -AsHashtable
} finally {
 if($registered){
  if((Get-ScheduledTask $name).State -in @('Running','Queued')){Stop-ScheduledTask $name; Start-Sleep -Seconds 2}
  if((Get-ScheduledTask $name).State -notin @('Running','Queued')){Unregister-ScheduledTask $name -Confirm:$false;$registered=$false}
 }
 $safe=!$registered -and !(Get-ChildItem -LiteralPath $work -Recurse -Filter 'postmaster.pid' -ErrorAction SilentlyContinue) -and !(Get-Process postgres -ErrorAction SilentlyContinue|Where-Object {$_.Path -ieq "$base\pgsql\bin\postgres.exe"})
 if($safe -and (Test-Path $base)){Remove-Item -LiteralPath $base -Recurse -Force}
}
if(!$safe -or !$readback -or (Test-Path $base)){throw 'no complete scoped result/cleanup'}
$readback.taskRemoved=$true;$readback.workspaceRemoved=$true
$all=[ordered]@{scope='PG_FAILOVER_SLOTS_PG17_12_LOCALSERVICE_ONLY';repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;commit=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=1;productAcceptance=$false;stage=$stage;local=$readback}
New-Item -ItemType Directory -Path $rcpt|Out-Null
[IO.File]::WriteAllText("$rcpt/readback.json",($all|ConvertTo-Json -Depth 15),[Text.UTF8Encoding]::new($false))
