[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PgRoot,
    [Parameter(Mandatory = $true)][string]$UpstreamDir,
    [Parameter(Mandatory = $true)][string]$DistDir,
    [int]$PgMajor = 18
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ExpectedCommit = '1bdbf5a3f3c12f257a907670f52690e4fe6f8c91'
$ExpectedTree   = '667054d1fb42fd969f13453bf798000e5e16fa2d'
$Version        = '1.8.7'
$ControlVersion = '1.8'
$AllVersions    = @('1.0', '1.2', '1.3', '1.4', '1.5', '1.6', '1.7', '1.8')

# Compression-library headers, pinned by SHA-256. Only headers are
# downloaded; the libraries themselves are the PostgreSQL-bundled
# DLLs in the PostgreSQL bin directory (import libraries are
# generated from their exports below). Nothing is redistributed.
$HeaderPins = @(
    @{ Name = 'zlib.h';     Url = 'https://raw.githubusercontent.com/madler/zlib/v1.3.1/zlib.h';
       Sha256 = '8a5579af72ea4f427ff00a4150f0ccb3fc5c1e4379f726e101133b1ab9fc600c' },
    @{ Name = 'zconf.h';    Url = 'https://raw.githubusercontent.com/madler/zlib/v1.3.1/zconf.h';
       Sha256 = 'f5134250a67d57459234b63858f0d9d3ef8dcc48e9e1028d3f4fdcf6eae677ae' },
    @{ Name = 'lz4frame.h'; Url = 'https://raw.githubusercontent.com/lz4/lz4/v1.10.0/lib/lz4frame.h';
       Sha256 = 'b845db4b7ee1bfa64b8f641a94f62e7f636a8b5d673cc61766413782283aaad1' },
    @{ Name = 'zstd.h';     Url = 'https://raw.githubusercontent.com/facebook/zstd/v1.5.7/lib/zstd.h';
       Sha256 = '9b4bc8245565c98ccfc61c07749928b57e7c0f6fddb0530c4f6aa1971893d88b' }
)

function Assert-LastExit([string]$What) {
    if ($LASTEXITCODE -ne 0) { throw "$What failed with exit code $LASTEXITCODE" }
}

# ---- pinned upstream identity -------------------------------------------
$head = (& git -C $UpstreamDir rev-parse HEAD).Trim().ToLowerInvariant()
Assert-LastExit 'git rev-parse HEAD'
$tree = (& git -C $UpstreamDir rev-parse 'HEAD^{tree}').Trim().ToLowerInvariant()
Assert-LastExit 'git rev-parse HEAD^{tree}'
if ($head -cne $ExpectedCommit) { throw "Upstream commit mismatch: $head" }
if ($tree -cne $ExpectedTree)   { throw "Upstream tree mismatch: $tree" }
$dirty = @(& git -C $UpstreamDir status --porcelain)
Assert-LastExit 'git status'
if ($dirty.Count -ne 0) { throw "Upstream tree is dirty: $($dirty -join '; ')" }

$expectedBlobs = [ordered]@{
    'LICENSE'                     = '69a61f8a4a9b8cccb1bbd81f43e032a8530b21e5'
    'COPYING'                     = 'b1206fab6cb4322c1d4c245858ab046a807ceb77'
    'pgauditlogtofile.c'          = '0b3bc2ff76885284e950b439d9a1d4c1978896a9'
    'pgauditlogtofile.control.in' = '8b64ebd1774edcba7b903bbb852b15613842e28e'
    'logtofile_log.c'             = '7a6cde01b43d3af9e6c0d7d15a930cde0c6995a5'
}
foreach ($rel in $expectedBlobs.Keys) {
    $blob = (& git -C $UpstreamDir hash-object -- $rel).Trim().ToLowerInvariant()
    Assert-LastExit "git hash-object $rel"
    if ($blob -cne $expectedBlobs[$rel]) {
        throw "Upstream file is not byte-exact: $rel blob=$blob expected=$($expectedBlobs[$rel])"
    }
}
Write-Host 'Upstream LICENSE/COPYING/source/control-template blobs byte-exact (5/5)'

# ---- PostgreSQL identity -------------------------------------------------
$pgConfig = Join-Path $PgRoot 'bin\pg_config.exe'
if (-not (Test-Path -LiteralPath $pgConfig)) { throw "pg_config not found: $pgConfig" }
$pgVersion = (& $pgConfig --version).Trim()
Assert-LastExit 'pg_config --version'
if ($pgVersion -notmatch "^PostgreSQL $PgMajor\.") {
    throw "Expected PostgreSQL $PgMajor, got: $pgVersion"
}
$includedirServer = (& $pgConfig --includedir-server).Trim()
$includedir       = (& $pgConfig --includedir).Trim()
$libdir           = (& $pgConfig --libdir).Trim()
$pkglibdir        = (& $pgConfig --pkglibdir).Trim()
$sharedir         = (& $pgConfig --sharedir).Trim()
$bindir           = (& $pgConfig --bindir).Trim()
Write-Host "PostgreSQL: $pgVersion"
Write-Host "pkglibdir=$pkglibdir sharedir=$sharedir libdir=$libdir bindir=$bindir"

$binDlls = @(Get-ChildItem -LiteralPath $bindir -Filter '*.dll' | ForEach-Object { $_.Name })
Write-Host "PostgreSQL bin DLLs: $($binDlls -join ', ')"
$libLibs = @(Get-ChildItem -LiteralPath $libdir -Filter '*.lib' -ErrorAction SilentlyContinue |
    ForEach-Object { $_.Name })
Write-Host "PostgreSQL lib import libraries: $($libLibs -join ', ')"
foreach ($probe in @('pthread.h', 'unistd.h', 'zlib.h', 'lz4frame.h', 'zstd.h')) {
    $found = @()
    foreach ($dir in @((Join-Path $includedirServer 'port\win32_msvc'),
                       (Join-Path $includedirServer 'port\win32'),
                       $includedirServer, $includedir)) {
        if (Test-Path -LiteralPath (Join-Path $dir $probe)) { $found += $dir }
    }
    Write-Host "Header probe $probe in PostgreSQL include dirs: $($found -join '; ')"
}

# ---- PostgreSQL-bundled compression DLLs ---------------------------------
function Find-BundledDll([string]$Pattern, [string]$What) {
    $matches = @($binDlls | Where-Object { $_ -match $Pattern })
    if ($matches.Count -ne 1) {
        throw "Expected exactly one PostgreSQL-bundled $What DLL matching $Pattern in $bindir, got: $($matches -join ', ')"
    }
    return $matches[0]
}
$zlibDll = Find-BundledDll '^(zlib1|libzlib|zlib)\.dll$' 'zlib'
$lz4Dll  = Find-BundledDll '^(liblz4|lz4)\.dll$' 'LZ4'
$zstdDll = Find-BundledDll '^(libzstd|zstd)\.dll$' 'Zstandard'
Write-Host "PostgreSQL-bundled compression DLLs: $zlibDll, $lz4Dll, $zstdDll"

$work = Join-Path $env:RUNNER_TEMP 'pgauditlogtofile-candidate-work'
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
[void][IO.Directory]::CreateDirectory($work)
[void][IO.Directory]::CreateDirectory($DistDir)

# ---- pinned compression headers (build time only) ------------------------
$headerDir = Join-Path $work 'headers'
[void][IO.Directory]::CreateDirectory($headerDir)
foreach ($pin in $HeaderPins) {
    $dest = Join-Path $headerDir $pin.Name
    Invoke-WebRequest -Uri $pin.Url -OutFile $dest -UseBasicParsing
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dest).Hash.ToLowerInvariant()
    if ($hash -cne $pin.Sha256) {
        throw "Header $($pin.Name) SHA-256 mismatch: $hash expected $($pin.Sha256)"
    }
}
Write-Host 'Compression headers downloaded and SHA-256 verified (4/4)'

