[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PgRoot,
    [Parameter(Mandatory = $true)][string]$UpstreamDir,
    [Parameter(Mandatory = $true)][string]$DistDir,
    [Parameter(Mandatory = $false)][ValidateSet(15, 16, 17, 18, 19)][int]$PostgreSqlMajor = 18
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ExpectedCommit = 'a1632a27e8de149c5bad4a40e11d0c4a8db41804'
$ExpectedTree   = '1a6d44954a01b37cf101ae681d62008bb20b511c'
$Version        = '1.8.0'
$ControlVersion = '1.8'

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

# byte-exactness of the files that enter the candidate/source ZIPs
# (guards against CRLF conversion on the Windows runner)
$expectedBlobs = [ordered]@{
    'LICENSE'                = 'a612ad9813b006ce81d1ee438dd784da99a54007'
    'pg_uuidv7.c'            = '9593999d6fae35ea3aff959e4c7742ef60442b7c'
    'pg_uuidv7.control'      = '0b129591d162deee25384b91f81582cab5ece80b'
    'sql/pg_uuidv7--1.8.sql' = '9a553cb86a18f4db519c7d417e2d642ae6953591'
}
foreach ($rel in $expectedBlobs.Keys) {
    $blob = (& git -C $UpstreamDir hash-object -- $rel).Trim().ToLowerInvariant()
    Assert-LastExit "git hash-object $rel"
    if ($blob -cne $expectedBlobs[$rel]) {
        throw "Upstream file is not byte-exact: $rel blob=$blob expected=$($expectedBlobs[$rel])"
    }
}
Write-Host 'Upstream LICENSE/source/control/SQL blobs byte-exact (4/4)'

$control = Get-Content -LiteralPath (Join-Path $UpstreamDir 'pg_uuidv7.control') -Raw
if ($control -cnotmatch "(?m)^default_version\s*=\s*'$ControlVersion'\s*$") {
    throw 'Upstream control default_version is not 1.8'
}

# ---- PostgreSQL major identity ------------------------------------------
$pgConfig = Join-Path $PgRoot 'bin\pg_config.exe'
if (-not (Test-Path -LiteralPath $pgConfig)) { throw "pg_config not found: $pgConfig" }
$pgVersion = (& $pgConfig --version).Trim()
Assert-LastExit 'pg_config --version'
if ($pgVersion -notmatch ('^PostgreSQL ' + $PostgreSqlMajor + '\.')) { throw "Expected PostgreSQL $PostgreSqlMajor, got: $pgVersion" }
$includedirServer = (& $pgConfig --includedir-server).Trim()
$includedir       = (& $pgConfig --includedir).Trim()
$libdir           = (& $pgConfig --libdir).Trim()
$pkglibdir        = (& $pgConfig --pkglibdir).Trim()
$sharedir         = (& $pgConfig --sharedir).Trim()
$bindir           = (& $pgConfig --bindir).Trim()
Write-Host "PostgreSQL: $pgVersion"
Write-Host "pkglibdir=$pkglibdir sharedir=$sharedir libdir=$libdir"

# ---- MSVC build of the unmodified upstream source ------------------------
$work = Join-Path $env:RUNNER_TEMP "pg_uuidv7-candidate-work-pg$PostgreSqlMajor"
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
[void][IO.Directory]::CreateDirectory($work)
[void][IO.Directory]::CreateDirectory($DistDir)

$exports = @(
    'Pg_magic_func',
    'uuid_generate_v7', 'pg_finfo_uuid_generate_v7',
    'uuid_v7_to_timestamptz', 'pg_finfo_uuid_v7_to_timestamptz',
    'uuid_v7_to_timestamp', 'pg_finfo_uuid_v7_to_timestamp',
    'uuid_timestamptz_to_v7', 'pg_finfo_uuid_timestamptz_to_v7',
    'uuid_timestamp_to_v7', 'pg_finfo_uuid_timestamp_to_v7'
)
$defPath = Join-Path $work 'pg_uuidv7.def'
[IO.File]::WriteAllLines($defPath,
    [string[]](@('LIBRARY pg_uuidv7', 'EXPORTS') + @($exports | ForEach-Object { "    $_" })),
    [Text.Encoding]::ASCII)

$shim = Join-Path $PSScriptRoot 'windows-clock-shim.h'
$obj  = Join-Path $work 'pg_uuidv7.obj'
$dll  = Join-Path $work 'pg_uuidv7.dll'

$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vsPath = (& $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
Assert-LastExit 'vswhere'
if (-not $vsPath) { throw 'Visual Studio C++ tools not found' }
$vsDevCmd = Join-Path $vsPath 'Common7\Tools\VsDevCmd.bat'
Write-Host "VsDevCmd: $vsDevCmd"

$clPrefix = if ($PostgreSqlMajor -ge 19) { 'cl /nologo /std:c11 ' } else { 'cl /nologo ' }
$cmdLines = @(
    '@echo off',
    ('call "{0}" -arch=x64 -host_arch=x64 >nul' -f $vsDevCmd),
    'if errorlevel 1 exit /b %errorlevel%',
    'cl 2>&1 | findstr /C:"Version"',
    ($clPrefix + '/O2 /MD /DWIN32 /DWIN32_NO_STATUS /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS /D_CRT_NONSTDC_NO_WARNINGS /FI"{0}" /I"{1}" /I"{2}" /I"{3}" /I"{4}" /I"{5}" /c "{6}" /Fo"{7}"' -f
        $shim,
        (Join-Path $includedirServer 'port\win32_msvc'),
        (Join-Path $includedirServer 'port\win32'),
        $includedirServer,
        $includedir,
        $UpstreamDir,
        (Join-Path $UpstreamDir 'pg_uuidv7.c'),
        $obj),
    'if errorlevel 1 exit /b %errorlevel%',
    ('link /nologo /DLL /MACHINE:X64 /OUT:"{0}" /DEF:"{1}" "{2}" "{3}"' -f
        $dll, $defPath, $obj, (Join-Path $libdir 'postgres.lib')),
    'if errorlevel 1 exit /b %errorlevel%',
    ('dumpbin /nologo /exports "{0}"' -f $dll),
    'if errorlevel 1 exit /b %errorlevel%',
    ('dumpbin /nologo /dependents "{0}"' -f $dll),
    'if errorlevel 1 exit /b %errorlevel%'
)
$cmdPath = Join-Path $work 'build.cmd'
[IO.File]::WriteAllLines($cmdPath, [string[]]$cmdLines, [Text.Encoding]::ASCII)
$buildOutput = @(& cmd.exe /d /c $cmdPath 2>&1)
$buildExit = $LASTEXITCODE
$buildOutput | ForEach-Object { Write-Host $_ }
if ($buildExit -ne 0 -or -not (Test-Path -LiteralPath $dll)) {
    throw "MSVC build failed with exit code $buildExit"
}
$dumpText = $buildOutput -join "`n"
foreach ($symbol in $exports) {
    if ($dumpText -notmatch ('(?m)\s' + [regex]::Escape($symbol) + '\s*$')) {
        throw "Required DLL export missing: $symbol"
    }
}
$dllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dll).Hash.ToLowerInvariant()
$dllSize = (Get-Item -LiteralPath $dll).Length
Write-Host "DLL built: $dllSize bytes sha256=$dllHash; $($exports.Count) exports verified"

# ---- smoke against a disposable cluster ----------------------------------
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkglibdir 'pg_uuidv7.dll') -Force
$extShare = Join-Path $sharedir 'extension'
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'pg_uuidv7.control') -Destination $extShare -Force
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'sql\pg_uuidv7--1.8.sql') -Destination $extShare -Force

