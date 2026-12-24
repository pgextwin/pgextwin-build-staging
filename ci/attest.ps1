param([int]$OwnedPid=0)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot/token.cs"
$me=[PlrLocalServiceToken]::Current()
if(!$me.Pass){throw 'wrong LocalService token'}
if(!$OwnedPid){[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true}|ConvertTo-Json -Compress;return}
$p=Get-Process -Id $OwnedPid -ErrorAction Stop
$pg=Join-Path $PSScriptRoot 'pgsql\bin\postgres.exe'
$dll=Join-Path $PSScriptRoot 'pgsql\lib\pgsentinel.dll'
$tok=[PlrLocalServiceToken]::OwnedPid($OwnedPid)
if($p.HasExited -or !$tok.Pass -or $p.Path -ine $pg){throw 'different PostgreSQL process or token'}
$p.Refresh()
$modules=@($p.Modules|Where-Object {$_.ModuleName -ieq 'pgsentinel.dll'})
if($modules.Count -gt 1 -or ($modules.Count -eq 1 -and $modules[0].FileName -ine $dll)){throw 'same-named unrelated module'}
$sha=$null;$mod=$null
if($modules.Count -eq 1){$mod=$modules[0].FileName;$sha=(Get-FileHash -LiteralPath $mod -Algorithm SHA256).Hash.ToLowerInvariant()}
$pgss=Join-Path $PSScriptRoot 'pgsql\lib\pg_stat_statements.dll'
$pgssModules=@($p.Modules|Where-Object {$_.ModuleName -ieq 'pg_stat_statements.dll'})
if($pgssModules.Count -gt 1 -or ($pgssModules.Count -eq 1 -and $pgssModules[0].FileName -ine $pgss)){throw 'same-named unrelated pgss module'}
$pgssPath=$null;$pgssSha=$null
if($pgssModules.Count -eq 1){$pgssPath=$pgssModules[0].FileName;$pgssSha=(Get-FileHash -LiteralPath $pgssPath -Algorithm SHA256).Hash.ToLowerInvariant()}
$start=$p.StartTime.ToUniversalTime().Ticks
if($p.HasExited){throw 'process ended during module measurement'}
[ordered]@{sid='S-1-5-19';localServiceNonElevated=$true;pid=$OwnedPid;processCreatedUtcTicks=$start;modulePath=$mod;moduleSha256=$sha;pgssModulePath=$pgssPath;pgssModuleSha256=$pgssSha}|ConvertTo-Json -Compress