# ---- MSVC environment ------------------------------------------------------
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vsPath = (& $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
Assert-LastExit 'vswhere'
if (-not $vsPath) { throw 'Visual Studio C++ tools not found' }
$vsDevCmd = Join-Path $vsPath 'Common7\Tools\VsDevCmd.bat'
Write-Host "VsDevCmd: $vsDevCmd"

function Invoke-VsCmd([string[]]$Lines, [string]$Name) {
    $cmdPath = Join-Path $work "$Name.cmd"
    $all = @('@echo off',
             ('call "{0}" -arch=x64 -host_arch=x64 >nul' -f $vsDevCmd),
             'if errorlevel 1 exit /b %errorlevel%') + $Lines
    [IO.File]::WriteAllLines($cmdPath, [string[]]$all, [Text.Encoding]::ASCII)
    $output = @(& cmd.exe /d /c $cmdPath 2>&1)
    $exit = $LASTEXITCODE
    $output | ForEach-Object { Write-Host $_ }
    return @{ Output = $output; ExitCode = $exit }
}

# ---- import libraries generated from the bundled DLL exports -------------
$requiredSymbols = @{
    $zlibDll = @('compressBound', 'deflateInit2_', 'deflate', 'deflateEnd', 'deflateReset')
    $lz4Dll  = @('LZ4F_compressFrame', 'LZ4F_compressFrameBound', 'LZ4F_isError', 'LZ4F_getErrorName')
    $zstdDll = @('ZSTD_compressBound', 'ZSTD_compressCCtx', 'ZSTD_isError', 'ZSTD_getErrorName')
}
$importLibs = @()
$zstdAdvancedExported = $false
foreach ($dllName in @($zlibDll, $lz4Dll, $zstdDll)) {
    $exportsFile = Join-Path $work "$dllName.exports.txt"
    $probe = Invoke-VsCmd @(
        ('dumpbin /nologo /exports "{0}" > "{1}"' -f (Join-Path $bindir $dllName), $exportsFile),
        'if errorlevel 1 exit /b %errorlevel%'
    ) "probe-$dllName"
    if ($probe.ExitCode -ne 0) { throw "dumpbin /exports failed for $dllName" }
    $symbols = @()
    foreach ($line in (Get-Content -LiteralPath $exportsFile)) {
        if ($line -match '^\s+\d+\s+[0-9A-Fa-f]+\s+[0-9A-Fa-f]{8}\s+([A-Za-z_][A-Za-z0-9_]*)\s*$') {
            $symbols += $Matches[1]
        }
    }
    $symbols = @($symbols | Sort-Object -Unique)
    Write-Host "$dllName exports parsed: $($symbols.Count)"
    foreach ($required in $requiredSymbols[$dllName]) {
        if ($symbols -notcontains $required) {
            throw "PostgreSQL-bundled $dllName does not export required symbol $required"
        }
    }
    if ($dllName -eq $zstdDll) {
        $zstdAdvancedExported = ($symbols -contains 'ZSTD_createCCtx_advanced')
        if (-not $zstdAdvancedExported -and ($symbols -notcontains 'ZSTD_createCCtx')) {
            throw "PostgreSQL-bundled $zstdDll exports neither ZSTD_createCCtx_advanced nor ZSTD_createCCtx"
        }
        Write-Host "ZSTD_createCCtx_advanced exported by bundled $zstdDll : $zstdAdvancedExported"
    }
    $baseName = [IO.Path]::GetFileNameWithoutExtension($dllName)
    $defPath = Join-Path $work "$baseName.def"
    [IO.File]::WriteAllLines($defPath,
        [string[]](@("LIBRARY $baseName", 'EXPORTS') + @($symbols | ForEach-Object { "    $_" })),
        [Text.Encoding]::ASCII)
    $libPath = Join-Path $work "$baseName.lib"
    $libRun = Invoke-VsCmd @(
        ('lib /nologo /def:"{0}" /machine:x64 /out:"{1}"' -f $defPath, $libPath),
        'if errorlevel 1 exit /b %errorlevel%'
    ) "lib-$baseName"
    if ($libRun.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $libPath)) {
        throw "Import library generation failed for $dllName"
    }
    $importLibs += $libPath
}
Write-Host "Import libraries generated from bundled DLL exports: $($importLibs -join ', ')"

