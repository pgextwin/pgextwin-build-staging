[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PgRoot,
    [Parameter(Mandatory = $true)][string]$UpstreamDir,
    [Parameter(Mandatory = $true)][string]$BoostDir,
    [Parameter(Mandatory = $true)][string]$DistDir,
    [int]$PgMajor = 18
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Name           = 'pgagent'
$ExpectedCommit = '5b10c3d435d3f92ccc2f05b69ff10516ef3154e0'
$ExpectedTree   = '19a74e50635b7c43f6ee132ca8be50232ffc8abe'
$UpstreamTag    = 'pgagent-4.2.3'
$Version        = '4.2.3'
$VersionMajor   = 4
$VersionMinor   = 2
$ControlVersion = '4.2'
$UpstreamRepo   = 'pgadmin-org/pgagent'
$LicenseSpdx    = 'PostgreSQL'
$BoostVersion   = '1.93.0'

function Assert-LastExit([string]$What) {
    if ($LASTEXITCODE -ne 0) { throw "$What failed with exit code $LASTEXITCODE" }
}

function Get-NormalizedTextHash([string]$Path) {
    $text = [IO.File]::ReadAllText($Path) -replace "`r`n", "`n"
    $bytes = [Text.UTF8Encoding]::new($false).GetBytes($text)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-', '') }
    finally { $sha.Dispose() }
}

function Copy-NormalizedText([string]$Source, [string]$Destination) {
    $text = [IO.File]::ReadAllText($Source) -replace "`r`n", "`n"
    [IO.File]::WriteAllText($Destination, $text, [Text.UTF8Encoding]::new($false))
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
    'LICENSE'                          = '34e41f0c924afe3471c4b859778558e930381868'
    'README'                           = 'a8aa1b27495ff311c0aa635e5c97de7ad12ecca1'
    'CMakeLists.txt'                   = 'b56d796aa84077845b170cbad1605e06acad4986'
    'cmake/MakeExt.cmake'              = 'ab99ed2ff75af21a06340317b85288188c64e9ed'
    'pgagent.control.in'               = 'e029e02a923486ce72a7c5d698ed87ccb849e860'
    'connection.cpp'                   = '1c036b81f2bae6af92ab23015f8381ce58b14ee2'
    'job.cpp'                          = 'ecbeef0f13deef18c813d539dd657e3a6778258d'
    'misc.cpp'                         = '8ee9b44ff2de527e97384ea90618e2704bd20f80'
    'pgAgent.cpp'                      = '454ba72e630fb41fd47dba3c8d11a0e8e7b9b829'
    'precomp.cpp'                      = 'ca856c531d75909fdb64ba3b35950f789a296f62'
    'win32.cpp'                        = '13264aed1a802cc0f4841ff127c3bd4e19ce62b9'
    'pgAgent.rc'                       = 'cd2e38a7207fb72e719be6931c1ce6b16cada033'
    'pgaevent/pgaevent.c'              = '08711e935610db8b9de9f84f6cda2fedc12ff40e'
    'pgaevent/pgaevent.def'            = 'db19464c541fb29ad47ce5e8dd33a0b143aa1ef4'
    'pgaevent/pgamsgevent.rc'          = 'f0fbe37e2f3f562bc17ca99e96efd6978e6b2c00'
    'pgaevent/MSG00001.bin'            = '6ac08e5dc692359adc1156f251c77ed9420d8e72'
    'sql/pgagent.sql'                  = '25207d2aa4201234086b4c0b05de892d743fdbf6'
    'sql/pgagent--3.4--4.2.sql'        = '9aba667fb0506e8790b4e3ccf8172247b4fcc5f6'
    'sql/pgagent--4.0--4.2.sql'        = 'cd95f51e2247838088466ca4787e03f39d7846b4'
    'sql/pgagent--4.1--4.2.sql'        = 'c9158be2131c93f8a4db76d457b840907aaf499f'
    'sql/pgagent--unpackaged--4.2.sql' = '187bf26522814c933310a125ca36c6a0c68d66b8'
}
foreach ($rel in $expectedBlobs.Keys) {
    $blob = (& git -C $UpstreamDir hash-object -- $rel).Trim().ToLowerInvariant()
    Assert-LastExit "git hash-object $rel"
    if ($blob -cne $expectedBlobs[$rel]) {
        throw "Upstream file is not byte-exact: $rel blob=$blob expected=$($expectedBlobs[$rel])"
    }
}
Write-Host "Upstream LICENSE/source/control/SQL blobs byte-exact ($($expectedBlobs.Count)/$($expectedBlobs.Count))"

# Repository copies of upstream LICENSE and Boost LICENSE_1_0.txt must match.
$repoLicenseHash = Get-NormalizedTextHash (Join-Path $PSScriptRoot 'licenses\LICENSE')
$upstreamLicenseHash = Get-NormalizedTextHash (Join-Path $UpstreamDir 'LICENSE')
if ($repoLicenseHash -cne $upstreamLicenseHash) { throw 'licenses/LICENSE differs from upstream LICENSE' }

$boostLicensePath = Join-Path $BoostDir 'LICENSE_1_0.txt'
if (-not (Test-Path -LiteralPath $boostLicensePath)) { throw "Boost LICENSE_1_0.txt not found: $boostLicensePath" }
$repoBoostLicenseHash = Get-NormalizedTextHash (Join-Path $PSScriptRoot 'licenses\boost-LICENSE_1_0.txt')
$upstreamBoostLicenseHash = Get-NormalizedTextHash $boostLicensePath
if ($repoBoostLicenseHash -cne $upstreamBoostLicenseHash) { throw 'licenses/boost-LICENSE_1_0.txt differs from Boost LICENSE_1_0.txt' }
Write-Host 'Repository LICENSE and boost-LICENSE_1_0.txt verified identical to upstream sources'

# ---- PostgreSQL identity --------------------------------------------------
$pgConfig = Join-Path $PgRoot 'bin\pg_config.exe'
if (-not (Test-Path -LiteralPath $pgConfig)) { throw "pg_config not found: $pgConfig" }
$pgVersion = (& $pgConfig --version).Trim()
Assert-LastExit 'pg_config --version'
if ($pgVersion -notmatch "^PostgreSQL $PgMajor\.") { throw "Expected PostgreSQL $PgMajor, got: $pgVersion" }
$includedir = (& $pgConfig --includedir).Trim()
$libdir     = (& $pgConfig --libdir).Trim()
$sharedir   = (& $pgConfig --sharedir).Trim()
$bindir     = (& $pgConfig --bindir).Trim()
Write-Host "PostgreSQL: $pgVersion"
Write-Host "includedir=$includedir libdir=$libdir sharedir=$sharedir bindir=$bindir"

# ---- work directories and Visual Studio environment -----------------------
$tempRoot = $env:RUNNER_TEMP
if (-not $tempRoot) { $tempRoot = $env:TEMP }
$work = Join-Path $tempRoot 'pgagent-candidate-work'
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
[void][IO.Directory]::CreateDirectory($work)
[void][IO.Directory]::CreateDirectory($DistDir)

$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vsPath = (& $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
Assert-LastExit 'vswhere'
if (-not $vsPath) { throw 'Visual Studio C++ tools not found' }
$vsDevCmd = Join-Path $vsPath 'Common7\Tools\VsDevCmd.bat'
Write-Host "VsDevCmd: $vsDevCmd"

# ---- build static Boost libraries required by pgagent.exe -----------------
$boostStageLib = Join-Path $BoostDir 'stage\lib'
$boostCmdLines = @(
    '@echo off',
    ('call "{0}" -arch=x64 -host_arch=x64 >nul' -f $vsDevCmd),
    'if errorlevel 1 exit /b %errorlevel%',
    ('cd /d "{0}"' -f $BoostDir),
    'if errorlevel 1 exit /b %errorlevel%',
    'if not exist b2.exe call bootstrap.bat',
    'if errorlevel 1 exit /b %errorlevel%',
    'b2.exe -j%NUMBER_OF_PROCESSORS% --with-filesystem --with-thread --with-date_time --with-chrono --with-atomic toolset=msvc address-model=64 variant=release link=static runtime-link=shared threading=multi define=_WIN32_WINNT=0x0601 stage',
    'if errorlevel 1 exit /b %errorlevel%'
)
$boostCmdPath = Join-Path $work 'build-boost.cmd'
[IO.File]::WriteAllLines($boostCmdPath, [string[]]$boostCmdLines, [Text.Encoding]::ASCII)
Write-Host "Building static Boost $BoostVersion libraries (filesystem, thread, date_time, chrono, atomic)..."
& cmd.exe /d /c $boostCmdPath
Assert-LastExit 'Boost b2 static build'

$boostLibs = @(Get-ChildItem -LiteralPath $boostStageLib -Filter 'libboost_*.lib' -ErrorAction SilentlyContinue)
if ($boostLibs.Count -lt 2) { throw "Expected static Boost libraries in $boostStageLib, found $($boostLibs.Count)" }
Write-Host ("Boost static libs built ({0}): {1}" -f $boostLibs.Count, (($boostLibs | ForEach-Object { $_.Name }) -join ', '))

# ---- MSVC build of unmodified upstream pgagent.exe and pgaevent.dll -------
$exe = Join-Path $work 'pgagent.exe'
$eventDll = Join-Path $work 'pgaevent.dll'
$compat = Join-Path $PSScriptRoot 'windows-compat.h'

$cppFiles = @('connection.cpp', 'job.cpp', 'misc.cpp', 'pgAgent.cpp', 'precomp.cpp', 'win32.cpp')
$includes = @(
    $UpstreamDir,
    (Join-Path $UpstreamDir 'include'),
    $includedir,
    $BoostDir
)
$includeArgs = ($includes | ForEach-Object { '/I"' + $_ + '"' }) -join ' '

$cmdLines = @(
    '@echo off',
    ('call "{0}" -arch=x64 -host_arch=x64 >nul' -f $vsDevCmd),
    'if errorlevel 1 exit /b %errorlevel%',
    'cl 2>&1 | findstr /C:"Version"'
)
$objList = @()
foreach ($cpp in $cppFiles) {
    $srcPath = Join-Path $UpstreamDir $cpp
    $objPath = Join-Path $work ([IO.Path]::ChangeExtension($cpp, '.obj'))
    $objList += $objPath
    $cmdLines += ('cl /nologo /O2 /MD /EHsc /std:c++17 /DWIN32 /D_WIN32_WINNT=0x0601 /DPGAGENT_VERSION_MAJOR={0} /DPGAGENT_VERSION="\"{1}\"" /D_CRT_SECURE_NO_WARNINGS /D_SCL_SECURE_NO_WARNINGS /FI"{2}" {3} /c "{4}" /Fo"{5}"' -f
        $VersionMajor, $Version, $compat, $includeArgs, $srcPath, $objPath)
    $cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
}

$pgAgentRes = Join-Path $work 'pgAgent.res'
$cmdLines += ('pushd "{0}"' -f $UpstreamDir)
$cmdLines += ('rc /nologo /fo"{0}" pgAgent.rc' -f $pgAgentRes)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += 'popd'

$objArgs = ($objList | ForEach-Object { '"' + $_ + '"' }) -join ' '
$cmdLines += ('link /nologo /MACHINE:X64 /SUBSYSTEM:CONSOLE /OUT:"{0}" /LIBPATH:"{1}" /LIBPATH:"{2}" {3} "{4}" libpq.lib advapi32.lib ws2_32.lib mswsock.lib bcrypt.lib' -f
    $exe, $boostStageLib, $libdir, $objArgs, $pgAgentRes)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'

# Build pgaevent.dll (Windows Event Log message resource DLL)
$pgaeventObj = Join-Path $work 'pgaevent.obj'
$pgaeventRes = Join-Path $work 'pgamsgevent.res'
$cmdLines += ('cl /nologo /O2 /MD /DWIN32 /D_CRT_SECURE_NO_WARNINGS /c "{0}" /Fo"{1}"' -f
    (Join-Path $UpstreamDir 'pgaevent\pgaevent.c'), $pgaeventObj)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += ('pushd "{0}"' -f (Join-Path $UpstreamDir 'pgaevent'))
$cmdLines += ('rc /nologo /fo"{0}" pgamsgevent.rc' -f $pgaeventRes)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += 'popd'
$cmdLines += ('link /nologo /DLL /MACHINE:X64 /OUT:"{0}" /DEF:"{1}" "{2}" "{3}"' -f
    $eventDll, (Join-Path $UpstreamDir 'pgaevent\pgaevent.def'), $pgaeventObj, $pgaeventRes)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'

$cmdLines += 'echo === pgagent.exe dependents ==='
$cmdLines += ('dumpbin /nologo /dependents "{0}"' -f $exe)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += 'echo === pgaevent.dll dependents ==='
$cmdLines += ('dumpbin /nologo /dependents "{0}"' -f $eventDll)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'

$cmdPath = Join-Path $work 'build-pgagent.cmd'
[IO.File]::WriteAllLines($cmdPath, [string[]]$cmdLines, [Text.Encoding]::ASCII)
$buildOutput = @(& cmd.exe /d /c $cmdPath 2>&1)
$buildExit = $LASTEXITCODE
$buildOutput | ForEach-Object { Write-Host $_ }
if ($buildExit -ne 0 -or -not (Test-Path -LiteralPath $exe) -or -not (Test-Path -LiteralPath $eventDll)) {
    throw "MSVC build failed with exit code $buildExit"
}
$dumpText = $buildOutput -join "`n"
if ($dumpText -match '(?i)boost_.*\.dll') {
    throw 'pgagent.exe unexpectedly depends on dynamic Boost DLL(s)'
}
if ($dumpText -notmatch '(?i)LIBPQ\.dll') {
    throw 'pgagent.exe missing expected LIBPQ.dll dependency'
}

$exeHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $exe).Hash.ToLowerInvariant()
$exeSize = (Get-Item -LiteralPath $exe).Length
$eventDllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $eventDll).Hash.ToLowerInvariant()
$eventDllSize = (Get-Item -LiteralPath $eventDll).Length
Write-Host "pgagent.exe built: $exeSize bytes sha256=$exeHash"
Write-Host "pgaevent.dll built: $eventDllSize bytes sha256=$eventDllHash"

