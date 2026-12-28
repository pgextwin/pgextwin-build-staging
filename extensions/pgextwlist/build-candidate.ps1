[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PgRoot,
    [Parameter(Mandatory = $true)][string]$UpstreamDir,
    [Parameter(Mandatory = $true)][string]$DistDir,
    [ValidateSet(19)][int]$PgMajor = 19
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
function Assert-LastExit([string]$What) {
    if ($LASTEXITCODE -ne 0) { throw "$What failed with exit code $LASTEXITCODE" }
}
function Assert-Pinned([string]$Commit, [string]$Tree, [hashtable]$Blobs) {
    $head = (& git -C $UpstreamDir rev-parse HEAD).Trim().ToLowerInvariant(); Assert-LastExit 'git rev-parse HEAD'
    $tree = (& git -C $UpstreamDir rev-parse 'HEAD^{tree}').Trim().ToLowerInvariant(); Assert-LastExit 'git rev-parse tree'
    if ($head -cne $Commit) { throw "Upstream commit mismatch: $head" }
    if ($tree -cne $Tree) { throw "Upstream tree mismatch: $tree" }
    $dirty = @(& git -C $UpstreamDir status --porcelain); Assert-LastExit 'git status'
    if ($dirty.Count -ne 0) { throw "Upstream tree is dirty: $($dirty -join '; ')" }
    foreach ($rel in $Blobs.Keys) {
        $blob = (& git -C $UpstreamDir hash-object -- $rel).Trim().ToLowerInvariant(); Assert-LastExit "git hash-object $rel"
        if ($blob -cne $Blobs[$rel]) { throw "Upstream file is not byte-exact: $rel blob=$blob" }
    }
    Write-Host "Upstream pinned identity and $($Blobs.Count) blobs byte-exact"
}
$pgConfig = Join-Path $PgRoot 'bin\pg_config.exe'
if (-not (Test-Path -LiteralPath $pgConfig)) { throw "pg_config not found: $pgConfig" }
$pgVersion = (& $pgConfig --version).Trim(); Assert-LastExit 'pg_config --version'
if ($pgVersion -notmatch "^PostgreSQL $PgMajor\.") { throw "Expected PostgreSQL $PgMajor, got: $pgVersion" }
$includedirServer = (& $pgConfig --includedir-server).Trim()
$includedir = (& $pgConfig --includedir).Trim()
$libdir = (& $pgConfig --libdir).Trim()
$pkglibdir = (& $pgConfig --pkglibdir).Trim()
$sharedir = (& $pgConfig --sharedir).Trim()
$bindir = (& $pgConfig --bindir).Trim()
Write-Host "PostgreSQL: $pgVersion pkglibdir=$pkglibdir sharedir=$sharedir"
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vsPath = (& $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
Assert-LastExit 'vswhere'
if (-not $vsPath) { throw 'Visual Studio C++ tools not found' }
$vsDevCmd = Join-Path $vsPath 'Common7\Tools\VsDevCmd.bat'
function Invoke-BuildCmd([string]$Work, [string[]]$Lines) {
    $cmdPath = Join-Path $Work 'build.cmd'
    [IO.File]::WriteAllLines($cmdPath, [string[]](@('@echo off', ('call "{0}" -arch=x64 -host_arch=x64 >nul' -f $vsDevCmd), 'if errorlevel 1 exit /b %errorlevel%') + $Lines), [Text.Encoding]::ASCII)
    $out = @(& cmd.exe /d /c $cmdPath 2>&1); $code = $LASTEXITCODE
    $out | ForEach-Object { Write-Host $_ }
    if ($code -ne 0) { throw "MSVC build failed with exit code $code" }
    return ($out -join "`n")
}
function Assert-Exports([string]$DumpText, [string[]]$Exports) {
    foreach ($s in $Exports) {
        if ($DumpText -notmatch ('(?m)\s' + [regex]::Escape($s) + '\s*$')) { throw "Required DLL export missing: $s" }
    }
    Write-Host "$($Exports.Count) exports verified"
}
function Get-ZipEntries([string]$Path) {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $a = [IO.Compression.ZipFile]::OpenRead($Path)
    try { return @($a.Entries | ForEach-Object { $_.FullName -replace '\\', '/' }) } finally { $a.Dispose() }
}

$ExpectedCommit = '729f8bf99a38d43004750d8debfd28de2fca936d'
$ExpectedTree = 'ff62f8cdc3c094fd850f3292caf4adeecbdd2130'
$Version = '1.20'
Assert-Pinned $ExpectedCommit $ExpectedTree @{
    'README.md' = '341b253c8cf7896ece9c888a2e215533d3b957c6'
    'pgextwlist.c' = '0f34e188e1ae2110aa56a63508b2963e0a27bc19'
    'utils.c' = '258727611f3e3b22f3c7025548b91c90a1b2251d'
}
$work = Join-Path $env:RUNNER_TEMP 'pgextwlist-candidate-work'
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
[void][IO.Directory]::CreateDirectory($work); [void][IO.Directory]::CreateDirectory($DistDir)
# Windows candidate patch: upstream includes <sys/stat.h> before
# postgres.h, which redefines struct stat against PostgreSQL's
# port/win32_port.h under MSVC. Applied to a copy; the pinned
# upstream checkout stays byte-exact.
$srcCopy = Join-Path $work 'src'
[void][IO.Directory]::CreateDirectory($srcCopy)
Get-ChildItem -LiteralPath $UpstreamDir -Force | Where-Object { $_.Name -cne '.git' } |
    ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $srcCopy -Recurse -Force }
& git -C $srcCopy apply --whitespace=nowarn (Join-Path $PSScriptRoot 'patches\windows-stat-include.patch')
Assert-LastExit 'git apply windows-stat-include.patch'
Write-Host 'Windows stat-include patch applied to source copy'
$exports = @('Pg_magic_func', '_PG_init')
$defPath = Join-Path $work 'pgextwlist.def'
[IO.File]::WriteAllLines($defPath, [string[]](@('LIBRARY pgextwlist', 'EXPORTS') + @($exports | ForEach-Object { "    $_" })), [Text.Encoding]::ASCII)
$dll = Join-Path $work 'pgextwlist.dll'
$compat = Join-Path $PSScriptRoot 'compat'
$incs = @($compat, $srcCopy, (Join-Path $includedirServer 'port\win32_msvc'), (Join-Path $includedirServer 'port\win32'), $includedirServer, $includedir, $UpstreamDir) |
    ForEach-Object { '/I"{0}"' -f $_ }
$lines = @('cl 2>&1 | findstr /C:"Version"')
foreach ($src in @('pgextwlist.c', 'utils.c')) {
    $obj = Join-Path $work ([IO.Path]::GetFileNameWithoutExtension($src) + '.obj')
    $lines += ('cl /nologo /O2 /MD /TC /std:c17 /DWIN32 /DWIN32_NO_STATUS /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS /D_CRT_NONSTDC_NO_WARNINGS {0} /c "{1}" /Fo"{2}"' -f ($incs -join ' '), (Join-Path $srcCopy $src), $obj)
    $lines += 'if errorlevel 1 exit /b %errorlevel%'
}
$lines += ('link /nologo /DLL /MACHINE:X64 /OUT:"{0}" /DEF:"{1}" "{2}" "{3}" "{4}"' -f $dll, $defPath, (Join-Path $work 'pgextwlist.obj'), (Join-Path $work 'utils.obj'), (Join-Path $libdir 'postgres.lib'))
$lines += 'if errorlevel 1 exit /b %errorlevel%'
$lines += ('dumpbin /nologo /exports "{0}"' -f $dll); $lines += 'if errorlevel 1 exit /b %errorlevel%'
$lines += ('dumpbin /nologo /dependents "{0}"' -f $dll); $lines += 'if errorlevel 1 exit /b %errorlevel%'
$dumpText = Invoke-BuildCmd $work $lines
if (-not (Test-Path -LiteralPath $dll)) { throw 'DLL not produced' }
Assert-Exports $dumpText $exports
$dllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dll).Hash.ToLowerInvariant()
$dllSize = (Get-Item -LiteralPath $dll).Length
Write-Host "DLL built: $dllSize bytes sha256=$dllHash"