# ---- MSVC build of the unmodified upstream sources -----------------------
# Source list from the upstream Makefile OBJS, plus the pgextwin
# pthread shim implementation.
$sources = @('pgauditlogtofile.c', 'logtofile.c', 'logtofile_bgw.c',
             'logtofile_connect.c', 'logtofile_guc.c', 'logtofile_log.c',
             'logtofile_shmem.c', 'logtofile_autoclose.c', 'logtofile_vars.c',
             'logtofile_filename.c', 'logtofile_json.c', 'logtofile_csv.c',
             'logtofile_string_format.c', 'logtofile_execution_memory.c',
             'logtofile_execution_time.c', 'logtofile_execution_hook.c',
             'logtofile_urgentclose.c', 'logtofile_signal_handler.c',
             'logtofile_errordata.c')
foreach ($src in $sources) {
    if (-not (Test-Path -LiteralPath (Join-Path $UpstreamDir $src))) {
        throw "Upstream source missing: $src"
    }
}
$compatDir = Join-Path $PSScriptRoot 'compat'
$compatHeader = Join-Path $compatDir 'windows-compat.h'

$exports = @('Pg_magic_func', '_PG_init', '_PG_fini', 'PgAuditLogToFileMain')
$defPath = Join-Path $work 'pgauditlogtofile.def'
[IO.File]::WriteAllLines($defPath,
    [string[]](@('LIBRARY pgauditlogtofile', 'EXPORTS') + @($exports | ForEach-Object { "    $_" })),
    [Text.Encoding]::ASCII)