# ---- extension control & SQL via unmodified upstream cmake/MakeExt.cmake --
$shareStage = Join-Path $work 'share-extension'
[void][IO.Directory]::CreateDirectory($shareStage)
Push-Location -LiteralPath $shareStage
try {
    $cmakeSourceDir = $UpstreamDir -replace '\\', '/'
    & cmake "-DMAJOR_VERSION=$VersionMajor" "-DMINOR_VERSION=$VersionMinor" "-DPGAGENT_SOURCE_DIR=$cmakeSourceDir" -P (Join-Path $UpstreamDir 'cmake\MakeExt.cmake')
    Assert-LastExit 'cmake MakeExt.cmake'
} finally {
    Pop-Location
}

$generatedControl = Join-Path $shareStage 'pgagent.control'
$generatedSql     = Join-Path $shareStage "pgagent--$ControlVersion.sql"
if (-not (Test-Path -LiteralPath $generatedControl)) { throw "Generated control missing: $generatedControl" }
if (-not (Test-Path -LiteralPath $generatedSql))     { throw "Generated SQL missing: $generatedSql" }
$controlText = Get-Content -LiteralPath $generatedControl -Raw
if ($controlText -cnotmatch "(?m)^default_version\s*=\s*'$ControlVersion'\s*$") {
    throw "Generated control default_version is not $ControlVersion"
}

