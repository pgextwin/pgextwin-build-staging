param([Parameter(Mandatory)][string]$Base,[Parameter(Mandatory)][int]$OwnedPid)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot\token.cs"
$me=[PlrLocalServiceToken]::Current()
if(!$me.Pass){throw ('observer token '+$me.Stage+' '+$me.Win32)}
$p=Get-Process -Id $OwnedPid -ErrorAction Stop
$pg=(Resolve-Path -LiteralPath "$Base\pgsql\bin\postgres.exe").Path
$target=(Resolve-Path -LiteralPath "$Base\pgsql\lib\semver.dll").Path
$tok=[PlrLocalServiceToken]::OwnedPid($OwnedPid)
if($p.HasExited -or !$tok.Pass -or $p.Path -ine $pg){throw 'different PostgreSQL process or token'}
$p.Refresh()
$mod=@($p.Modules|Where-Object {$_.ModuleName -ieq 'semver.dll'})
if($mod.Count -ne 1 -or $mod[0].FileName -ine $target){throw 'target module not uniquely loaded'}
$sha=(Get-FileHash -LiteralPath $mod[0].FileName -Algorithm SHA256).Hash.ToLowerInvariant()
$start=$p.StartTime.ToUniversalTime().Ticks
if($p.HasExited){throw 'process ended during module measurement'}
[ordered]@{backendPid=$OwnedPid;module=$mod[0].FileName;sha256=$sha;sid='S-1-5-19';localServiceNonElevated=$true;processCreatedUtcTicks=$start}|ConvertTo-Json -Compress