$dll = Join-Path $work 'pgauditlogtofile.dll'
$includeFlags = @(
    $compatDir,
    $headerDir,
    (Join-Path $includedirServer 'port\win32_msvc'),
    (Join-Path $includedirServer 'port\win32'),
    $includedirServer,
    $includedir,
    $UpstreamDir
) | ForEach-Object { '/I"{0}"' -f $_ }
$extraDefines = ''
if (-not $zstdAdvancedExported) { $extraDefines = ' /DPGAUDITLOGTOFILE_ZSTD_NO_ADVANCED' }

$cmdLines = @('cl 2>&1 | findstr /C:"Version"')
$objPaths = @()
foreach ($src in $sources) {
    $obj = Join-Path $work ([IO.Path]::GetFileNameWithoutExtension($src) + '.obj')
    $objPaths += $obj
    $cmdLines += ('cl /nologo /O2 /MD /DWIN32 /DWIN32_NO_STATUS /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS /D_CRT_NONSTDC_NO_WARNINGS /DEXTVERSION=\"{0}\"{1} /FI"{2}" {3} /c "{4}" /Fo"{5}"' -f
        $ControlVersion, $extraDefines, $compatHeader,
        ($includeFlags -join ' '), (Join-Path $UpstreamDir $src), $obj)
    $cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
}
$shimObj = Join-Path $work 'windows-pthread.obj'
$objPaths += $shimObj
$cmdLines += ('cl /nologo /O2 /MD /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"{0}" /c "{1}" /Fo"{2}"' -f
    $compatDir, (Join-Path $compatDir 'windows-pthread.c'), $shimObj)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += ('link /nologo /DLL /MACHINE:X64 /OUT:"{0}" /DEF:"{1}" {2} "{3}" {4}' -f
    $dll, $defPath,
    (($objPaths | ForEach-Object { '"{0}"' -f $_ }) -join ' '),
    (Join-Path $libdir 'postgres.lib'),
    (($importLibs | ForEach-Object { '"{0}"' -f $_ }) -join ' '))
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += ('dumpbin /nologo /exports "{0}"' -f $dll)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += ('dumpbin /nologo /dependents "{0}"' -f $dll)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'