$upgradeSqlNames = @(
    'pgagent--3.4--4.2.sql',
    'pgagent--4.0--4.2.sql',
    'pgagent--4.1--4.2.sql',
    'pgagent--unpackaged--4.2.sql'
)
foreach ($sqlName in $upgradeSqlNames) {
    $srcSql = Join-Path $UpstreamDir "sql\$sqlName"
    if (-not (Test-Path -LiteralPath $srcSql)) { throw "Upstream SQL missing: $srcSql" }
    Copy-Item -LiteralPath $srcSql -Destination $shareStage -Force
}
$allExtensionSqlNames = @("pgagent--$ControlVersion.sql") + $upgradeSqlNames

# ---- smoke Part A: SQL extension install against a disposable PG18 cluster -
$extShare = Join-Path $sharedir 'extension'
Get-ChildItem -LiteralPath $shareStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $extShare -Force
}

$dataDir = Join-Path $work 'data'
$logFile = Join-Path $work 'postgres.log'
$port = 15540 + $PgMajor
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'
$sqlSmokeOutput = @()
try {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o "-p $port -c listen_addresses=127.0.0.1" -w start
    Assert-LastExit 'pg_ctl start'
    $smokeSql = Join-Path $PSScriptRoot 'tests\smoke.sql'
    $sqlSmokeOutput = @(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -At -f $smokeSql 2>&1)
    $psqlExit = $LASTEXITCODE
    $sqlSmokeOutput | ForEach-Object { Write-Host $_ }
    if ($psqlExit -ne 0) { throw "psql smoke failed with exit code $psqlExit" }
} finally {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop
    if (Test-Path -LiteralPath $logFile) {
        Write-Host '--- postgres.log (tail) ---'
        Get-Content -LiteralPath $logFile -Tail 20 | ForEach-Object { Write-Host $_ }
    }
}
$sqlSmokeText = $sqlSmokeOutput -join "`n"
$sqlSmokeChecks = @(
    'extversion=4.2',
    'schema_version=4',
    'jobclass_count=5',
    'leap_2024=true',
    'leap_2025=false',
    'jobnextrun_computed=true'
)
foreach ($check in $sqlSmokeChecks) {
    if ($sqlSmokeText -notmatch [regex]::Escape($check)) { throw "SQL smoke check missing/false: $check" }
}
Write-Host "SQL smoke: all $($sqlSmokeChecks.Count) checks true"