# smoke: preload plugin in a disposable cluster
$pluginsDir = Join-Path $pkglibdir 'plugins'
[void][IO.Directory]::CreateDirectory($pluginsDir)
Copy-Item -LiteralPath $dll -Destination (Join-Path $pluginsDir 'pgextwlist.dll') -Force
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkglibdir 'pgextwlist.dll') -Force
$dataDir = Join-Path $work 'data'; $logFile = Join-Path $work 'postgres.log'; $port = 55434
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'
$smokeOutput = @()
try {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o "-p $port -c listen_addresses=127.0.0.1 -c session_preload_libraries=pgextwlist -c extwlist.extensions=dblink" -w start
    Assert-LastExit 'pg_ctl start'
    $smokeOutput = @(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -At -f (Join-Path $PSScriptRoot 'tests\smoke.sql') 2>&1)
    $psqlExit = $LASTEXITCODE
    $smokeOutput | ForEach-Object { Write-Host $_ }
    if ($psqlExit -ne 0) { throw "psql smoke failed with exit code $psqlExit" }
} finally {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop
    if (Test-Path -LiteralPath $logFile) { Get-Content -LiteralPath $logFile -Tail 20 | ForEach-Object { Write-Host $_ } }
}
$smokeText = $smokeOutput -join "`n"
foreach ($check in @('guc_extensions=dblink', 'smoke_user_is_super=false', 'whitelisted_dblink_installed=true',
                     'nonwhitelisted_postgres_fdw_blocked=t', 'nonwhitelisted_not_installed=true',
                     'whitelisted_dblink_dropped=true')) {
    if ($smokeText -notmatch [regex]::Escape($check)) { throw "Smoke check missing/false: $check" }
}
Write-Host 'Smoke: all 9 checks true'

$notice = @"
pgextwlist $Version - unofficial Windows x64 candidate build by pgextwin
(not an official upstream release; not yet a formal pgextwin inclusion)

