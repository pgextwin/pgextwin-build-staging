[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PgRoot,
    [Parameter(Mandatory = $true)][string]$UpstreamDir,
    [Parameter(Mandatory = $true)][string]$DistDir,
    [switch]$CentralBuildOnly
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
if ($pgVersion -notmatch '^PostgreSQL 18\.') { throw "Expected PostgreSQL 18, got: $pgVersion" }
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

$ExpectedCommit = '8c98f1e556cadb43eac994de5db23ce8f14eba80'
$ExpectedTree = '5ab764539ea71cf154040e892a8f6e2d1b22b1ad'
$Version = '2.5.0'; $ControlVersion = '1.1'
$SqliteVersion = '3.46.0'
$SqliteZipName = 'sqlite-amalgamation-3460000.zip'
$SqliteUrl = 'https://www.sqlite.org/2024/sqlite-amalgamation-3460000.zip'
$SqliteZipSha256 = '712a7d09d2a22652fb06a49af516e051979a3984adb067da86760e60ed51a7f5'
Assert-Pinned $ExpectedCommit $ExpectedTree @{
    'License' = '89fdb39a0d35300887eb8e023545bea864203c8f'
    'sqlite_fdw.c' = '8f8ee1011876541f6dde6d1aa0743eaa28fa3753'
    'sqlite_fdw.control' = '8b0b6759c1c0b9e8099e1d92948b470cf27ebb5f'
}
$control = Get-Content -LiteralPath (Join-Path $UpstreamDir 'sqlite_fdw.control') -Raw
if ($control -cnotmatch "(?m)^default_version\s*=\s*'$ControlVersion'") { throw 'control default_version is not 1.1' }
$work = if ($CentralBuildOnly) { [IO.Directory]::CreateTempSubdirectory('sqlite-fdw-central-build-').FullName } else { Join-Path $env:RUNNER_TEMP 'sqlite_fdw-candidate-work' }
if (-not $CentralBuildOnly -and (Test-Path -LiteralPath $work)) { Remove-Item -LiteralPath $work -Recurse -Force }
[void][IO.Directory]::CreateDirectory($work); [void][IO.Directory]::CreateDirectory($DistDir)

try {
# pinned SQLite amalgamation (public domain), statically linked
$sqliteZip = Join-Path $work $SqliteZipName
Invoke-WebRequest -Uri $SqliteUrl -OutFile $sqliteZip -UseBasicParsing
$gotHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $sqliteZip).Hash.ToLowerInvariant()
if ($gotHash -cne $SqliteZipSha256) { throw "SQLite amalgamation SHA-256 mismatch: $gotHash" }
Write-Host "SQLite amalgamation $SqliteVersion zip SHA-256 verified"
Expand-Archive -LiteralPath $sqliteZip -DestinationPath $work -Force
$sqliteDir = Join-Path $work 'sqlite-amalgamation-3460000'
if (-not (Test-Path -LiteralPath (Join-Path $sqliteDir 'sqlite3.c'))) { throw 'sqlite3.c not found after expand' }

# PG18 candidate patch (patches/pg18-api.patch): PathKey.pk_strategy ->
# pk_cmptype (CompareType) + get_opfamily_member_for_cmptype();
# create_foreignscan/join/upper_path gained an int width argument,
# cost_sort gained a parallel_workers argument, ExplainState definition
# moved to commands/explain_state.h;
# a #if inside list_make4() arguments (rejected by MSVC) is hoisted.
# Applied to a copy; the pinned upstream checkout stays byte-exact.
$srcCopy = Join-Path $work 'src'
[void][IO.Directory]::CreateDirectory($srcCopy)
Get-ChildItem -LiteralPath $UpstreamDir -Force | Where-Object { $_.Name -cne '.git' } |
    ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $srcCopy -Recurse -Force }
& git -C $srcCopy apply --whitespace=nowarn (Join-Path $PSScriptRoot 'patches\pg18-api.patch')
Assert-LastExit 'git apply pg18-api.patch'
if ((Get-Content -LiteralPath (Join-Path $srcCopy 'deparse.c') -Raw) -match 'pk_strategy') { throw 'pk_strategy remains after PG18 patch' }
Write-Host 'PG18 API patch applied to source copy'
$exports = @('Pg_magic_func',
    'sqlite_fdw_handler', 'pg_finfo_sqlite_fdw_handler',
    'sqlite_fdw_validator', 'pg_finfo_sqlite_fdw_validator',
    'sqlite_fdw_version', 'pg_finfo_sqlite_fdw_version',
    'sqlite_fdw_get_connections', 'pg_finfo_sqlite_fdw_get_connections',
    'sqlite_fdw_disconnect', 'pg_finfo_sqlite_fdw_disconnect',
    'sqlite_fdw_disconnect_all', 'pg_finfo_sqlite_fdw_disconnect_all')