$build = Invoke-VsCmd $cmdLines 'build'
if ($build.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $dll)) {
    throw "MSVC build failed with exit code $($build.ExitCode)"
}
$dumpText = $build.Output -join "`n"
foreach ($symbol in $exports) {
    if ($dumpText -notmatch ('(?m)\s' + [regex]::Escape($symbol) + '\s*$')) {
        throw "Required DLL export missing: $symbol"
    }
}
foreach ($dep in @($zlibDll, $lz4Dll, $zstdDll)) {
    if ($dumpText -notmatch [regex]::Escape($dep)) {
        throw "DLL does not depend on PostgreSQL-bundled $dep"
    }
}
$dllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dll).Hash.ToLowerInvariant()
$dllSize = (Get-Item -LiteralPath $dll).Length
Write-Host "DLL built: $dllSize bytes sha256=$dllHash; $($exports.Count) exports verified; depends on $zlibDll/$lz4Dll/$zstdDll (PostgreSQL-bundled)"

# ---- generated control + SQL (upstream Makefile rules) -------------------
$genDir = Join-Path $work 'generated'
[void][IO.Directory]::CreateDirectory($genDir)
$controlTemplate = Get-Content -LiteralPath (Join-Path $UpstreamDir 'pgauditlogtofile.control.in') -Raw
$controlText = $controlTemplate.Replace('@EXTVERSION@', $ControlVersion)
$controlPath = Join-Path $genDir 'pgauditlogtofile.control'
[IO.File]::WriteAllText($controlPath, $controlText, [Text.UTF8Encoding]::new($false))

$sqlNames = @("pgauditlogtofile--$ControlVersion.sql")
for ($i = 0; $i -lt $AllVersions.Count - 1; $i++) {
    $sqlNames += "pgauditlogtofile--$($AllVersions[$i])--$($AllVersions[$i + 1]).sql"
}
foreach ($sqlName in $sqlNames) {
    if ($sqlName -match '--.+-') {
        $toVersion = [regex]::Match($sqlName, '--[^-]+--(.+)\.sql$').Groups[1].Value
        $body = "/* pgauditlogtofile/$sqlName */`n`n" +
                "-- complain if script is sourced in psql, rather than via ALTER EXTENSION`n" +
                "\echo Use `"ALTER EXTENSION pgauditlogtofile UPDATE TO '$toVersion'`" to load this file. \quit`n"
    } else {
        $body = "/* pgauditlogtofile/$sqlName */`n`n" +
                "-- complain if script is sourced in psql, rather than via CREATE EXTENSION`n" +
                "\echo Use `"CREATE EXTENSION pgauditlogtofile VERSION '$ControlVersion'`" to load this file. \quit`n"
    }
    [IO.File]::WriteAllText((Join-Path $genDir $sqlName), $body, [Text.UTF8Encoding]::new($false))
}
Write-Host "Generated control + $($sqlNames.Count) SQL files per upstream Makefile rules"

# ---- smoke against a disposable cluster ----------------------------------
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkglibdir 'pgauditlogtofile.dll') -Force
$extShare = Join-Path $sharedir 'extension'
Copy-Item -LiteralPath $controlPath -Destination $extShare -Force
foreach ($sqlName in $sqlNames) {
    Copy-Item -LiteralPath (Join-Path $genDir $sqlName) -Destination $extShare -Force
}

$dataDir = Join-Path $work 'data'
$logFile = Join-Path $work 'postgres.log'
$port = 55435
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'

