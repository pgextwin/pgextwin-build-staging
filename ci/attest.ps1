param([int]$OwnedPid=0,[switch]$RequireTleDll,[int]$ObserveAbsentPid=0)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot/token.cs"
$me=[PlrLocalServiceToken]::Current()
if(!$me.Pass){throw 'wrong LocalService token'}
if($ObserveAbsentPid){
 if($OwnedPid -or $RequireTleDll){throw 'ambiguous attestation scope'}
 $hits=@(Get-Process -ErrorAction Stop|Where-Object {$_.Id -eq $ObserveAbsentPid})
 [ordered]@{sid='S-1-5-19';localServiceNonElevated=$true;pid=$ObserveAbsentPid;processAbsent=($hits.Count -eq 0)}|ConvertTo-Json -Compress;return
}
if(!$OwnedPid){if($RequireTleDll){throw 'owned process required'};[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true}|ConvertTo-Json -Compress;return}
$p=Get-Process -Id $OwnedPid -ErrorAction Stop
$pg=Join-Path $PSScriptRoot 'pgsql\bin\postgres.exe'
$tok=[PlrLocalServiceToken]::OwnedPid($OwnedPid)
if($p.HasExited -or !$tok.Pass -or $p.Path -ine $pg){throw 'different PostgreSQL process or token'}
$start=$p.StartTime.ToUniversalTime().Ticks
if($p.HasExited){throw 'process ended during module measurement'}
$out=[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true;pid=$OwnedPid;processCreatedUtcTicks=$start}
if($RequireTleDll){
 $mod=@($p.Modules|Where-Object {$_.ModuleName -ieq 'pg_tle.dll'})
 $expected=Join-Path $PSScriptRoot 'pgsql\lib\pg_tle.dll'
 if($mod.Count -ne 1 -or $mod[0].FileName -ine $expected){throw 'owned loaded DLL identity mismatch'}
 $h=(Get-FileHash -LiteralPath $expected -Algorithm SHA256 -ErrorAction Stop).Hash.ToLowerInvariant()
 $out.loadedModule=[ordered]@{name='pg_tle.dll';pathMatchesOwnedInstall=$true;moduleCount=$mod.Count;diskBytes=(Get-Item -LiteralPath $expected -ErrorAction Stop).Length;diskSha256=$h}
}
if($p.HasExited -or $p.StartTime.ToUniversalTime().Ticks -ne $start){throw 'process ended or identity changed during measurement'}
$out|ConvertTo-Json -Depth 5 -Compress
