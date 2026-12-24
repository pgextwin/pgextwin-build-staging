param([int]$OwnedPid=0)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot/token.cs"
$me=[PlrLocalServiceToken]::Current()
if(!$me.Pass){throw 'wrong LocalService token'}
if(!$OwnedPid){[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true}|ConvertTo-Json -Compress;return}
$p=Get-Process -Id $OwnedPid -ErrorAction Stop
$pg=Join-Path $PSScriptRoot 'pgsql\bin\postgres.exe'
$dll=Join-Path $PSScriptRoot 'pgsql\lib\dblink.dll'
$tok=[PlrLocalServiceToken]::OwnedPid($OwnedPid)
if($p.HasExited -or !$tok.Pass -or $p.Path -ine $pg){throw 'different PostgreSQL process or token'}
$p.Refresh()
$modules=@($p.Modules|Where-Object {$_.ModuleName -ieq 'dblink.dll'})
if($modules.Count -gt 1 -or ($modules.Count -eq 1 -and $modules[0].FileName -ine $dll)){throw 'same-named unrelated module'}
$sha=$null;$mod=$null
if($modules.Count -eq 1){$mod=$modules[0].FileName;$sha=(Get-FileHash -LiteralPath $mod -Algorithm SHA256).Hash.ToLowerInvariant()}
$pq=Join-Path $PSScriptRoot 'pgsql\bin\libpq.dll'
$pqMods=@($p.Modules|Where-Object {$_.ModuleName -ieq 'libpq.dll'})
if($pqMods.Count -gt 1 -or ($pqMods.Count -eq 1 -and $pqMods[0].FileName -ine $pq)){throw 'same-named unrelated libpq module'}
$pqPath=$null;$pqSha=$null
if($pqMods.Count -eq 1){$pqPath=$pqMods[0].FileName;$pqSha=(Get-FileHash -LiteralPath $pqPath -Algorithm SHA256).Hash.ToLowerInvariant()}
$start=$p.StartTime.ToUniversalTime().Ticks
if($p.HasExited){throw 'process ended during module measurement'}
[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true;pid=$OwnedPid;processCreatedUtcTicks=$start;modulePath=$mod;moduleSha256=$sha;libpqModulePath=$pqPath;libpqModuleSha256=$pqSha}|ConvertTo-Json -Compress