function Start-SmokeCluster([string]$LogFilename, [string]$Compression) {
    $opts = "-p $port -c listen_addresses=127.0.0.1 " +
            "-c shared_preload_libraries=pgauditlogtofile " +
            "-c pgaudit.log_directory=auditlog " +
            "-c pgaudit.log_filename=$LogFilename " +
            "-c pgaudit.log_compression=$Compression"
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o $opts -w start
    Assert-LastExit "pg_ctl start ($Compression)"
}
function Stop-SmokeCluster {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop
    Assert-LastExit 'pg_ctl stop'
}
function Invoke-SmokeSql([string]$SqlFile) {
    $output = @(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres `
        -v ON_ERROR_STOP=1 -At -f $SqlFile 2>&1)
    $exit = $LASTEXITCODE
    $output | ForEach-Object { Write-Host $_ }
    if ($exit -ne 0) { throw "psql smoke failed with exit code $exit ($SqlFile)" }
    return $output
}

$smokeOutput = @()
try {
    Start-SmokeCluster 'audit-smoke.log' 'off'
    try {
        $smokeOutput = Invoke-SmokeSql (Join-Path $PSScriptRoot 'tests\smoke.sql')
    } finally {
        Stop-SmokeCluster
    }

    # One restart per compression mode; check the audit file magic.
    $raiseSql = Join-Path $work 'raise-audit.sql'
    [IO.File]::WriteAllText($raiseSql,
        "DO `$`$ BEGIN RAISE LOG 'AUDIT: SESSION,1,1,READ,SELECT,,,SELECT 1,<not logged>'; END `$`$;`n",
        [Text.UTF8Encoding]::new($false))
    $compressionChecks = @(
        @{ Mode = 'gzip'; Ext = 'gz';  Magic = @(0x1F, 0x8B) },
        @{ Mode = 'lz4';  Ext = 'lz4'; Magic = @(0x04, 0x22, 0x4D, 0x18) },
        @{ Mode = 'zstd'; Ext = 'zst'; Magic = @(0x28, 0xB5, 0x2F, 0xFD) }
    )
    foreach ($check in $compressionChecks) {
        Start-SmokeCluster "audit-smoke-$($check.Mode).log" $check.Mode
        try {
            [void](Invoke-SmokeSql $raiseSql)
        } finally {
            Stop-SmokeCluster
        }
        $auditFile = Join-Path $dataDir "auditlog\audit-smoke-$($check.Mode).log.$($check.Ext)"
        if (-not (Test-Path -LiteralPath $auditFile)) {
            throw "Compressed audit file not created: $auditFile"
        }
        $bytes = [IO.File]::ReadAllBytes($auditFile)
        if ($bytes.Length -le $check.Magic.Count) {
            throw "Compressed audit file too small: $auditFile ($($bytes.Length) bytes)"
        }
        for ($i = 0; $i -lt $check.Magic.Count; $i++) {
            if ($bytes[$i] -ne $check.Magic[$i]) {
                throw "Compressed audit file magic mismatch for $($check.Mode): $auditFile"
            }
        }
        Write-Host "Compression smoke $($check.Mode): $($bytes.Length) bytes, magic verified"
        $smokeOutput += "compression_$($check.Mode)=true"
    }
} finally {
    if (Test-Path -LiteralPath $logFile) {
        Write-Host '--- postgres.log (tail) ---'
        Get-Content -LiteralPath $logFile -Tail 30 | ForEach-Object { Write-Host $_ }
    }
}
$smokeText = $smokeOutput -join "`n"
$smokeChecks = @('extversion=1.8', 'guc_log_directory=auditlog',
                 'guc_log_filename=audit-smoke.log', 'guc_log_format=csv',
                 'guc_log_compression=off', 'audit_file_exists=true',
                 'audit_file_has_session=true', 'audit_file_has_select=true',
                 'compression_gzip=true', 'compression_lz4=true',
                 'compression_zstd=true')
foreach ($check in $smokeChecks) {
    if ($smokeText -notmatch [regex]::Escape($check)) { throw "Smoke check missing/false: $check" }
}
Write-Host "Smoke: all $($smokeChecks.Count) checks true"

