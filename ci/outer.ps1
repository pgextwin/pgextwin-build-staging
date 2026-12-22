$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
if($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{6,15}$' -or $env:GITHUB_SHA -cnotmatch '^[0-9a-f]{40}$'){throw 'identity'}
$pin=Get-Content -Raw -LiteralPath "$PSScriptRoot/pins.json"|ConvertFrom-Json
$name="scope14-$($pin.lane)-$env:GITHUB_RUN_ID";$base=Join-Path $env:ProgramData $name;$work=Join-Path $base 'work';$rcpt=Join-Path $env:GITHUB_WORKSPACE 'ci-receipt'
if((Test-Path $base) -or (Test-Path $rcpt) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)){throw 'not fresh'}
$task=$false;$safe=$false;$done=$null
try {
 New-Item -ItemType Directory -Path $base|Out-Null
 icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null;if($LASTEXITCODE){throw 'ACL root'}
 New-Item -ItemType Directory -Path $work|Out-Null
 icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null;if($LASTEXITCODE){throw 'ACL data'}
 $python=(Get-Command python.exe -CommandType Application|Select-Object -First 1).Source
 & $python -I -B "$PSScriptRoot/prepare.py" $base
 if($LASTEXITCODE){throw 'acquisition/staging failed'}
 foreach($f in @('child.ps1','token.cs','pins.json','replication.py','diag.py','process-proof.ps1','bounded.ps1')){Copy-Item -LiteralPath "$PSScriptRoot/$f" -Destination $base}
 $python | Set-Content "$base/python.txt" -Encoding utf8NoBOM
 $a=New-ScheduledTaskAction -Execute (Get-Command pwsh.exe).Source -Argument ('-NoProfile -NonInteractive -File "'+$base+'\child.ps1"') -WorkingDirectory $work
 $user=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 Register-ScheduledTask -TaskName $name -Action $a -Principal $user -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -MultipleInstances IgnoreNew)|Out-Null;$task=$true
 Start-ScheduledTask -TaskName $name
 $clock=[Diagnostics.Stopwatch]::StartNew()
 do {Start-Sleep -Seconds 2;$state=(Get-ScheduledTask -TaskName $name).State
 if($clock.Elapsed.TotalSeconds -gt 30 -and !(Test-Path "$work/entered")){throw 'LocalService did not enter'}
 if((Test-Path "$work/entered") -and $state -notin @('Running','Queued')){break}
 }while($clock.Elapsed.TotalSeconds -lt 550)
 if($state -in @('Running','Queued') -or (Get-ScheduledTaskInfo $name).LastTaskResult -ne 0 -or !(Test-Path "$work/complete.json")){
  if(Test-Path "$work/failure.txt"){Write-Host ('SCOPE_PROBE_FAILED '+[IO.File]::ReadAllText("$work/failure.txt"))};if(Test-Path "$work/diagnostic.json"){
   $f=Get-Item -LiteralPath "$work/diagnostic.json";if($f.Length -lt 17000){Write-Host ('SCOPE_FIRST_FAILURE '+[IO.File]::ReadAllText($f.FullName))}
  };$taskRC=(Get-ScheduledTaskInfo $name).LastTaskResult;throw "task state=$state result=$taskRC (see first failure above)" 
 }
 $done=Get-Content -Raw "$work/complete.json"|ConvertFrom-Json -AsHashtable
 if(!$done.normalStop -or !$done.tokenOK -or !$done.pgTokenOK -or !$done.processExited){throw 'no runtime assurance'}
 $stage=Get-Content -Raw "$base/staged.json"|ConvertFrom-Json -AsHashtable
} finally {
 if($task){
  if((Get-ScheduledTask $name).State -in @('Running','Queued')){Stop-ScheduledTask $name; Start-Sleep 2}
  if((Get-ScheduledTask $name).State -notin @('Running','Queued')){Unregister-ScheduledTask $name -Confirm:$false;$task=$false}
 }
 $safe=!$task -and !(Test-Path "$work/provider/postmaster.pid") -and !(Test-Path "$work/subscriber/postmaster.pid") -and !(Get-Process postgres -ErrorAction SilentlyContinue|Where-Object {$_.Path -ieq "$base\pgsql\bin\postgres.exe"})
 if($safe -and (Test-Path $base)){Remove-Item -LiteralPath $base -Recurse -Force}
}
if(!$safe -or (Test-Path $base) -or !$done){throw 'disposal not accepted'}
$joined=[ordered]@{repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;commit=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=1;scope=$pin.lane;pg='18.7';productAcceptance=$false;staged=$stage;local=$done;workspaceRemoved=$true;taskRemoved=$true}
New-Item -ItemType Directory -Path $rcpt|Out-Null
[IO.File]::WriteAllText("$rcpt/readback.json",($joined|ConvertTo-Json -Depth 12),[Text.UTF8Encoding]::new($false))
