[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PgRoot,
    [Parameter(Mandatory = $true)][string]$UpstreamDir,
    [Parameter(Mandatory = $true)][string]$ScwsDir,
    [Parameter(Mandatory = $true)][string]$DistDir,
    [int]$PgMajor = 18
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)

$Name                = 'zhparser'
$ExpectedCommit      = 'dd292fd591edbcb7ebee79d3c3cdc969e9cddced'
$ExpectedTree        = '6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81'
$Version             = '2.3'
$UpstreamTag         = 'v2.3'
$ControlVersion      = '2.3'
$UpstreamRepo        = 'amutu/zhparser'
$LicenseSpdx         = 'PostgreSQL'

$ScwsExpectedCommit  = 'a04ef5e655213eb6b07fb57761d0eac72c281ad4'
$ScwsExpectedTree    = '668fac3b12492fb0bfae5f432c856e4c6fa6565e'
$ScwsVersion         = '1.2.3'
$ScwsRepo            = 'hightman/scws'

function Assert-LastExit([string]$What) {
    if ($LASTEXITCODE -ne 0) { throw "$What failed with exit code $LASTEXITCODE" }
}

function Get-NormalizedTextHash([string]$Path) {
    $text = [IO.File]::ReadAllText($Path, [Text.UTF8Encoding]::new($false)) -replace "`r`n", "`n"
    $bytes = [Text.UTF8Encoding]::new($false).GetBytes($text)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-', '') }
    finally { $sha.Dispose() }
}

function Copy-NormalizedText([string]$Source, [string]$Destination) {
    $text = [IO.File]::ReadAllText($Source, [Text.UTF8Encoding]::new($false)) -replace "`r`n", "`n"
    [IO.File]::WriteAllText($Destination, $text, [Text.UTF8Encoding]::new($false))
}

# ---- pinned upstream zhparser identity ------------------------------------
$head = (& git -C $UpstreamDir rev-parse HEAD).Trim().ToLowerInvariant()
Assert-LastExit 'git rev-parse HEAD (zhparser)'
$tree = (& git -C $UpstreamDir rev-parse 'HEAD^{tree}').Trim().ToLowerInvariant()
Assert-LastExit 'git rev-parse HEAD^{tree} (zhparser)'
if ($head -cne $ExpectedCommit) { throw "Upstream zhparser commit mismatch: $head" }
if ($tree -cne $ExpectedTree)   { throw "Upstream zhparser tree mismatch: $tree" }
$dirty = @(& git -C $UpstreamDir status --porcelain)
Assert-LastExit 'git status (zhparser)'
if ($dirty.Count -ne 0) { throw "Upstream zhparser tree is dirty: $($dirty -join '; ')" }

$expectedBlobs = [ordered]@{
    'COPYRIGHT'                     = '047740bda63daaa3dd99a4a8e984516bb9cd244d'
    'Makefile'                      = '199f34df167a67b8d1ec46188c2d45f4edfcef43'
    'zhparser.control'              = '1e0679084322a69ca91edcd6253fde39c563d9b6'
    'zhparser.c'                    = '77c4c4572922cd3c8c652f442d5ebf835f591599'
    'zhparser.h'                    = 'ba9b0c9725bccb677810561afc658e569bb78e62'
    'dict.utf8.xdb'                 = '5afe1078394164a8b16c425762e4d7345eb6fc0d'
    'rules.utf8.ini'                = '766608c77e9e0fa738d369dc068cb9ae667abba2'
    'zhparser--1.0.sql'             = '152ad1a41d12c4c9415240469586edf2b803d3e0'
    'zhparser--unpackaged--1.0.sql' = '7242154e476a1412c2138b5b6b9635bd5b84a5c5'
    'zhparser--1.0--2.0.sql'        = '9b202fc16b66a9c52cb4b3b6a49a9864f068a42b'
    'zhparser--2.0.sql'             = 'd4183ce3cab180d3156accdde3e8413bfb65fa39'
    'zhparser--2.0--2.1.sql'        = '29460454387d601849fc5a1c926fe886b6e920fd'
    'zhparser--2.1.sql'             = '29e57bd7b6bc5414c71aee97182e50a653e6504d'
    'zhparser--2.1--2.2.sql'        = 'f93c1c239b9cc8daed3c4c22eb2b85d522791fc9'
    'zhparser--2.2.sql'             = 'e2e3e37a929741bde4aa981d89254fbacddf3787'
    'zhparser--2.3.sql'             = 'a718e1bf046725f7d7ca286168b4c427cb12a3f3'
}
foreach ($rel in $expectedBlobs.Keys) {
    $blob = (& git -C $UpstreamDir hash-object -- $rel).Trim().ToLowerInvariant()
    Assert-LastExit "git hash-object zhparser/$rel"
    if ($blob -cne $expectedBlobs[$rel]) {
        throw "Upstream zhparser file is not byte-exact: $rel blob=$blob expected=$($expectedBlobs[$rel])"
    }
}
Write-Host "Upstream zhparser blobs byte-exact ($($expectedBlobs.Count)/$($expectedBlobs.Count))"