# ---- candidate ZIP ---------------------------------------------------------
$notice = @"
pgauditlogtofile $Version - unofficial Windows x64 candidate build by pgextwin
(not an official upstream release; not yet a formal pgextwin inclusion)

Upstream: fmbiete/pgauditlogtofile
Upstream tag: v$Version (extension/control version $ControlVersion)
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL: $pgVersion (major $PgMajor)
Architecture: Windows x64
License: PostgreSQL License; see LICENSE and COPYING for the full
texts and copyright notices, which must appear in all copies.

Upstream source files are unmodified. pgextwin additions are the
compat/ Windows shims (pthread surface, GNU attribute drop,
sleep/umask mapping) and this packaging; see THIRD-PARTY-NOTICES.md.

Runtime requirements: load via shared_preload_libraries after
pgaudit (pgAudit is not bundled here). Optional audit-log
compression uses the PostgreSQL-bundled $zlibDll / $lz4Dll /
$zstdDll from the PostgreSQL bin directory; they are not bundled.
"@
$thirdParty = @"
Third-party notices for the pgauditlogtofile $Version Windows x64 candidate

1. pgauditlogtofile (fmbiete/pgauditlogtofile v$Version,
   commit $ExpectedCommit)
   PostgreSQL License. Verbatim texts: LICENSE and COPYING at the
   ZIP root (copyright Francisco Miguel Biete Banon, the PostgreSQL
   Global Development Group, the Regents of the University of
   California, and 2ndQuadrant Ltd. for the pglog-derived parts).

2. zlib 1.3.1 (header used at build time; runtime library is the
   PostgreSQL-bundled $zlibDll, not redistributed here)
   Copyright (c) 1995-2022 Jean-loup Gailly and Mark Adler.
   License text: licenses/ZLIB-LICENSE.txt.

3. LZ4 1.10.0 (lz4frame.h used at build time; runtime library is
   the PostgreSQL-bundled $lz4Dll, not redistributed here)
   Copyright (c) 2011-2020 Yann Collet. BSD 2-Clause license for
   the library. License texts: licenses/LZ4-LICENSE.txt and
   licenses/LZ4-LIB-LICENSE.txt.

4. Zstandard 1.5.7 (zstd.h used at build time; runtime library is
   the PostgreSQL-bundled $zstdDll, not redistributed here)
   Copyright (c) Meta Platforms, Inc. and affiliates. BSD license.
   License text: licenses/ZSTD-LICENSE.txt.

5. pgAudit (runtime dependency, loaded before pgauditlogtofile in
   shared_preload_libraries) is not bundled in this ZIP.
"@

$pkgStage = Join-Path $work 'pkg-stage'
foreach ($d in @('lib', 'share\extension', 'licenses')) {
    [void][IO.Directory]::CreateDirectory((Join-Path $pkgStage $d))
}
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkgStage 'lib\pgauditlogtofile.dll') -Force
Copy-Item -LiteralPath $controlPath `
    -Destination (Join-Path $pkgStage 'share\extension\pgauditlogtofile.control') -Force
foreach ($sqlName in $sqlNames) {
    Copy-Item -LiteralPath (Join-Path $genDir $sqlName) `
        -Destination (Join-Path $pkgStage "share\extension\$sqlName") -Force
}
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'LICENSE') `
    -Destination (Join-Path $pkgStage 'LICENSE') -Force
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'COPYING') `
    -Destination (Join-Path $pkgStage 'COPYING') -Force