$defPath = Join-Path $work 'sqlite_fdw.def'
[IO.File]::WriteAllLines($defPath, [string[]](@('LIBRARY sqlite_fdw', 'EXPORTS') + @($exports | ForEach-Object { "    $_" })), [Text.Encoding]::ASCII)
$dll = Join-Path $work 'sqlite_fdw.dll'
$incs = @($sqliteDir, $srcCopy, (Join-Path $includedirServer 'port\win32_msvc'), (Join-Path $includedirServer 'port\win32'), $includedirServer, $includedir, $UpstreamDir) |
    ForEach-Object { '/I"{0}"' -f $_ }
$lines = @('cl 2>&1 | findstr /C:"Version"')
$objs = @()
foreach ($src in @('connection.c', 'option.c', 'deparse.c', 'sqlite_query.c', 'sqlite_fdw.c', 'sqlite_data_norm.c')) {
    $obj = Join-Path $work ([IO.Path]::GetFileNameWithoutExtension($src) + '.obj'); $objs += $obj
    $lines += ('cl /nologo /O2 /MD /DWIN32 /DWIN32_NO_STATUS /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS /D_CRT_NONSTDC_NO_WARNINGS /Dstrcasecmp=_stricmp {0} /c "{1}" /Fo"{2}"' -f ($incs -join ' '), (Join-Path $srcCopy $src), $obj)
    $lines += 'if errorlevel 1 exit /b %errorlevel%'
}
$sqliteObj = Join-Path $work 'sqlite3.obj'
$lines += ('cl /nologo /O2 /MD /DWIN32 /D_CRT_SECURE_NO_WARNINGS /DSQLITE_THREADSAFE=1 /DSQLITE_ENABLE_MATH_FUNCTIONS /I"{0}" /c "{1}" /Fo"{2}"' -f $sqliteDir, (Join-Path $sqliteDir 'sqlite3.c'), $sqliteObj)
$lines += 'if errorlevel 1 exit /b %errorlevel%'
$shellObj = Join-Path $work 'shell.obj'
$lines += ('cl /nologo /O2 /MD /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"{0}" /c "{1}" /Fo"{2}"' -f $sqliteDir, (Join-Path $sqliteDir 'shell.c'), $shellObj)
$lines += 'if errorlevel 1 exit /b %errorlevel%'
$lines += ('link /nologo /DLL /MACHINE:X64 /OUT:"{0}" /DEF:"{1}" {2} "{3}" "{4}"' -f $dll, $defPath, (($objs | ForEach-Object { '"' + $_ + '"' }) -join ' '), $sqliteObj, (Join-Path $libdir 'postgres.lib'))
$lines += 'if errorlevel 1 exit /b %errorlevel%'
# sqlite3.exe only to seed the smoke database; not packaged
$lines += ('link /nologo /MACHINE:X64 /OUT:"{0}" "{1}" "{2}"' -f (Join-Path $work 'sqlite3.exe'), $shellObj, $sqliteObj)
$lines += 'if errorlevel 1 exit /b %errorlevel%'
$lines += ('dumpbin /nologo /exports "{0}"' -f $dll); $lines += 'if errorlevel 1 exit /b %errorlevel%'
$lines += ('dumpbin /nologo /dependents "{0}"' -f $dll); $lines += 'if errorlevel 1 exit /b %errorlevel%'
$dumpText = Invoke-BuildCmd $work $lines
if (-not (Test-Path -LiteralPath $dll)) { throw 'DLL not produced' }
Assert-Exports $dumpText $exports
if ($dumpText -match '(?im)^\s*sqlite3\.dll\s*$') { throw 'DLL must not depend on runtime sqlite3.dll' }
Write-Host 'No runtime sqlite3.dll dependency (amalgamation statically linked)'
$dllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dll).Hash.ToLowerInvariant()
$dllSize = (Get-Item -LiteralPath $dll).Length
Write-Host "DLL built: $dllSize bytes sha256=$dllHash"

$notice = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'licenses\THIRD-PARTY-NOTICES.md'), [Text.UTF8Encoding]::new($false))
if ($CentralBuildOnly) { $notice = $notice -replace '\r?\n', ([string][char]13 + [char]10) }
$srcStage = Join-Path $work 'source-stage'; $srcRoot = Join-Path $srcStage "sqlite_fdw-$Version"
[void][IO.Directory]::CreateDirectory($srcRoot)
Get-ChildItem -LiteralPath $UpstreamDir -Force | Where-Object { $_.Name -cne '.git' } |
    ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $srcRoot -Recurse -Force }