# ---- pinned upstream SCWS identity ----------------------------------------
$scwsHead = (& git -C $ScwsDir rev-parse HEAD).Trim().ToLowerInvariant()
Assert-LastExit 'git rev-parse HEAD (scws)'
$scwsTree = (& git -C $ScwsDir rev-parse 'HEAD^{tree}').Trim().ToLowerInvariant()
Assert-LastExit 'git rev-parse HEAD^{tree} (scws)'
if ($scwsHead -cne $ScwsExpectedCommit) { throw "Upstream SCWS commit mismatch: $scwsHead" }
if ($scwsTree -cne $ScwsExpectedTree)   { throw "Upstream SCWS tree mismatch: $scwsTree" }
$scwsDirty = @(& git -C $ScwsDir status --porcelain)
Assert-LastExit 'git status (scws)'
if ($scwsDirty.Count -ne 0) { throw "Upstream SCWS tree is dirty: $($scwsDirty -join '; ')" }

$expectedScwsBlobs = [ordered]@{
    'COPYING'               = 'cca9b78e8fe847ce212879872bd244b345666292'
    'libscws/charset.c'     = '019a305917677f3e7c6950b7ecb8328385d7a130'
    'libscws/crc32.c'       = '7f7191c3aa5d9caf1a87dd732ce9e3c1bb63af7e'
    'libscws/darray.c'      = '3e479d8109bfc3873a2e578ba7ead6f574aa1e82'
    'libscws/lock.c'        = 'f8faaf69e68e079ed28f4428a031709ada1fb7f8'
    'libscws/pool.c'        = '1c333207c57351b64a165527caffce9f000ec49a'
    'libscws/rule.c'        = '7fedda4a368ba75258484bb0661011590b4b229b'
    'libscws/scws.c'        = 'a97e24b464839dd42bf0090fe1f32b6497d87fd5'
    'libscws/xdb.c'         = '71273bdec3639111339779bc318317c53d73a185'
    'libscws/xdict.c'       = 'b9ff078cc5f924b1a68b9ba1a52a681a11ff73d9'
    'libscws/xtree.c'       = '01a8200b5d28407f7ccc9e0000ccee4c25ca9a7c'
    'libscws/config_win32.h'= 'da1c93f2f3e76a8c22159187cc413e20b23a1781'
    'libscws/version.h.in'  = 'faba154e44fc45bcaee854109fb92b76b791875e'
    'libscws/scws.h'        = '319d2f02dea2653c365ff9f4bfce3924d682d3f4'
    'libscws/lock.h'        = '8ab0bda002917190653dbeb33b67c6443cd47985'
}
foreach ($rel in $expectedScwsBlobs.Keys) {
    $blob = (& git -C $ScwsDir hash-object -- $rel).Trim().ToLowerInvariant()
    Assert-LastExit "git hash-object scws/$rel"
    if ($blob -cne $expectedScwsBlobs[$rel]) {
        throw "Upstream SCWS file is not byte-exact: $rel blob=$blob expected=$($expectedScwsBlobs[$rel])"
    }
}
Write-Host "Upstream SCWS blobs byte-exact ($($expectedScwsBlobs.Count)/$($expectedScwsBlobs.Count))"

