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
$p.Refresh()
$owned=[ordered]@{}
$tsl=@($p.Modules|Where-Object {$_.ModuleName -ilike 'timescaledb-tsl*.dll'})
if($tsl.Count){throw 'unexpected TSL module'}

foreach($name in @('timescaledb.dll','timescaledb-2.32.2.dll')){
 $dll=Join-Path $PSScriptRoot "pgsql\lib\$name"
 $mods=@($p.Modules|Where-Object {$_.ModuleName -ieq $name})
 if($mods.Count -gt 1 -or ($mods.Count -eq 1 -and $mods[0].FileName -ine $dll)){throw 'same-named unrelated module'}
 if($mods.Count -eq 1){$owned["lib/$name"]=[ordered]@{path=$mods[0].FileName;sha256=(Get-FileHash -LiteralPath $mods[0].FileName -Algorithm SHA256).Hash.ToLowerInvariant()}}
}
$start=$p.StartTime.ToUniversalTime().Ticks
if($p.HasExited){throw 'process ended during module measurement'}
[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true;pid=$OwnedPid;processCreatedUtcTicks=$start;modules=$owned;tslModules=0}|ConvertTo-Json -Depth 5 -Compress