$addDir = Join-Path $srcRoot 'pgextwin'; [void][IO.Directory]::CreateDirectory($addDir)
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'build-candidate.ps1') -Destination $addDir -Force
[void][IO.Directory]::CreateDirectory((Join-Path $addDir 'patches'))
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'patches\pg18-api.patch') -Destination (Join-Path $addDir 'patches') -Force
[IO.File]::WriteAllText((Join-Path $addDir 'THIRD-PARTY-NOTICES.md'), $notice, [Text.UTF8Encoding]::new($false))

# In the central adapter mode the common Build owns install, independent smoke and packaging.
if ($CentralBuildOnly) {
    if ($pgVersion -cne 'PostgreSQL 18.7') {throw 'PG18.7 candidate only'}
    Copy-Item -LiteralPath $dll -Destination (Join-Path $DistDir 'sqlite_fdw.dll')
    foreach ($f in @('sqlite_fdw.control','sqlite_fdw--1.0.sql','sqlite_fdw--1.0--1.1.sql')) {
        Copy-Item -LiteralPath (Join-Path $UpstreamDir $f) -Destination $DistDir
    }
    foreach ($d in @('licenses','source','probe')) { [void][IO.Directory]::CreateDirectory((Join-Path $DistDir $d)) }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'licenses\SQLite-PUBLIC-DOMAIN.txt') -Destination (Join-Path $DistDir 'licenses\SQLite-PUBLIC-DOMAIN.txt')
    [IO.File]::WriteAllText((Join-Path $DistDir 'licenses\THIRD-PARTY-NOTICES.md'), $notice, [Text.UTF8Encoding]::new($false))
    # Corresponding source is regenerated from the same fixed upstream and the
    # real candidate build script/patch. Never report an old archive digest for it.
    Compress-Archive -Path $srcRoot -DestinationPath (Join-Path $DistDir "source\sqlite_fdw-$Version-source.zip") -Force
    Copy-Item -LiteralPath $sqliteZip -Destination (Join-Path $DistDir "source\$SqliteZipName")
    Copy-Item -LiteralPath (Join-Path $work 'sqlite3.exe') -Destination (Join-Path $DistDir 'probe\sqlite3.exe')
    [ordered]@{productionBuildDefinition=$true;formalInclusion=$false;formalRedistribution=$false;pgMajor=18;upstreamCommit=$ExpectedCommit;upstreamTree=$ExpectedTree;dllSha256=$dllHash;dllBytes=$dllSize;exportsVerified=$exports.Count;extensionSqlCount=2;staticSqlite=$true;runtimeSqliteDll=$false;amalgamationSha256=$gotHash;amalgamationBytes=(Get-Item -LiteralPath $sqliteZip).Length;sourceZipRegenerated=$true;probeShellPackaged=$false} |
        ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $DistDir 'sqlite_fdw-build.json') -Encoding utf8NoBOM
    return
}

# seed a real SQLite database file for the smoke
$dbPath = Join-Path $work 'smoke.db'
& (Join-Path $work 'sqlite3.exe') $dbPath "CREATE TABLE items(id INTEGER PRIMARY KEY, name TEXT, val REAL); INSERT INTO items VALUES(1,'alpha',1.5),(2,'beta',2.5);"
Assert-LastExit 'sqlite3 seed'
# SQLite needs write access to the DB file and its directory (journal);
# make both explicitly writable for the backend process.
& icacls.exe $work /grant 'Everyone:(OI)(CI)F' | Out-Null
& icacls.exe $dbPath /grant 'Everyone:F' | Out-Null
Get-Item -LiteralPath $dbPath | ForEach-Object { Write-Host "smoke db: $($_.FullName) $($_.Length) bytes readonly=$($_.IsReadOnly)" }

Copy-Item -LiteralPath $dll -Destination (Join-Path $pkglibdir 'sqlite_fdw.dll') -Force
$extShare = Join-Path $sharedir 'extension'
foreach ($f in @('sqlite_fdw.control', 'sqlite_fdw--1.0.sql', 'sqlite_fdw--1.0--1.1.sql')) {
    Copy-Item -LiteralPath (Join-Path $UpstreamDir $f) -Destination $extShare -Force
}
$dataDir = Join-Path $work 'data'; $logFile = Join-Path $work 'postgres.log'; $port = 55435
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'
$smokeOutput = @()
try {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o "-p $port -c listen_addresses=127.0.0.1" -w start
    Assert-LastExit 'pg_ctl start'
    $smokeOutput = @(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -v "dbpath=$($dbPath -replace '\\','/')" -At -f (Join-Path $PSScriptRoot 'tests\smoke.sql') 2>&1)
    $psqlExit = $LASTEXITCODE
    $smokeOutput | ForEach-Object { Write-Host $_ }
    if ($psqlExit -ne 0) { throw "psql smoke failed with exit code $psqlExit" }
} finally {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop
    if (Test-Path -LiteralPath $logFile) { Get-Content -LiteralPath $logFile -Tail 20 | ForEach-Object { Write-Host $_ } }
}
$smokeText = $smokeOutput -join "`n"
foreach ($check in @('extversion=1.1', 'sqlite_fdw_version=20500', 'seed_rows=2', 'seed_lookup=beta',
                     'after_insert=3', 'after_update=9.25', 'after_delete=2', 'aggregate_sum=4')) {
    if ($smokeText -notmatch [regex]::Escape($check)) { throw "Smoke check missing/false: $check" }
}
Write-Host 'Smoke: all 8 checks true'