# Repository copies of upstream license files must match pinned trees
$repoLicenseHash = Get-NormalizedTextHash (Join-Path $PSScriptRoot 'licenses\LICENSE')
$upstreamLicenseHash = Get-NormalizedTextHash (Join-Path $UpstreamDir 'COPYRIGHT')
if ($repoLicenseHash -cne $upstreamLicenseHash) { throw 'licenses/LICENSE differs from upstream COPYRIGHT' }

$repoScwsCopyHash = Get-NormalizedTextHash (Join-Path $PSScriptRoot 'licenses\scws-COPYING')
$upstreamScwsCopyHash = Get-NormalizedTextHash (Join-Path $ScwsDir 'COPYING')
if ($repoScwsCopyHash -cne $upstreamScwsCopyHash) { throw 'licenses/scws-COPYING differs from upstream SCWS COPYING' }
Write-Host 'Repository license copies verified against pinned upstream trees'

$control = Get-Content -LiteralPath (Join-Path $UpstreamDir 'zhparser.control') -Raw
if ($control -cnotmatch "(?m)^default_version\s*=\s*'$ControlVersion'\s*$") {
    throw "Upstream control default_version is not $ControlVersion"
}

# ---- PostgreSQL identity --------------------------------------------------
$pgConfig = Join-Path $PgRoot 'bin\pg_config.exe'
if (-not (Test-Path -LiteralPath $pgConfig)) { throw "pg_config not found: $pgConfig" }
$pgVersion = (& $pgConfig --version).Trim()
Assert-LastExit 'pg_config --version'
if ($pgVersion -notmatch "^PostgreSQL $PgMajor\.") { throw "Expected PostgreSQL $PgMajor, got: $pgVersion" }
$includedirServer = (& $pgConfig --includedir-server).Trim()
$includedir       = (& $pgConfig --includedir).Trim()
$libdir           = (& $pgConfig --libdir).Trim()
$pkglibdir        = (& $pgConfig --pkglibdir).Trim()
$sharedir         = (& $pgConfig --sharedir).Trim()
$bindir           = (& $pgConfig --bindir).Trim()
Write-Host "PostgreSQL: $pgVersion"
Write-Host "pkglibdir=$pkglibdir sharedir=$sharedir libdir=$libdir"

# ---- MSVC build: static libscws + zhparser.dll ----------------------------
$tempRoot = $env:RUNNER_TEMP
if (-not $tempRoot) { $tempRoot = $env:TEMP }
$work = Join-Path $tempRoot 'zhparser-candidate-work'
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
[void][IO.Directory]::CreateDirectory($work)
[void][IO.Directory]::CreateDirectory($DistDir)

# Generate libscws/version.h outside the upstream checkout
$scwsGenDir = Join-Path $work 'scws-gen'
[void][IO.Directory]::CreateDirectory($scwsGenDir)
$versionIn = [IO.File]::ReadAllText((Join-Path $ScwsDir 'libscws\version.h.in'), [Text.UTF8Encoding]::new($false))
$versionOut = $versionIn.Replace('@VERSION@', $ScwsVersion).Replace('@PACKAGE_BUGREPORT@', 'http://www.xunsearch.com/scws')
[IO.File]::WriteAllText((Join-Path $scwsGenDir 'version.h'), $versionOut, [Text.UTF8Encoding]::new($false))

# Exports: Pg_magic_func plus every PG_FUNCTION_INFO_V1 symbol and its pg_finfo_
$sourceText = Get-Content -LiteralPath (Join-Path $UpstreamDir 'zhparser.c') -Raw
$funcNames = @([regex]::Matches($sourceText, 'PG_FUNCTION_INFO_V1\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)') |
    ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique)
if ($funcNames.Count -ne 4) { throw "Unexpected PG_FUNCTION_INFO_V1 symbol count: $($funcNames.Count)" }
$exports = @('Pg_magic_func') + @($funcNames | ForEach-Object { $_; "pg_finfo_$_" })
$defPath = Join-Path $work 'zhparser.def'
[IO.File]::WriteAllLines($defPath,
    [string[]](@('LIBRARY zhparser', 'EXPORTS') + @($exports | ForEach-Object { "    $_" })),
    [Text.Encoding]::ASCII)