Upstream: dimitri/pgextwlist, tag v$Version
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL: $pgVersion (major $PgMajor), Windows x64
License: PostgreSQL Licence (declared in upstream README.md and source
headers; Copyright Dimitri Fontaine, 2011-2013). See LICENSE.
The only source modification is patches/windows-stat-include.patch
(removing the pre-postgres.h <sys/stat.h> include that redefines
struct stat under MSVC), applied at build time to a copy and included
in the embedded source ZIP under pgextwin/patches/. compat/unistd.h
is an added MSVC shim found via an extra include directory.
Corresponding source: source/pgextwlist-$Version-source.zip in this ZIP.
Install: copy lib/plugins/pgextwlist.dll into the PostgreSQL lib/plugins
directory, set local_preload_libraries (or session_preload_libraries)
to pgextwlist and extwlist.extensions to the whitelist. There is no
CREATE EXTENSION pgextwlist.
"@
$srcStage = Join-Path $work 'source-stage'; $srcRoot = Join-Path $srcStage "pgextwlist-$Version"
[void][IO.Directory]::CreateDirectory($srcRoot)
Get-ChildItem -LiteralPath $UpstreamDir -Force | Where-Object { $_.Name -cne '.git' } |
    ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $srcRoot -Recurse -Force }
$addDir = Join-Path $srcRoot 'pgextwin'; [void][IO.Directory]::CreateDirectory((Join-Path $addDir 'compat'))
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'compat\unistd.h') -Destination (Join-Path $addDir 'compat') -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'build-candidate.ps1') -Destination $addDir -Force
[void][IO.Directory]::CreateDirectory((Join-Path $addDir 'patches'))
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'patches\windows-stat-include.patch') -Destination (Join-Path $addDir 'patches') -Force
[IO.File]::WriteAllText((Join-Path $addDir 'THIRD-PARTY-NOTICES.md'), $notice, [Text.UTF8Encoding]::new($false))
$pkgStage = Join-Path $work 'pkg-stage'
foreach ($d in @('lib\plugins', 'source')) { [void][IO.Directory]::CreateDirectory((Join-Path $pkgStage $d)) }
$sourceZipInPkg = Join-Path $pkgStage "source\pgextwlist-$Version-source.zip"
Compress-Archive -Path $srcRoot -DestinationPath $sourceZipInPkg -Force
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkgStage 'lib\plugins\pgextwlist.dll') -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'licenses\LICENSE') -Destination (Join-Path $pkgStage 'LICENSE') -Force
[IO.File]::WriteAllText((Join-Path $pkgStage 'THIRD-PARTY-NOTICES.md'), $notice, [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $pkgStage 'package-info.txt'), $notice + "`npgextwlist.dll sha256: $dllHash`n", [Text.UTF8Encoding]::new($false))
$zipName = "pgextwlist-$Version-pg$PgMajor-windows-x64-candidate.zip"
$zipPath = Join-Path $DistDir $zipName
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
Compress-Archive -Path (Join-Path $pkgStage '*') -DestinationPath $zipPath -Force
$entries = Get-ZipEntries $zipPath; $entries | ForEach-Object { Write-Host "zip: $_" }
foreach ($required in @('lib/plugins/pgextwlist.dll', 'LICENSE', 'THIRD-PARTY-NOTICES.md', 'package-info.txt', "source/pgextwlist-$Version-source.zip")) {
    if ($entries -notcontains $required) { throw "Candidate ZIP missing entry: $required" }
}
$sourceEntries = Get-ZipEntries $sourceZipInPkg
foreach ($required in @("pgextwlist-$Version/pgextwlist.c", "pgextwlist-$Version/utils.c", "pgextwlist-$Version/README.md",
                        "pgextwlist-$Version/pgextwin/compat/unistd.h", "pgextwlist-$Version/pgextwin/build-candidate.ps1", "pgextwlist-$Version/pgextwin/patches/windows-stat-include.patch")) {
    if ($sourceEntries -notcontains $required) { throw "Source ZIP missing entry: $required" }
}
$zipHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
[IO.File]::WriteAllText((Join-Path $DistDir 'smoke-output.txt'), ($smokeText + "`n"), [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $DistDir 'SHA256SUMS.txt'), "$zipHash  $zipName`n", [Text.Encoding]::ASCII)
$info = [ordered]@{ extension='pgextwlist'; version=$Version; candidateOnly=$true
    upstreamRepository='dimitri/pgextwlist'; upstreamTag="v$Version"; upstreamCommit=$ExpectedCommit; upstreamTree=$ExpectedTree
    postgresql=$pgVersion; postgresqlMajor=$PgMajor; architecture='x64'; license='PostgreSQL'
    dllBytes=$dllSize; dllSha256=$dllHash; exportsVerified=$exports.Count; smokeChecksTrue=9
    zip=$zipName; zipSha256=$zipHash; zipEntries=$entries; sourceZipEntries=$sourceEntries }
[IO.File]::WriteAllText((Join-Path $DistDir 'build-info.json'), ($info | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
Write-Host 'Candidate build, smoke and packaging complete.'
