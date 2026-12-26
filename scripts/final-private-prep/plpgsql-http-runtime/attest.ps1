param(
    [int]$OwnedPid = 0,
    [ValidateSet('plpgsql_check.dll', 'http.dll')]
    [string]$DllName = 'plpgsql_check.dll'
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot/token.cs"
$me = [PlrLocalServiceToken]::Current()
if (!$me.Pass) { throw 'wrong LocalService token' }
if (!$OwnedPid) {
    [ordered]@{ sid = 'S-1-5-19'; localServiceNonElevated = $true } | ConvertTo-Json -Compress
    return
}
$p = Get-Process -Id $OwnedPid -ErrorAction Stop
$pg = Join-Path $PSScriptRoot 'pgsql\bin\postgres.exe'
$dll = Join-Path $PSScriptRoot ("pgsql\lib\" + $DllName)
$tok = [PlrLocalServiceToken]::OwnedPid($OwnedPid)
if ($p.HasExited -or !$tok.Pass -or $p.Path -ine $pg) { throw 'different PostgreSQL process or token' }
$p.Refresh()
$modules = @($p.Modules | Where-Object { $_.ModuleName -ieq $DllName })
if ($modules.Count -gt 1 -or ($modules.Count -eq 1 -and $modules[0].FileName -ine $dll)) {
    throw 'same-named unrelated module'
}
$sha = $null
$mod = $null
if ($modules.Count -eq 1) {
    $mod = $modules[0].FileName
    $sha = (Get-FileHash -LiteralPath $mod -Algorithm SHA256).Hash.ToLowerInvariant()
}
$start = $p.StartTime.ToUniversalTime().Ticks
if ($p.HasExited) { throw 'process ended during module measurement' }
[ordered]@{
    sid = 'S-1-5-19'
    localServiceNonElevated = $true
    pid = $OwnedPid
    processCreatedUtcTicks = $start
    dllName = $DllName
    modulePath = $mod
    moduleSha256 = $sha
} | ConvertTo-Json -Compress
