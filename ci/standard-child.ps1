$ErrorActionPreference='Stop'
$sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
if($sid -ne 'S-1-5-19'){throw 'expected restricted test identity'}
$env:TMP=$env:TEMP=$PSScriptRoot
$pin=(Get-Content "$PSScriptRoot\observed-assets.json" -Raw|ConvertFrom-Json).assets|Where-Object major -eq 18
& "$PSScriptRoot\smoke-stock-pg.ps1" -Major 18 -VerifiedPlrZip (Join-Path $PSScriptRoot $pin.name) -FreshStockPgHome "$PSScriptRoot\pgsql" -VerifiedRHome "$PSScriptRoot\R" -DisposableVmConfirmed *> "$PSScriptRoot\smoke.log"
if (!(Select-String "$PSScriptRoot\smoke.log" -SimpleMatch 'PLR_STOCK_POSTGRES_R_RUNTIME_SMOKE_PASS' -Quiet) -or (Select-String "$PSScriptRoot\smoke.log" -SimpleMatch 'stop failed' -Quiet)){throw 'SQL or shutdown failure'}
$work=@(Get-ChildItem $PSScriptRoot -Directory -Filter 'plr-stock-audit-*')
if($work.Count -ne 1 -or (Test-Path "$($work[0].FullName)\data\postmaster.pid")){throw 'no proof of clean shutdown'}
@{sid=$sid;pass=$true;stopped=$true;smokeHash=(Get-FileHash "$PSScriptRoot\smoke.log").Hash.ToLowerInvariant()}|ConvertTo-Json|Set-Content "$PSScriptRoot\complete.json"

