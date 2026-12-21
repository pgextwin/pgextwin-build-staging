#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$PgRoot,
    [Parameter(Mandatory=$true)][string]$UpstreamDir,
    [Parameter(Mandatory=$true)][string]$BuildOutputDir,
    [Parameter(Mandatory=$true)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\..\scripts\msvc-direct-build.ps1')
if ($PostgreSqlMajor -notin (15..19)) { throw 'Only PostgreSQL 15 through 19 are allowed' }
$pgConfig = Join-Path $PgRoot 'bin/pg_config.exe'
$version = & $pgConfig --version
if ($LASTEXITCODE -ne 0 -or $version -cnotmatch ('^PostgreSQL '+$PostgreSqlMajor+'\.[0-9]+$')) { throw "Unexpected PostgreSQL version: $version" }
$head = & git -C $UpstreamDir rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $head -cne '261341b1a4119226d22c2758f38bf63ac9e3a446') { throw 'Incorrect ip4r upstream commit' }
$header = Get-Content -Raw -LiteralPath (Join-Path $UpstreamDir 'src/ipr_internal.h')
if ($header -cnotmatch '(?m)^#define IP4R_VERSION_STR "2\.4\.3"\r?$') { throw 'Unexpected upstream source version' }
$control = Get-Content -Raw -LiteralPath (Join-Path $UpstreamDir 'ip4r.control')
if ($control -cnotmatch "(?m)^default_version = '2\.4'\r?$") { throw 'Unexpected upstream SQL version' }
$patch = Join-Path $PSScriptRoot 'patches/win32-msvc-compat.patch'
& git -C $UpstreamDir apply --check $patch
if ($LASTEXITCODE) { throw 'Portability patch does not apply exactly' }
& git -C $UpstreamDir apply $patch
if ($LASTEXITCODE) { throw 'Portability patch could not be applied' }

$spec = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'exports.json') | ConvertFrom-Json
$paths = @($spec.translationUnits)
$actual = @(
    foreach ($u in $paths) {
        if ($u -cnotmatch '^src/[A-Za-z0-9_]+\.c$') { throw 'Invalid translation unit' }
        $source = Get-Content -LiteralPath (Join-Path $UpstreamDir $u) -Raw
        [regex]::Matches($source, '\bPG_FUNCTION_INFO_V1\((\w+)\);') | ForEach-Object { $_.Groups[1].Value }
    }
)
if ($paths.Count -ne 6 -or $actual.Count -ne 283 -or
    @(Compare-Object ($actual | Sort-Object -Unique) @($spec.functions) -CaseSensitive).Count -ne 0) {
    throw 'Unexpected native source or SQL-visible function roster'
}
if (@($spec.sqlFunctions | Where-Object { $_ -cnotin $actual }).Count -ne 0) { throw 'A SQL-visible C function is not compiled' }
$exports = @('Pg_magic_func') + @($spec.functions | ForEach-Object { $_; "pg_finfo_$_" })
New-Item -ItemType Directory -Path $BuildOutputDir -Force | Out-Null
$def = Join-Path $BuildOutputDir 'ip4r.def'
[IO.File]::WriteAllLines($def, [string[]](@('LIBRARY ip4r','EXPORTS') + @($exports | ForEach-Object { "    $_" })), [Text.Encoding]::ASCII)
[void](Initialize-MsvcEnvironment -RequiredTools @('cl.exe','link.exe','dumpbin.exe'))
$defs = @('/nologo','/O2','/MD','/TC','/std:c17','/DWIN32','/DWIN32_NO_STATUS','/D__WINDOWS__',
    '/D_CRT_SECURE_NO_WARNINGS','/D_CRT_NONSTDC_NO_WARNINGS')
$includeDirs = @('include/server/port/win32_msvc','include/server/port/win32','include/server','include')
$incs = @($includeDirs | ForEach-Object { '/I'+(Join-Path $PgRoot $_) })
$objs = @(
    foreach ($u in $paths) {
        $p = Join-Path $UpstreamDir $u
        $out = Join-Path $BuildOutputDir ([IO.Path]::GetFileNameWithoutExtension($p)+'.obj')
        & cl.exe @defs @incs /c $p "/Fo$out" | ForEach-Object { Write-Host $_ }
        if ($LASTEXITCODE -or -not (Test-Path -LiteralPath $out -PathType Leaf)) { throw "MSVC compilation failed for $u" }
        $out
    }
)
$dll = Join-Path $BuildOutputDir 'ip4r.dll'
$pgLib = Join-Path $PgRoot 'lib/postgres.lib'
if (-not (Test-Path -LiteralPath $pgLib -PathType Leaf)) { throw 'PostgreSQL import library is missing' }
& link.exe /nologo /DLL /MACHINE:X64 "/OUT:$dll" "/DEF:$def" @objs $pgLib
if ($LASTEXITCODE -or -not (Test-Path -LiteralPath $dll -PathType Leaf)) { throw 'MSVC link failed' }
$dump = (& dumpbin.exe /nologo /exports $dll) -join [Environment]::NewLine
if ($LASTEXITCODE) { throw 'MSVC export readback failed' }
foreach ($n in $exports) {
    if ($dump -cnotmatch ('(?m)\s'+[regex]::Escape($n)+'\s*$')) { throw "Missing DLL export: $n" }
}
Write-Host "IP4R_NATIVE_EXPORTS_OK version=2.4.3 sql=2.4 pg=$PostgreSqlMajor functions=$($actual.Count) required_exports=$($exports.Count)"