$dataDir = Join-Path $work 'data'
$logFile = Join-Path $work 'postgres.log'
$port = 55400 + $PostgreSqlMajor
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'
$smokeOutput = @()
try {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o "-p $port -c listen_addresses=127.0.0.1" -w start
    Assert-LastExit 'pg_ctl start'
    $smokeSql = Join-Path $PSScriptRoot 'tests\smoke.sql'
    $smokeOutput = @(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres `
        -v ON_ERROR_STOP=1 -At -f $smokeSql 2>&1)
    $psqlExit = $LASTEXITCODE
    $smokeOutput | ForEach-Object { Write-Host $_ }
    if ($psqlExit -ne 0) { throw "psql smoke failed with exit code $psqlExit" }
} finally {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop
    if (Test-Path -LiteralPath $logFile) {
        Write-Host '--- postgres.log (tail) ---'
        Get-Content -LiteralPath $logFile -Tail 20 | ForEach-Object { Write-Host $_ }
    }
}
$smokeText = $smokeOutput -join "`n"
foreach ($check in @('extversion=1.8', 'generate_version_variant=true', 'generate_recent=true',
                     'extract_timestamptz_vector=true', 'extract_timestamp_vector=true',
                     'construct_timestamptz_zero=true', 'construct_timestamp_zero=true',
                     'roundtrip_timestamptz=true', 'roundtrip_timestamp=true')) {
    if ($smokeText -notmatch [regex]::Escape($check)) { throw "Smoke check missing/false: $check" }
}
Write-Host 'Smoke: all 9 checks true'

# ---- MPL-2.0 corresponding source + candidate ZIP -------------------------
$notice = @"
pg_uuidv7 $Version - unofficial Windows x64 candidate build by pgextwin
(not an official upstream release; not yet a formal pgextwin inclusion)

Upstream: fboulnois/pg_uuidv7
Upstream tag: v$Version
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL: $pgVersion (major $PostgreSqlMajor)
Architecture: Windows x64
License: Mozilla Public License 2.0 (MPL-2.0); see LICENSE for the full text.

Corresponding source: SOURCES/pg_uuidv7-$Version-corresponding-source.zip in this ZIP
contains the complete upstream source tree at the pinned commit above,
plus the pgextwin build additions under pgextwin/ (windows-clock-shim.h,
build-candidate.ps1, MODIFICATIONS.md, NOTICE). No upstream source
file was modified; see MODIFICATIONS.md.
"@
$modifications = @"
Modifications relative to upstream fboulnois/pg_uuidv7 v$Version
(commit $ExpectedCommit, tree $ExpectedTree)

Upstream source files: UNMODIFIED. pg_uuidv7.c, pg_uuidv7.control and
sql/pg_uuidv7--1.8.sql are byte-identical to the pinned upstream tree.

Additions made by pgextwin for the Windows candidate build:
1. windows-clock-shim.h - new file, force-included ahead of the
   unmodified pg_uuidv7.c at compile time. MSVC has no
   clock_gettime(CLOCK_REALTIME, ...); the shim maps that call onto the
   C11 timespec_get(TIME_UTC) provided by MSVC. This is the only
   behavioural addition and it only supplies the realtime clock read
   that upstream already performs on other platforms.
2. build-candidate.ps1 - new file; the exact MSVC build, smoke test
   and packaging script used to produce this candidate ZIP.
3. NOTICE / MODIFICATIONS.md - new files; origin and change notices.
4. A linker .def export list (Pg_magic_func plus the five
   PG_FUNCTION_INFO_V1 functions and their pg_finfo_ symbols) generated
   by build-candidate.ps1; no source change.
"@

$srcStage = Join-Path $work 'source-stage'
$srcRoot = Join-Path $srcStage "pg_uuidv7-$Version"
[void][IO.Directory]::CreateDirectory($srcRoot)
Get-ChildItem -LiteralPath $UpstreamDir -Force |
    Where-Object { $_.Name -cne '.git' } |
    ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $srcRoot -Recurse -Force }
$addDir = Join-Path $srcRoot 'pgextwin'
[void][IO.Directory]::CreateDirectory($addDir)
Copy-Item -LiteralPath $shim -Destination $addDir -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'build-candidate.ps1') -Destination $addDir -Force
[IO.File]::WriteAllText((Join-Path $addDir 'NOTICE'), $notice, [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $addDir 'MODIFICATIONS.md'), $modifications, [Text.UTF8Encoding]::new($false))