$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vsPath = (& $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
Assert-LastExit 'vswhere'
if (-not $vsPath) { throw 'Visual Studio C++ tools not found' }
$vsDevCmd = Join-Path $vsPath 'Common7\Tools\VsDevCmd.bat'
Write-Host "VsDevCmd: $vsDevCmd"

$scwsLibDir     = Join-Path $ScwsDir 'libscws'
$scwsCompatHdr  = Join-Path $PSScriptRoot 'compat\scws-compat.h'
$scwsCompatInc  = Join-Path $PSScriptRoot 'compat\scws'
$zhCompatHdr    = Join-Path $PSScriptRoot 'compat\windows-compat.h'
$scwsSources    = @('charset.c', 'crc32.c', 'darray.c', 'lock.c', 'pool.c',
                    'rule.c', 'scws.c', 'xdb.c', 'xdict.c', 'xtree.c')
$scwsLib        = Join-Path $work 'libscws.lib'
$zhObj          = Join-Path $work 'zhparser.obj'
$dll            = Join-Path $work 'zhparser.dll'

$scwsIncludes = @($scwsCompatInc, $scwsGenDir, $scwsLibDir)
$scwsIncludeArgs = ($scwsIncludes | ForEach-Object { '/I"' + $_ + '"' }) -join ' '

$zhIncludes = @(
    (Join-Path $includedirServer 'port\win32_msvc'),
    (Join-Path $includedirServer 'port\win32'),
    $includedirServer,
    $includedir,
    $scwsGenDir,
    $scwsLibDir,
    $UpstreamDir
)
$zhIncludeArgs = ($zhIncludes | ForEach-Object { '/I"' + $_ + '"' }) -join ' '

$cmdLines = @(
    '@echo off',
    ('call "{0}" -arch=x64 -host_arch=x64 >nul' -f $vsDevCmd),
    'if errorlevel 1 exit /b %errorlevel%',
    'cl 2>&1 | findstr /C:"Version"'
)

$scwsObjs = @()
foreach ($src in $scwsSources) {
    $srcPath = Join-Path $scwsLibDir $src
    $objPath = Join-Path $work ('scws_' + [IO.Path]::GetFileNameWithoutExtension($src) + '.obj')
    $scwsObjs += $objPath
    $cmdLines += ('cl /nologo /O2 /MD /utf-8 /std:c11 /DWIN32 /D_CRT_SECURE_NO_WARNINGS /D_CRT_NONSTDC_NO_WARNINGS /FI"{0}" {1} /c "{2}" /Fo"{3}"' -f
        $scwsCompatHdr, $scwsIncludeArgs, $srcPath, $objPath)
    $cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
}
$scwsObjArgs = ($scwsObjs | ForEach-Object { '"' + $_ + '"' }) -join ' '
$cmdLines += ('lib /nologo /MACHINE:X64 /OUT:"{0}" {1}' -f $scwsLib, $scwsObjArgs)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'

$cmdLines += ('cl /nologo /O2 /MD /utf-8 /std:c11 /DWIN32 /DWIN32_NO_STATUS /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS /D_CRT_NONSTDC_NO_WARNINGS /FI"{0}" {1} /c "{2}" /Fo"{3}"' -f
    $zhCompatHdr, $zhIncludeArgs, (Join-Path $UpstreamDir 'zhparser.c'), $zhObj)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'

$cmdLines += ('link /nologo /DLL /MACHINE:X64 /OUT:"{0}" /DEF:"{1}" "{2}" "{3}" "{4}"' -f
    $dll, $defPath, $zhObj, $scwsLib, (Join-Path $libdir 'postgres.lib'))
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += ('dumpbin /nologo /exports "{0}"' -f $dll)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'
$cmdLines += ('dumpbin /nologo /dependents "{0}"' -f $dll)
$cmdLines += 'if errorlevel 1 exit /b %errorlevel%'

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
if ($dumpText -match '(?i)scws\.dll') {
    throw 'Unexpected dynamic SCWS DLL dependency detected; expected static linking'
}
$dllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dll).Hash.ToLowerInvariant()
$dllSize = (Get-Item -LiteralPath $dll).Length
Write-Host "DLL built: $dllSize bytes sha256=$dllHash; $($exports.Count) exports verified; SCWS statically linked"

