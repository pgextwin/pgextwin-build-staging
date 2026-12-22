. "$PSScriptRoot/common.ps1"
$p=Get-Content (Join-Path $ROOT 'inputs.json') -Raw|ConvertFrom-Json
# All outputs transient; no enterprise DB, VM service installation, signing or redistribution.
getfile $p.postgresUrl "$D\pg.zip" $p.postgresSha
getfile $p.r.url "$D\R.exe" $p.r.expectedSha256FromWinget
getfile $p.plr.url "$D\$($p.plr.name)" $p.plr.sha256
if((Get-Item "$D\$($p.plr.name)").Length -ne $p.plr.bytes){throw 'wrong PL/R length'}
$sig=Get-AuthenticodeSignature -LiteralPath "$D\R.exe"
if($sig.Status -ne 'Valid' -or !$sig.SignerCertificate){throw "CRAN installer trust unresolved: $($sig.Status)"}
Expand-Archive -LiteralPath "$D\pg.zip" -DestinationPath "$D\edb"
$rh=Join-Path $D 'R'
$rinstall=Start-Process -FilePath "$D\R.exe" -ArgumentList @('/CURRENTUSER','/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="'+$rh+'"')) -Wait -PassThru
if($rinstall.ExitCode){throw 'R installer failed'}
$tag=& "$rh\bin\x64\Rscript.exe" --vanilla -e "stopifnot(as.character(getRversion())=='4.6.2',as.character(R.version[['svn rev']])=='90784',R.version[['arch']]=='x86_64', R.version[['crt']]=='ucrt');cat('R462_OK')";chk Rscript
if("$tag" -notmatch 'R462_OK'){throw 'R version evidence missing'}
$receipt.cranSigner=$sig.SignerCertificate.Subject
$receipt.pg_SHA=sha "$D\edb\pgsql\bin\postgres.exe"
$receipt.R_SHA=sha "$rh\bin\x64\R.dll";$receipt.zip=$p.plr.sha256
# Standard hosted agents normally execute elevated. LocalService below is not a new user and has no password.
$low=Join-Path $env:ProgramData ('plr-rjc-'+$env:GITHUB_RUN_ID)
if(Test-Path $low){throw 'workspace reuse'}
[void](New-Item -ItemType Directory $low)
$task='plr-rjc-'+$env:GITHUB_RUN_ID
if(Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue){throw 'existing task; refusing to replace'}
try {
 Copy-Item "$D\edb\pgsql" -Destination "$low\pgsql" -Recurse;Copy-Item $rh -Destination "$low\R" -Recurse
 Copy-Item "$D\$($p.plr.name)" -Destination $low
 foreach($src in @('smoke-stock-pg.ps1','smoke-stock-pg.sql','observed-assets.json','standard-child.ps1')){Copy-Item (Join-Path $ROOT $src) $low}
 icacls.exe $low /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)M' | Out-Null;chk icacls
 $act=New-ScheduledTaskAction -Execute (Get-Command pwsh.exe).Source -Argument ('-NoProfile -NonInteractive -File "'+$low+'\standard-child.ps1"') -WorkingDirectory $low
 $principal=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 Register-ScheduledTask -Action $act -Principal $principal -TaskName $task | Out-Null
 Start-ScheduledTask -TaskName $task
 $time=[datetime]::UtcNow.AddMinutes(8)
 do {Start-Sleep -Seconds 3; $state=(Get-ScheduledTask -TaskName $task).State; $info=Get-ScheduledTaskInfo -TaskName $task} while(([datetime]::UtcNow -lt $time) -and ($state -eq 'Running' -or !(Test-Path "$low\complete.json")))
 if($state -eq 'Running' -or $info.LastTaskResult -ne 0 -or !(Test-Path "$low\complete.json")){throw "non-elevated smoke failed or timed out: $state / $($info.LastTaskResult)"}
 $child=Get-Content "$low\complete.json" -Raw|ConvertFrom-Json
 if($child.sid -ne 'S-1-5-19' -or !$child.pass -or !$child.stopped){throw 'child result invalid'}
 $receipt.standardAccount=$child.sid;$receipt.scope='PG18.7_PLR_REAL_SQL_ONLY';$receipt.smoke='CREATE EXTENSION, untrusted, R 4.6.2 x64 UCRT, 42/0/NULL; stopped';$receipt.smokeLogHash=$child.smokeHash
 finish
} finally {
 if(Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue){Stop-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue;Unregister-ScheduledTask -TaskName $task -Confirm:$false}
}