$pkgStage = Join-Path $work 'pkg-stage'
foreach ($d in @('lib', 'share\extension', 'SOURCES')) {
    [void][IO.Directory]::CreateDirectory((Join-Path $pkgStage $d))
}
$sourceZipInPkg = Join-Path $pkgStage "SOURCES\pg_uuidv7-$Version-corresponding-source.zip"
Compress-Archive -Path $srcRoot -DestinationPath $sourceZipInPkg -Force

Copy-Item -LiteralPath $dll -Destination (Join-Path $pkgStage 'lib\pg_uuidv7.dll') -Force
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'pg_uuidv7.control') `
    -Destination (Join-Path $pkgStage 'share\extension\pg_uuidv7.control') -Force
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'sql\pg_uuidv7--1.8.sql') `
    -Destination (Join-Path $pkgStage 'share\extension\pg_uuidv7--1.8.sql') -Force
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'LICENSE') `
    -Destination (Join-Path $pkgStage 'LICENSE') -Force
[IO.File]::WriteAllText((Join-Path $pkgStage 'NOTICE'), $notice, [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $pkgStage 'MODIFICATIONS.md'), $modifications, [Text.UTF8Encoding]::new($false))
$packageInfo = @"
pg_uuidv7 $Version Windows x64 candidate (unofficial pgextwin build)
Upstream repository: fboulnois/pg_uuidv7
Upstream tag: v$Version
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL tested: $pgVersion
Architecture: x64
License: MPL-2.0; see LICENSE, NOTICE, MODIFICATIONS.md
Corresponding source: SOURCES/pg_uuidv7-$Version-corresponding-source.zip
pg_uuidv7.dll sha256: $dllHash
Install by copying lib/pg_uuidv7.dll to the PostgreSQL lib directory and
share/extension files to the PostgreSQL share/extension directory, then
run CREATE EXTENSION pg_uuidv7.
"@
[IO.File]::WriteAllText((Join-Path $pkgStage 'package-info.txt'), $packageInfo, [Text.UTF8Encoding]::new($false))

$zipName = "pg_uuidv7-$Version-pg$PostgreSqlMajor-windows-x64-candidate.zip"
$zipPath = Join-Path $DistDir $zipName
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
Compress-Archive -Path (Join-Path $pkgStage '*') -DestinationPath $zipPath -Force

# verify candidate ZIP and embedded source ZIP membership
Add-Type -AssemblyName System.IO.Compression.FileSystem
function Get-ZipEntries([string]$Path) {
    $archive = [IO.Compression.ZipFile]::OpenRead($Path)
    try { return @($archive.Entries | ForEach-Object { $_.FullName -replace '\\', '/' }) }
    finally { $archive.Dispose() }
}
$entries = Get-ZipEntries $zipPath
$entries | ForEach-Object { Write-Host "zip: $_" }
foreach ($required in @('lib/pg_uuidv7.dll', 'share/extension/pg_uuidv7.control',
                        'share/extension/pg_uuidv7--1.8.sql', 'LICENSE', 'NOTICE',
                        'MODIFICATIONS.md', 'package-info.txt',
                        "SOURCES/pg_uuidv7-$Version-corresponding-source.zip")) {
    if ($entries -notcontains $required) { throw "Candidate ZIP missing entry: $required" }
}
$sourceEntries = Get-ZipEntries $sourceZipInPkg
$sourceEntries | ForEach-Object { Write-Host "source-zip: $_" }
foreach ($required in @("pg_uuidv7-$Version/LICENSE", "pg_uuidv7-$Version/pg_uuidv7.c",
                        "pg_uuidv7-$Version/pg_uuidv7.control",
                        "pg_uuidv7-$Version/sql/pg_uuidv7--1.8.sql",
                        "pg_uuidv7-$Version/pgextwin/windows-clock-shim.h",
                        "pg_uuidv7-$Version/pgextwin/build-candidate.ps1",
                        "pg_uuidv7-$Version/pgextwin/MODIFICATIONS.md",
                        "pg_uuidv7-$Version/pgextwin/NOTICE")) {
    if ($sourceEntries -notcontains $required) { throw "Source ZIP missing entry: $required" }
}
$zipHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
$sourceZipHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $sourceZipInPkg).Hash.ToLowerInvariant()
Write-Host "Candidate ZIP: $zipName sha256=$zipHash"
Write-Host "Embedded source ZIP sha256=$sourceZipHash"

[IO.File]::WriteAllText((Join-Path $DistDir 'smoke-output.txt'),
    ($smokeText + "`n"), [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $DistDir 'SHA256SUMS.txt'),
    "$zipHash  $zipName`n", [Text.Encoding]::ASCII)
$info = [ordered]@{
    extension = 'pg_uuidv7'; version = $Version; candidateOnly = $true
    upstreamRepository = 'fboulnois/pg_uuidv7'; upstreamTag = "v$Version"
    upstreamCommit = $ExpectedCommit; upstreamTree = $ExpectedTree
    postgresql = $pgVersion; postgresqlMajor = $PostgreSqlMajor; architecture = 'x64'; license = 'MPL-2.0'
    dllBytes = $dllSize; dllSha256 = $dllHash; exportsVerified = $exports.Count
    smokeChecksTrue = 9; zip = $zipName; zipSha256 = $zipHash
    embeddedSourceZipSha256 = $sourceZipHash
    zipEntries = $entries; sourceZipEntries = $sourceEntries
}
[IO.File]::WriteAllText((Join-Path $DistDir 'build-info.json'),
    ($info | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
Write-Host 'Candidate build, smoke and packaging complete.'