foreach ($lic in @('ZLIB-LICENSE.txt', 'LZ4-LICENSE.txt', 'LZ4-LIB-LICENSE.txt', 'ZSTD-LICENSE.txt')) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot "licenses\$lic") `
        -Destination (Join-Path $pkgStage "licenses\$lic") -Force
}
[IO.File]::WriteAllText((Join-Path $pkgStage 'NOTICE.md'), $notice, [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $pkgStage 'THIRD-PARTY-NOTICES.md'), $thirdParty, [Text.UTF8Encoding]::new($false))
$packageInfo = @"
pgauditlogtofile $Version Windows x64 candidate (unofficial pgextwin build)
Upstream repository: fmbiete/pgauditlogtofile
Upstream tag: v$Version (extension/control version $ControlVersion)
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL tested: $pgVersion
Architecture: x64
License: PostgreSQL License; see LICENSE, COPYING, NOTICE.md,
THIRD-PARTY-NOTICES.md
Runtime requirements: shared_preload_libraries with pgaudit loaded
first (pgAudit not bundled); compression uses PostgreSQL-bundled
$zlibDll / $lz4Dll / $zstdDll (not bundled).
pgauditlogtofile.dll sha256: $dllHash
Install by copying lib/pgauditlogtofile.dll to the PostgreSQL lib
directory and share/extension files to the PostgreSQL
share/extension directory, adding 'pgaudit,pgauditlogtofile' to
shared_preload_libraries, restarting, then CREATE EXTENSION
pgauditlogtofile.
"@
[IO.File]::WriteAllText((Join-Path $pkgStage 'package-info.txt'), $packageInfo, [Text.UTF8Encoding]::new($false))

$zipName = "pgauditlogtofile-$Version-pg$PgMajor-windows-x64-candidate.zip"
$zipPath = Join-Path $DistDir $zipName
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
Compress-Archive -Path (Join-Path $pkgStage '*') -DestinationPath $zipPath -Force

Add-Type -AssemblyName System.IO.Compression.FileSystem
function Get-ZipEntries([string]$Path) {
    $archive = [IO.Compression.ZipFile]::OpenRead($Path)
    try { return @($archive.Entries | ForEach-Object { $_.FullName -replace '\\', '/' }) }
    finally { $archive.Dispose() }
}
$entries = Get-ZipEntries $zipPath
$entries | ForEach-Object { Write-Host "zip: $_" }
$requiredEntries = @('lib/pgauditlogtofile.dll',
                     'share/extension/pgauditlogtofile.control',
                     'LICENSE', 'COPYING', 'NOTICE.md',
                     'THIRD-PARTY-NOTICES.md', 'package-info.txt',
                     'licenses/ZLIB-LICENSE.txt', 'licenses/LZ4-LICENSE.txt',
                     'licenses/LZ4-LIB-LICENSE.txt', 'licenses/ZSTD-LICENSE.txt') +
    @($sqlNames | ForEach-Object { "share/extension/$_" })
foreach ($required in $requiredEntries) {
    if ($entries -notcontains $required) { throw "Candidate ZIP missing entry: $required" }
}
$zipHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
Write-Host "Candidate ZIP: $zipName sha256=$zipHash"

[IO.File]::WriteAllText((Join-Path $DistDir 'smoke-output.txt'),
    ($smokeText + "`n"), [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $DistDir 'SHA256SUMS.txt'),
    "$zipHash  $zipName`n", [Text.Encoding]::ASCII)
$info = [ordered]@{
    extension = 'pgauditlogtofile'; version = $Version; candidateOnly = $true
    upstreamRepository = 'fmbiete/pgauditlogtofile'; upstreamTag = "v$Version"
    upstreamCommit = $ExpectedCommit; upstreamTree = $ExpectedTree
    controlVersion = $ControlVersion
    postgresql = $pgVersion; postgresqlMajor = $PgMajor; architecture = 'x64'
    license = 'PostgreSQL'
    bundledCompressionDlls = @($zlibDll, $lz4Dll, $zstdDll)
    compressionLibrariesRedistributed = $false
    zstdCreateCCtxAdvancedExported = $zstdAdvancedExported
    dllBytes = $dllSize; dllSha256 = $dllHash; exportsVerified = $exports.Count
    smokeChecksTrue = $smokeChecks.Count; zip = $zipName; zipSha256 = $zipHash
    zipEntries = $entries
}
[IO.File]::WriteAllText((Join-Path $DistDir 'build-info.json'),
    ($info | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
Write-Host 'Candidate build, smoke and packaging complete.'
