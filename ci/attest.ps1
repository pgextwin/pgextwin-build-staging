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
$p.Refresh();$m=@($p.Modules|Where-Object {$_.FileName -ieq $ExpectedDll})
$h=$null
if ($m.Count -gt 1){throw 'multiple expected DLL instances'}
if($m.Count -eq 1){$h=(Get-FileHash -Algorithm SHA256 -LiteralPath $m[0].FileName).Hash.ToLowerInvariant()}
if ($p.HasExited){throw 'owned postmaster exited during readback'}
[ordered]@{localServiceNonElevated=$true;sid='S-1-5-19';pid=$OwnedPid;moduleSha256=$h}|ConvertTo-Json -Compress