# ---- smoke Part B: harmless pgagent.exe invocations (NO service install) ---
$origPath = $env:PATH
$daemonSmokeLines = @()
try {
    $env:PATH = "$bindir;$origPath"

    $verOut = @(& $exe DEBUG -v 2>&1)
    $verExit = $LASTEXITCODE
    $verText = $verOut -join "`n"
    Write-Host '=== pgagent.exe DEBUG -v ==='
    $verOut | ForEach-Object { Write-Host $_ }
    if ($verExit -ne 0) { throw "pgagent.exe DEBUG -v failed with exit code $verExit" }
    if ($verText -notmatch 'PostgreSQL Scheduling Agent' -or $verText -notmatch ("Version:\s*" + [regex]::Escape($Version))) {
        throw "Unexpected pgagent.exe DEBUG -v output: $verText"
    }

    $usageOut = @(& $exe 2>&1)
    $usageExit = $LASTEXITCODE
    $usageText = $usageOut -join "`n"
    Write-Host '=== pgagent.exe (usage) ==='
    $usageOut | ForEach-Object { Write-Host $_ }
    if ($usageExit -ne 0) { throw "pgagent.exe usage failed with exit code $usageExit" }
    if ($usageText -notmatch 'Usage:' -or $usageText -notmatch 'DEBUG \[options\] <connect-string>') {
        throw "Unexpected pgagent.exe usage output: $usageText"
    }

    $daemonSmokeLines += '=== pgagent.exe DEBUG -v (exit=0, no service registered) ==='
    $daemonSmokeLines += $verOut
    $daemonSmokeLines += '=== pgagent.exe (no args usage, exit=0, no service registered) ==='
    $daemonSmokeLines += $usageOut
} finally {
    $env:PATH = $origPath
}
Write-Host 'Daemon CLI smoke: DEBUG -v and usage checks passed without registering any Windows service'