# ---- extension SQL + tsearch_data files (upstream v2.3 Makefile lists) ----
$sqlNames = @(
    'zhparser--1.0.sql',
    'zhparser--unpackaged--1.0.sql',
    'zhparser--1.0--2.0.sql',
    'zhparser--2.0.sql',
    'zhparser--2.0--2.1.sql',
    'zhparser--2.1.sql',
    'zhparser--2.1--2.2.sql',
    'zhparser--2.2.sql',
    'zhparser--2.3.sql'
)
$tsearchNames = @('dict.utf8.xdb', 'rules.utf8.ini')

$shareStage = Join-Path $work 'share-extension'
[void][IO.Directory]::CreateDirectory($shareStage)
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'zhparser.control') -Destination $shareStage -Force
foreach ($sqlName in $sqlNames) {
    $srcSql = Join-Path $UpstreamDir $sqlName
    if (-not (Test-Path -LiteralPath $srcSql)) { throw "Upstream SQL missing: $srcSql" }
    Copy-Item -LiteralPath $srcSql -Destination $shareStage -Force
}

$tsearchStage = Join-Path $work 'share-tsearch_data'
[void][IO.Directory]::CreateDirectory($tsearchStage)
foreach ($tsName in $tsearchNames) {
    $srcTs = Join-Path $UpstreamDir $tsName
    if (-not (Test-Path -LiteralPath $srcTs)) { throw "Upstream tsearch_data file missing: $srcTs" }
    Copy-Item -LiteralPath $srcTs -Destination $tsearchStage -Force
}

# ---- smoke against a disposable cluster -----------------------------------
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkglibdir 'zhparser.dll') -Force
$extShare = Join-Path $sharedir 'extension'
Get-ChildItem -LiteralPath $shareStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $extShare -Force
}
$tsearchShare = Join-Path $sharedir 'tsearch_data'
if (-not (Test-Path -LiteralPath $tsearchShare)) { [void][IO.Directory]::CreateDirectory($tsearchShare) }
Get-ChildItem -LiteralPath $tsearchStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $tsearchShare -Force
}

$dataDir = Join-Path $work 'data'
$logFile = Join-Path $work 'postgres.log'
$smokeOutFile = Join-Path $work 'smoke-raw.txt'
$port = 15540 + $PgMajor
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'

$smokeStderr = @()
$prevClientEnc = $env:PGCLIENTENCODING
$env:PGCLIENTENCODING = 'UTF8'
try {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o "-p $port -c listen_addresses=127.0.0.1" -w start
    Assert-LastExit 'pg_ctl start'
    $smokeSql = Join-Path $PSScriptRoot 'tests\smoke.sql'
    $smokeStderr = @(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -At -f $smokeSql -o $smokeOutFile 2>&1)
    $psqlExit = $LASTEXITCODE
    if ($smokeStderr.Count -gt 0) {
        Write-Host '--- psql stderr/notices ---'
        $smokeStderr | ForEach-Object { Write-Host $_ }
    }
    if ($psqlExit -ne 0) { throw "psql smoke failed with exit code $psqlExit" }
} finally {
    $env:PGCLIENTENCODING = $prevClientEnc
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop
    if (Test-Path -LiteralPath $logFile) {
        Write-Host '--- postgres.log (tail) ---'
        Get-Content -LiteralPath $logFile -Tail 30 | ForEach-Object { Write-Host $_ }
    }
}

$smokeText = ([IO.File]::ReadAllText($smokeOutFile, [Text.UTF8Encoding]::new($false)) -replace "`r`n", "`n").TrimEnd("`n")
Write-Host '--- smoke output ---'
Write-Host $smokeText

$stderrText = $smokeStderr -join "`n"
if ($stderrText -match 'zhparser set dict.*failed') {
    throw "Dictionary load failure NOTICE detected: $stderrText"
}

$smokeChecks = @(
    'extversion=2.3',
    'tokentypes_count=26',
    'tokentype_n=n:noun,名词',
    'dict_multiword_ok=true',
    'rules_special_cpp=true',
    'fts_match=true',
    'punct_ignored=true',
    'dropped_clean=true'
)
foreach ($check in $smokeChecks) {
    if ($smokeText -notmatch ('(?m)^' + [regex]::Escape($check) + '$')) {
        throw "Smoke check missing/false: $check"
    }
}
Write-Host "Smoke: all $($smokeChecks.Count) checks true"

