param([int]$OwnedPid=0)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot/token.cs"
$me=[PlrLocalServiceToken]::Current()
if(!$me.Pass){throw 'wrong LocalService token'}
if(!$OwnedPid){[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true}|ConvertTo-Json -Compress;return}
$p=Get-Process -Id $OwnedPid -ErrorAction Stop
$pg=Join-Path $PSScriptRoot 'pgsql\bin\postgres.exe'
$tok=[PlrLocalServiceToken]::OwnedPid($OwnedPid)
if($p.HasExited -or !$tok.Pass -or $p.Path -ine $pg){throw 'different PostgreSQL process or token'}
$start=$p.StartTime.ToUniversalTime().Ticks
if($p.HasExited){throw 'process ended during module measurement'}
[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true;pid=$OwnedPid;processCreatedUtcTicks=$start}|ConvertTo-Json -Compress