$pkgStage = Join-Path $work 'pkg-stage'
foreach ($d in @('lib', 'share\extension', 'source', 'licenses')) { [void][IO.Directory]::CreateDirectory((Join-Path $pkgStage $d)) }
$sourceZipInPkg = Join-Path $pkgStage "source\sqlite_fdw-$Version-source.zip"
Compress-Archive -Path $srcRoot -DestinationPath $sourceZipInPkg -Force
Copy-Item -LiteralPath $sqliteZip -Destination (Join-Path $pkgStage "source\$SqliteZipName") -Force
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkgStage 'lib\sqlite_fdw.dll') -Force
foreach ($f in @('sqlite_fdw.control', 'sqlite_fdw--1.0.sql', 'sqlite_fdw--1.0--1.1.sql')) {
    Copy-Item -LiteralPath (Join-Path $UpstreamDir $f) -Destination (Join-Path $pkgStage "share\extension\$f") -Force
}
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'License') -Destination (Join-Path $pkgStage 'License') -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'licenses\SQLite-PUBLIC-DOMAIN.txt') -Destination (Join-Path $pkgStage 'licenses\SQLite-PUBLIC-DOMAIN.txt') -Force
[IO.File]::WriteAllText((Join-Path $pkgStage 'THIRD-PARTY-NOTICES.md'), $notice, [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $pkgStage 'package-info.txt'), $notice + "`nsqlite_fdw.dll sha256: $dllHash`n", [Text.UTF8Encoding]::new($false))
$zipName = "sqlite_fdw-$Version-pg18-windows-x64-candidate.zip"
$zipPath = Join-Path $DistDir $zipName
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
Compress-Archive -Path (Join-Path $pkgStage '*') -DestinationPath $zipPath -Force
$entries = Get-ZipEntries $zipPath; $entries | ForEach-Object { Write-Host "zip: $_" }
foreach ($required in @('lib/sqlite_fdw.dll', 'share/extension/sqlite_fdw.control',
                        'share/extension/sqlite_fdw--1.0.sql', 'share/extension/sqlite_fdw--1.0--1.1.sql',
                        'License', 'licenses/SQLite-PUBLIC-DOMAIN.txt', 'THIRD-PARTY-NOTICES.md', 'package-info.txt',
                        "source/sqlite_fdw-$Version-source.zip", "source/$SqliteZipName")) {
    if ($entries -notcontains $required) { throw "Candidate ZIP missing entry: $required" }
}
$sourceEntries = Get-ZipEntries $sourceZipInPkg
foreach ($required in @("sqlite_fdw-$Version/License", "sqlite_fdw-$Version/sqlite_fdw.c",
                        "sqlite_fdw-$Version/sqlite_fdw.control", "sqlite_fdw-$Version/pgextwin/build-candidate.ps1", "sqlite_fdw-$Version/pgextwin/patches/pg18-api.patch")) {
    if ($sourceEntries -notcontains $required) { throw "Source ZIP missing entry: $required" }
}
$zipHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
[IO.File]::WriteAllText((Join-Path $DistDir 'smoke-output.txt'), ($smokeText + "`n"), [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $DistDir 'SHA256SUMS.txt'), "$zipHash  $zipName`n", [Text.Encoding]::ASCII)
$info = [ordered]@{ extension='sqlite_fdw'; version=$Version; candidateOnly=$true
    upstreamRepository='pgspider/sqlite_fdw'; upstreamTag="v$Version"; upstreamCommit=$ExpectedCommit; upstreamTree=$ExpectedTree
    postgresql=$pgVersion; architecture='x64'; license='PostgreSQL'
    bundledSqlite=$SqliteVersion; sqliteAmalgamationSha256=$SqliteZipSha256
    dllBytes=$dllSize; dllSha256=$dllHash; exportsVerified=$exports.Count; smokeChecksTrue=8
    zip=$zipName; zipSha256=$zipHash; zipEntries=$entries; sourceZipEntries=$sourceEntries }
[IO.File]::WriteAllText((Join-Path $DistDir 'build-info.json'), ($info | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
Write-Host 'Candidate build, smoke and packaging complete.'

} finally {
    if ($CentralBuildOnly -and (Test-Path -LiteralPath $work)) { Remove-Item -LiteralPath $work -Recurse -Force }
}