# ---- candidate ZIP --------------------------------------------------------
$pkgStage = Join-Path $work 'pkg-stage'
foreach ($d in @('lib', 'share\extension', 'share\tsearch_data', 'licenses')) {
    [void][IO.Directory]::CreateDirectory((Join-Path $pkgStage $d))
}
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkgStage 'lib\zhparser.dll') -Force
Get-ChildItem -LiteralPath $shareStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $pkgStage 'share\extension') -Force
}
Get-ChildItem -LiteralPath $tsearchStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $pkgStage 'share\tsearch_data') -Force
}
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'COPYRIGHT') -Destination (Join-Path $pkgStage 'LICENSE') -Force
Copy-Item -LiteralPath (Join-Path $ScwsDir 'COPYING') -Destination (Join-Path $pkgStage 'licenses\scws-COPYING') -Force
Copy-NormalizedText (Join-Path $PSScriptRoot 'licenses\THIRD-PARTY-NOTICES.md') (Join-Path $pkgStage 'THIRD-PARTY-NOTICES.md')

$dictHash  = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $UpstreamDir 'dict.utf8.xdb')).Hash.ToLowerInvariant()
$rulesHash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $UpstreamDir 'rules.utf8.ini')).Hash.ToLowerInvariant()

$packageInfo = @"
zhparser $Version Windows x64 candidate (unofficial pgextwin build)
Upstream repository: $UpstreamRepo
Upstream tag: $UpstreamTag
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
SCWS dependency (statically linked): $ScwsRepo tag $ScwsVersion
SCWS commit: $ScwsExpectedCommit
SCWS tree: $ScwsExpectedTree
PostgreSQL tested: $pgVersion
Architecture: x64
License: $LicenseSpdx (zhparser) + BSD-3-Clause / PHP-3.01 & UW notices in libscws/lock.c; see LICENSE, licenses/scws-COPYING and THIRD-PARTY-NOTICES.md
zhparser.dll sha256: $dllHash
dict.utf8.xdb sha256: $dictHash
rules.utf8.ini sha256: $rulesHash
Install by copying:
  - lib/zhparser.dll -> PostgreSQL lib directory
  - share/extension/* -> PostgreSQL share/extension directory
  - share/tsearch_data/* -> PostgreSQL share/tsearch_data directory
Then run CREATE EXTENSION zhparser.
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
    'lib/zhparser.dll',
    'share/extension/zhparser.control',
    'share/tsearch_data/dict.utf8.xdb',
    'share/tsearch_data/rules.utf8.ini',
    'LICENSE',
    'licenses/scws-COPYING',
    'THIRD-PARTY-NOTICES.md',
    'package-info.txt'
) + @($sqlNames | ForEach-Object { "share/extension/$_" })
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
    extension          = $Name
    version            = $Version
    controlVersion     = $ControlVersion
    candidateOnly      = $true
    upstreamRepository = $UpstreamRepo
    upstreamTag        = $UpstreamTag
    upstreamCommit     = $ExpectedCommit
    upstreamTree       = $ExpectedTree
    scwsRepository     = $ScwsRepo
    scwsTag            = $ScwsVersion
    scwsCommit         = $ScwsExpectedCommit
    scwsTree           = $ScwsExpectedTree
    scwsLinkage        = 'static'
    postgresql         = $pgVersion
    postgresqlMajor    = $PgMajor
    architecture       = 'x64'
    license            = $LicenseSpdx
    dllBytes           = $dllSize
    dllSha256          = $dllHash
    dictXdbSha256      = $dictHash
    rulesIniSha256     = $rulesHash
    exportsVerified    = $exports.Count
    smokeChecksTrue    = $smokeChecks.Count
    zip                = $zipName
    zipSha256          = $zipHash
    zipEntries         = $entries
}
[IO.File]::WriteAllText((Join-Path $DistDir 'build-info.json'),
    ($info | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
Write-Host 'Candidate build, smoke and packaging complete.'