# ---- candidate ZIP ------------------------------------------------------------
$pkgStage = Join-Path $work 'pkg-stage'
foreach ($d in @('bin', 'share\extension', 'licenses')) {
    [void][IO.Directory]::CreateDirectory((Join-Path $pkgStage $d))
}
Copy-Item -LiteralPath $exe -Destination (Join-Path $pkgStage 'bin\pgagent.exe') -Force
Copy-Item -LiteralPath $eventDll -Destination (Join-Path $pkgStage 'bin\pgaevent.dll') -Force
Get-ChildItem -LiteralPath $shareStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $pkgStage 'share\extension') -Force
}
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'sql\pgagent.sql') -Destination (Join-Path $pkgStage 'share\pgagent.sql') -Force
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'LICENSE') -Destination (Join-Path $pkgStage 'LICENSE') -Force
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'README') -Destination (Join-Path $pkgStage 'UPSTREAM-README') -Force
Copy-Item -LiteralPath $boostLicensePath -Destination (Join-Path $pkgStage 'licenses\boost-LICENSE_1_0.txt') -Force
Copy-NormalizedText (Join-Path $PSScriptRoot 'licenses\THIRD-PARTY-NOTICES.md') (Join-Path $pkgStage 'THIRD-PARTY-NOTICES.md')

