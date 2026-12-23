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
$p.Refresh();$m=@($p.Modules|Where-Object {$_.ModuleName -ieq 'pg_failover_slots.dll'})
$l=@($p.Modules|Where-Object {$_.ModuleName -ieq 'libpq.dll'})
$h=$null;$hp=$null;$q=$null;$qp=$null
if ($m.Count -gt 1 -or ($m.Count -eq 1 -and $m[0].FileName -ine $ExpectedDll)){throw 'unexpected pg_failover_slots origin'}
if ($l.Count -gt 1 -or ($l.Count -eq 1 -and $l[0].FileName -ine (Join-Path $PSScriptRoot 'pgsql\bin\libpq.dll'))){throw 'unexpected libpq origin'}
if($m.Count -eq 1){$hp=$m[0].FileName;$h=(Get-FileHash -Algorithm SHA256 -LiteralPath $hp).Hash.ToLowerInvariant()}
if($l.Count -eq 1){$qp=$l[0].FileName;$q=(Get-FileHash -Algorithm SHA256 -LiteralPath $qp).Hash.ToLowerInvariant()}
if ($p.HasExited){throw 'owned postmaster exited during readback'}
[ordered]@{localServiceNonElevated=$true;sid='S-1-5-19';pid=$OwnedPid;moduleSha256=$h;modulePath=$hp;libpqSha256=$q;libpqPath=$qp}|ConvertTo-Json -Compress
