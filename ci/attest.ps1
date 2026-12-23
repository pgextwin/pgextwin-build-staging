param([Parameter(Mandatory=$true)][string]$ExpectedDll,[int]$OwnedPid=0)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot/token.cs"
$me=[PlrLocalServiceToken]::Current()
if (!$me.Pass){throw 'LocalService non-elevated required'}
if ($OwnedPid -eq 0) { Write-Output '{"localServiceNonElevated":true,"sid":"S-1-5-19"}'; exit 0 }
$p=Get-Process -Id $OwnedPid
$expected=Join-Path $PSScriptRoot 'pgsql\bin\postgres.exe'
if(!$p -or $p.HasExited -or $p.Path -ine $expected){throw 'owned postmaster path mismatch'}
$token=[PlrLocalServiceToken]::OwnedPid($OwnedPid)
if (!$token.Pass -or $p.HasExited){throw 'owned postmaster token mismatch'}
$p.Refresh()
$allMods=@($p.Modules)
$m=@($allMods | Where-Object {$_.ModuleName -ieq 'pg_failover_slots.dll'})
$h=$null;$lpq=$null
if ($m.Count -gt 1 -or ($m.Count -eq 1 -and $m[0].FileName -ine $ExpectedDll)){throw 'unexpected failover DLL origin'}
if($m.Count -eq 1){
 $h=(Get-FileHash -Algorithm SHA256 -LiteralPath $m[0].FileName).Hash.ToLowerInvariant()
 $l=@($allMods | Where-Object {$_.ModuleName -ieq 'libpq.dll'})
 $expectedPq=Join-Path $PSScriptRoot 'pgsql\bin\libpq.dll'
 if($l.Count -ne 1 -or $l[0].FileName -ine $expectedPq){throw 'unexpected libpq origin'}
 $lpq=(Get-FileHash -Algorithm SHA256 -LiteralPath $l[0].FileName).Hash.ToLowerInvariant()
}
if ($p.HasExited){throw 'owned postmaster exited during readback'}
[ordered]@{localServiceNonElevated=$true;sid='S-1-5-19';pid=$OwnedPid;moduleSha256=$h;libpqSha256=$lpq}|ConvertTo-Json -Compress