$packageInfo = @"
pgagent $Version Windows x64 candidate (unofficial pgextwin build)
WARNING: Upstream pgadmin-org/pgagent is ARCHIVED and [DEPRECATED].
Upstream recommends pg_cron instead. This is a candidate-only build and
not a formal pgextwin inclusion.

Upstream repository: $UpstreamRepo (archived, deprecated)
Upstream tag: $UpstreamTag
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL tested: $pgVersion
Architecture: x64
Boost statically linked: $BoostVersion (BSL-1.0)
License: $LicenseSpdx; see LICENSE, licenses/boost-LICENSE_1_0.txt and
THIRD-PARTY-NOTICES.md

bin/pgagent.exe sha256: $exeHash
bin/pgaevent.dll sha256: $eventDllHash

Bundled form:
- share/extension/* (pgagent.control default_version=$ControlVersion + SQL scripts)
- share/pgagent.sql (standalone SQL)
- bin/pgagent.exe (daemon executable; requires PostgreSQL libpq.dll in bin/ or PATH)
- bin/pgaevent.dll (Windows Event Log message resource DLL)

Windows service registration (pgagent.exe INSTALL ...) and scheduled-task
setup are NOT performed or included by this package.
"@
[IO.File]::WriteAllText((Join-Path $pkgStage 'package-info.txt'), $packageInfo, [Text.UTF8Encoding]::new($false))

$zipName = "$Name-$Version-pg$PgMajor-windows-x64-candidate.zip"
$zipPath = Join-Path $DistDir $zipName
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
Compress-Archive -Path (Join-Path $pkgStage '*') -DestinationPath $zipPath -Force

Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::OpenRead($zipPath)
try { $entries = @($archive.Entries | ForEach-Object { $_.FullName -replace '\\', '/' }) }
finally { $archive.Dispose() }
$entries | ForEach-Object { Write-Host "zip: $_" }

$requiredEntries = @(
    'bin/pgagent.exe',
    'bin/pgaevent.dll',
    'share/extension/pgagent.control',
    'share/pgagent.sql',
    'LICENSE',
    'licenses/boost-LICENSE_1_0.txt',
    'THIRD-PARTY-NOTICES.md',
    'UPSTREAM-README',
    'package-info.txt'
) + @($allExtensionSqlNames | ForEach-Object { "share/extension/$_" })
foreach ($required in $requiredEntries) {
    if ($entries -notcontains $required) { throw "Candidate ZIP missing entry: $required" }
}
$zipHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
Write-Host "Candidate ZIP: $zipName sha256=$zipHash"

$combinedSmoke = @(
    '=== SQL smoke (disposable PG18 cluster) ===',
    $sqlSmokeText
) + $daemonSmokeLines
[IO.File]::WriteAllText((Join-Path $DistDir 'smoke-output.txt'),
    (($combinedSmoke -join "`n") + "`n"), [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $DistDir 'SHA256SUMS.txt'),
    "$zipHash  $zipName`n", [Text.Encoding]::ASCII)

$info = [ordered]@{
    extension             = $Name
    version               = $Version
    controlVersion        = $ControlVersion
    candidateOnly         = $true
    upstreamArchived      = $true
    upstreamDeprecated    = $true
    upstreamRepository    = $UpstreamRepo
    upstreamTag           = $UpstreamTag
    upstreamCommit        = $ExpectedCommit
    upstreamTree          = $ExpectedTree
    postgresql            = $pgVersion
    postgresqlMajor       = $PgMajor
    architecture          = 'x64'
    license               = $LicenseSpdx
    boostVersion          = $BoostVersion
    boostLinkage          = 'static'
    serviceSetupIncluded  = $false
    pgagentExeBytes       = $exeSize
    pgagentExeSha256      = $exeHash
    pgaeventDllBytes      = $eventDllSize
    pgaeventDllSha256     = $eventDllHash
    sqlSmokeChecksTrue    = $sqlSmokeChecks.Count
    daemonCliChecksPassed = $true
    zip                   = $zipName
    zipSha256             = $zipHash
    zipEntries            = $entries
}
[IO.File]::WriteAllText((Join-Path $DistDir 'build-info.json'),
    ($info | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
Write-Host 'Candidate build, smoke and packaging complete.'
