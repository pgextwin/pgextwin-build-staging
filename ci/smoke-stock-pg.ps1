# Template for a manually approved disposable Windows x64 VM; no GitHub or downloads.
# Not executed in this Linux audit. Run in a new non-administrator pwsh process.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateRange(15,19)][int]$Major,
    [Parameter(Mandatory)][string]$VerifiedPlrZip,
    [Parameter(Mandatory)][string]$FreshStockPgHome,
    [Parameter(Mandatory)][string]$VerifiedRHome,
    [switch]$DisposableVmConfirmed
)
$ErrorActionPreference = 'Stop'
if (-not $DisposableVmConfirmed -or -not $IsWindows -or
    [Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64') {
    throw 'An explicitly confirmed disposable Windows x64 VM is required.'
}
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Use a non-administrator PowerShell process.'
}
$pins = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'observed-assets.json') | ConvertFrom-Json
$pin = @($pins.assets | Where-Object { $_.major -eq $Major })
if ($pin.Count -ne 1) { throw 'Expected exactly one original per major' }
$pin = $pin[0]
$zip = Get-Item -LiteralPath $VerifiedPlrZip
if ($zip.Name -ne $pin.name -or $zip.Length -ne $pin.bytes -or
    (Get-FileHash -LiteralPath $zip.FullName -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin.sha256) {
    throw 'Wrong upstream PL/R ZIP filename, byte count or SHA-256.'
}
$rHome = (Get-Item -LiteralPath $VerifiedRHome).FullName
$rBin = Join-Path $rHome 'bin\x64'
$rscript = Join-Path $rBin 'Rscript.exe'
$rDll = Join-Path $rBin 'R.dll'
if (-not (Test-Path -LiteralPath $rscript -PathType Leaf) -or -not (Test-Path -LiteralPath $rDll -PathType Leaf)) {
    throw 'Unmodified CRAN x64 R is required.'
}
$pgHome = (Get-Item -LiteralPath $FreshStockPgHome).FullName
$work = Join-Path ([IO.Path]::GetTempPath()) ('plr-stock-audit-'+ [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work | Out-Null
$copy = Join-Path $work 'pg'
$extractDir = Join-Path $work 'plr'
$pgData = Join-Path $work 'data'
$log = Join-Path $work 'postgres.log'
$pwFile = Join-Path $work 'temp-admin-pass.txt'
$pgRole = 'plr_review_admin'
function Assert-Exit([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE): $work" }
}
$env:R_HOME = $rHome
$env:R_ARCH = '/x64'
$env:R_PROFILE_USER = Join-Path $work 'missing-profile'
$env:R_ENVIRON_USER = Join-Path $work 'missing-environ'
$env:PGSERVICE = $null
$env:PGSERVICEFILE = $null
$env:PGOPTIONS = $null
$env:PGHOSTADDR = $null
$env:PGSSLMODE = 'disable'
$env:PGCONNECT_TIMEOUT = '5'
$env:PATH = "$rBin;$env:SystemRoot\System32;$env:SystemRoot"
$rv = & $rscript --vanilla -e "stopifnot(getRversion() == '4.6.2', identical(R.version[['arch']], 'x86_64'), identical(R.version[['crt']], 'ucrt')); cat(R.version.string)"
Assert-Exit 'CRAN R version/arch/CRT'
$rv
Write-Host "AUDIT_DIR=$work"
Copy-Item -LiteralPath $pgHome -Destination $copy -Recurse
$pgBin = Join-Path $copy 'bin'
$env:PATH = "$pgBin;$rBin;$env:SystemRoot\System32;$env:SystemRoot"
$pgConfig = Join-Path $pgBin 'pg_config.exe'
$psql = Join-Path $pgBin 'psql.exe'
$pgctl = Join-Path $pgBin 'pg_ctl.exe'
$init = Join-Path $pgBin 'initdb.exe'
$version = (& $pgConfig --version).Trim()
Assert-Exit 'stock pg_config --version'
if ($version -ne "PostgreSQL $($pin.postgresqlVersion)") { throw "Wrong untouched PostgreSQL version: $version" }
$lib = (& $pgConfig --pkglibdir).Trim()
Assert-Exit 'stock pg_config --pkglibdir'
$share = (& $pgConfig --sharedir).Trim()
Assert-Exit 'stock pg_config --sharedir'
$copyPrefix = [System.IO.Path]::GetFullPath($copy).TrimEnd('\') + '\'
foreach ($p in @($lib,$share)) {
    if (-not [System.IO.Path]::GetFullPath($p).StartsWith($copyPrefix,[StringComparison]::OrdinalIgnoreCase)) {
        throw 'Refusing to copy any artifacts into an installation outside the temporary PG tree.'
    }
}
Expand-Archive -LiteralPath $zip.FullName -DestinationPath $extractDir
$targetDll = Join-Path $lib 'plr.dll'
$targetExt = Join-Path $share 'extension'
if ((Test-Path -LiteralPath $targetDll) -or (Test-Path -LiteralPath (Join-Path $targetExt 'plr.control'))) {
    throw 'Expected a pristine copy, existing PL/R must not be overwritten.'
}
Copy-Item -LiteralPath (Join-Path $extractDir 'lib\plr.dll') -Destination $targetDll
Get-ChildItem -Path (Join-Path $extractDir 'share\extension\plr*') -File | ForEach-Object {
    if (Test-Path -LiteralPath (Join-Path $targetExt $_.Name)) { throw "Existing SQL member: $($_.Name)" }
    Copy-Item -LiteralPath $_.FullName -Destination $targetExt
}
Get-FileHash -LiteralPath $targetDll,$rDll,(Join-Path $pgBin 'postgres.exe') -Algorithm SHA256 |
  Format-Table -AutoSize
$listener = [System.Net.Sockets.TcpListener]::new([IPAddress]::Loopback,0)
$listener.Start()
$port = $listener.LocalEndpoint.Port
$listener.Stop()

# In-proc temporary credential for only the isolated cluster, never passed on a command line.
$env:PGPASSWORD = [Guid]::NewGuid().ToString('N') + [Guid]::NewGuid().ToString('N')
[System.IO.File]::WriteAllText($pwFile,$env:PGPASSWORD,[Text.Encoding]::ASCII)
$started = $false
try {
    & $init -D $pgData -U $pgRole --auth=scram-sha-256 --pwfile=$pwFile --encoding=UTF8
    Assert-Exit 'initdb'
    Remove-Item -LiteralPath $pwFile
    & $pgctl -D $pgData -l $log -o "-h 127.0.0.1 -p $port" -t 30 -w start
    Assert-Exit 'temporary PostgreSQL start'
    $started = $true
    $c = @('-X','-h','127.0.0.1','-p',"$port",'-U',$pgRole,'-d','postgres','-w','-v','ON_ERROR_STOP=1')
    $actualDir = (& $psql @c -Atc 'show data_directory').Trim()
    Assert-Exit 'temporary PostgreSQL data_directory check'
    if ([IO.Path]::GetFullPath($actualDir).TrimEnd('\') -ne [IO.Path]::GetFullPath($pgData).TrimEnd('\')) {
        throw 'Refusing to run any test SQL on a server outside the temporary cluster.'
    }
    & $psql @c -f (Join-Path $PSScriptRoot 'smoke-stock-pg.sql')
    Assert-Exit 'PL/R smoke SQL'
} finally {
    if (Test-Path -LiteralPath $pwFile) { Remove-Item -LiteralPath $pwFile }
    if ($started -or (Test-Path -LiteralPath (Join-Path $pgData 'postmaster.pid'))) {
        & $pgctl -D $pgData -m fast -t 30 -w stop
        if ($LASTEXITCODE -ne 0) { Write-Warning "Disposable cluster stop failed, inspect $log" }
    }
    $env:PGPASSWORD = $null
    Write-Host "Logs and temporary copy remain for evidence: $work"
}
