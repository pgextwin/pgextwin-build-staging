[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PgRoot,
    [Parameter(Mandatory = $true)][string]$UpstreamDir,
    [Parameter(Mandatory = $true)][string]$DistDir,
    [int]$PgMajor = 18
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Name           = 'pg_tokenizer'
$ExpectedCommit = '2a3afc523353eff623b56aa8f911637476eabaf9'
$ExpectedTree   = '239a33dba4b77d432d29a61d8c8ad6dc78989fb4'
$Version        = '0.1.1'
$ControlVersion = '0.1.1'
$UpstreamRepo   = 'supervc-stack/pg_tokenizer.rs'
$LicenseSpdx    = 'Apache-2.0'
$PgrxVersion    = '0.16.1'
$PgFeature      = "pg$PgMajor"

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
    'LICENSE'                                     = 'f49a4e16e68b128803cc2dcea614603632b04eac'
    'Cargo.toml'                                  = '113d556e9863cf502ea62a8e1c36052c6ee422b4'
    'pg_tokenizer.control'                        = '33dfe9333f5c7333b0904731e2d53af7ab759ee5'
    'sql/install/pg_tokenizer--0.1.1.sql'         = 'b23ceee4f01849b9b15462d742d46f2873732e28'
    'sql/upgrade/pg_tokenizer--0.1.0--0.1.1.sql'  = 'cd98890ba8d419f40c1e14f1ad2e4905133a2bb5'
    'src/lib.rs'                                  = 'd8a7ed315d27fecd412dc40b877ebd5ef6e61733'
    'src/model/builtin.rs'                        = '3879c5306a01fda11d6fd970f25357ea8bfd9923'
}
foreach ($rel in $expectedBlobs.Keys) {
    $blob = (& git -C $UpstreamDir hash-object -- $rel).Trim().ToLowerInvariant()
    Assert-LastExit "git hash-object $rel"
    if ($blob -cne $expectedBlobs[$rel]) {
        throw "Upstream file is not byte-exact: $rel blob=$blob expected=$($expectedBlobs[$rel])"
    }
}
Write-Host "Upstream LICENSE/Cargo.toml/control/SQL/src blobs byte-exact ($($expectedBlobs.Count)/$($expectedBlobs.Count))"

$repoLicenseHash = Get-NormalizedTextHash (Join-Path $PSScriptRoot 'licenses\LICENSE')
$upstreamLicenseHash = Get-NormalizedTextHash (Join-Path $UpstreamDir 'LICENSE')
if ($repoLicenseHash -cne $upstreamLicenseHash) { throw 'licenses/LICENSE differs from upstream LICENSE' }

$controlTemplate = [IO.File]::ReadAllText((Join-Path $UpstreamDir 'pg_tokenizer.control')) -replace "`r`n", "`n"
if ($controlTemplate -cnotmatch "(?m)^default_version\s*=\s*'@CARGO_VERSION@'\s*$") {
    throw 'Upstream pg_tokenizer.control does not contain expected @CARGO_VERSION@ placeholder'
}

# ---- PostgreSQL identity --------------------------------------------------
$pgConfig = Join-Path $PgRoot 'bin\pg_config.exe'
if (-not (Test-Path -LiteralPath $pgConfig)) { throw "pg_config not found: $pgConfig" }
$pgVersion = (& $pgConfig --version).Trim()
Assert-LastExit 'pg_config --version'
if ($pgVersion -notmatch "^PostgreSQL $PgMajor\.") { throw "Expected PostgreSQL $PgMajor, got: $pgVersion" }
$libdir    = (& $pgConfig --libdir).Trim()
$pkglibdir = (& $pgConfig --pkglibdir).Trim()
$sharedir  = (& $pgConfig --sharedir).Trim()
$bindir    = (& $pgConfig --bindir).Trim()
Write-Host "PostgreSQL: $pgVersion"
Write-Host "pkglibdir=$pkglibdir sharedir=$sharedir libdir=$libdir"

# ---- Initialize MSVC + libclang + isolated work dir -----------------------
. (Join-Path $PSScriptRoot '..\..\scripts\msvc-direct-build.ps1')
. (Join-Path $PSScriptRoot '..\..\scripts\pgrx-build.ps1')
Initialize-MsvcEnvironment -RequiredTools @('cl.exe', 'link.exe', 'dumpbin.exe') | Out-Null

if ([string]::IsNullOrWhiteSpace($env:LIBCLANG_PATH)) {
    $env:LIBCLANG_PATH = Resolve-LibclangPath
}
if (-not (Test-Path -LiteralPath (Join-Path $env:LIBCLANG_PATH 'libclang.dll'))) {
    throw "libclang.dll missing under LIBCLANG_PATH='$env:LIBCLANG_PATH'"
}
Write-Host "LIBCLANG_PATH=$($env:LIBCLANG_PATH)"

$rustcVer = (& rustc --version).Trim()
Assert-LastExit 'rustc --version'
$pgrxVer = (& cargo pgrx --version).Trim()
Assert-LastExit 'cargo pgrx --version'
if ($pgrxVer -notmatch ('cargo-pgrx\s+' + [regex]::Escape($PgrxVersion) + '\b')) {
    throw "Expected cargo-pgrx $PgrxVersion, got: $pgrxVer"
}
Write-Host "Toolchain: $rustcVer ; $pgrxVer"

$tempRoot = $env:RUNNER_TEMP
if (-not $tempRoot) { $tempRoot = $env:TEMP }
$work = Join-Path $tempRoot 'pg_tokenizer-candidate-work'
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
[void][IO.Directory]::CreateDirectory($work)
[void][IO.Directory]::CreateDirectory($DistDir)

# Copy verified unmodified upstream tree into work\src, apply separate Windows
# compatibility patch(es) there, and remove .git so Cargo.lock generation never
# mutates the verified upstream checkout.
$buildSrc = Join-Path $work 'src'
Copy-Item -LiteralPath $UpstreamDir -Destination $buildSrc -Recurse -Force

$appliedPatches = @('patches/win32-exec-backend-pg-init.patch', 'patches/drop-gemma2b-wiki-tocken-models.patch')
foreach ($patchRel in $appliedPatches) {
    $patchPath = Join-Path $PSScriptRoot ($patchRel -replace '/', '\')
    if (-not (Test-Path -LiteralPath $patchPath -PathType Leaf)) {
        throw "Required patch missing: $patchPath"
    }
    Write-Host "Applying CI patch to build copy: $patchRel"
    & git -C $buildSrc apply --ignore-space-change $patchPath
    Assert-LastExit "git apply $patchRel"
}

# Licence-driven model removal: delete the gemma2b / wiki_tocken asset files
# from the build copy so any include_bytes!/include_str! regression fails the
# build, and verify the patched builtin registry no longer names them.
foreach ($removedAsset in @('assets\model\gemma2b.json', 'assets\model\wiki_tocken.json')) {
    $assetPath = Join-Path $buildSrc $removedAsset
    if (-not (Test-Path -LiteralPath $assetPath -PathType Leaf)) {
        throw "Expected upstream asset missing before removal: $removedAsset"
    }
    Remove-Item -LiteralPath $assetPath -Force
    Write-Host "Removed non-redistributable model asset from build copy: $removedAsset"
}
$builtinRs = [IO.File]::ReadAllText((Join-Path $buildSrc 'src\model\builtin.rs'))
foreach ($removedName in @('gemma2b', 'wiki_tocken')) {
    if ($builtinRs -match [regex]::Escape($removedName)) {
        throw "Patched src/model/builtin.rs still references removed model: $removedName"
    }
}
Write-Host 'Patched builtin registry contains no gemma2b/wiki_tocken references'

$buildSrcGit = Join-Path $buildSrc '.git'
if (Test-Path -LiteralPath $buildSrcGit) {
    Remove-Item -LiteralPath $buildSrcGit -Recurse -Force
}

$env:PGRX_HOME = Join-Path $work 'pgrx-home'
$env:CARGO_TARGET_DIR = Join-Path $work 'target'
$pkgRoot = Join-Path $work 'pgrx-package'
[void][IO.Directory]::CreateDirectory($env:PGRX_HOME)

# ---- Build unmodified upstream with cargo-pgrx (NO lindera-* features) ----
Push-Location -LiteralPath $buildSrc
try {
    & cargo pgrx init "--$PgFeature=$pgConfig"
    Assert-LastExit "cargo pgrx init --$PgFeature"

    Write-Host "Building pg_tokenizer with --no-default-features --features $PgFeature (no embedded Lindera dictionaries)..."
    & cargo pgrx package --pg-config $pgConfig --no-default-features --features $PgFeature --out-dir $pkgRoot
    Assert-LastExit "cargo pgrx package ($PgFeature)"
} finally {
    Pop-Location
}

$dllItem = Get-ChildItem -LiteralPath $pkgRoot -Recurse -Filter 'pg_tokenizer.dll' -File | Select-Object -First 1
if (-not $dllItem) { throw "pg_tokenizer.dll not found under $pkgRoot" }
$dll = $dllItem.FullName

$generatedSqlItem = Get-ChildItem -LiteralPath $pkgRoot -Recurse -Filter 'pg_tokenizer--*.sql' -File | Select-Object -First 1
if (-not $generatedSqlItem) { throw "Generated SQL file not found under $pkgRoot" }
Write-Host "Generated SQL: $($generatedSqlItem.FullName) ($($generatedSqlItem.Length) bytes)"

# Verify active compiled dependency graph (Cargo.lock lists optional deps even when disabled;
# cargo tree --no-default-features --features pg18 shows the actual compiled crates).
$lockPath = Join-Path $buildSrc 'Cargo.lock'
$lockSha256 = ''
if (Test-Path -LiteralPath $lockPath) {
    $lockSha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $lockPath).Hash.ToLowerInvariant()
}
$resolvedKeyCrates = [ordered]@{}
Push-Location -LiteralPath $buildSrc
try {
    $treeLines = @(& cargo tree --no-default-features --features $PgFeature --edges normal --prefix none --format '{p}' 2>&1)
    Assert-LastExit 'cargo tree'
} finally {
    Pop-Location
}
$treeText = $treeLines -join "`n"
foreach ($excluded in @('lindera-ipadic', 'lindera-ipadic-neologd', 'lindera-unidic', 'lindera-ko-dic', 'lindera-cc-cedict')) {
    if ($treeText -match ('(?m)^' + [regex]::Escape($excluded) + '\s+v')) {
        throw "Excluded Lindera dictionary crate compiled into build: $excluded"
    }
}
$keyNames = @('pgrx', 'lindera', 'lindera-dictionary', 'jieba-rs', 'tokenizers', 'tocken', 'rust-stemmers', 'onig', 'onig_sys', 'esaxx-rs', 'regex', 'unicode-normalization', 'unicode-segmentation')
foreach ($kn in $keyNames) {
    $m = [regex]::Match($treeText, '(?m)^' + [regex]::Escape($kn) + '\s+v([^\s]+)')
    if ($m.Success) {
        $resolvedKeyCrates[$kn] = $m.Groups[1].Value
    }
}
Write-Host ("Compiled key crates: " + (($resolvedKeyCrates.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join ', '))

# Verify DLL exports and dependents
$exportsOut = @(& dumpbin /nologo /exports $dll 2>&1)
Assert-LastExit 'dumpbin /exports'
$exportsText = $exportsOut -join "`n"
$requiredExports = @(
    'Pg_magic_func',
    '_PG_init',
    'create_tokenizer_wrapper',
    'tokenize_wrapper',
    'create_text_analyzer_wrapper',
    'apply_text_analyzer_wrapper',
    'create_custom_model_wrapper',
    'create_huggingface_model_wrapper'
)
foreach ($sym in $requiredExports) {
    if ($exportsText -notmatch ('(?m)\s' + [regex]::Escape($sym) + '\s*$')) {
        throw "Required DLL export missing: $sym"
    }
}
$depsOut = @(& dumpbin /nologo /dependents $dll 2>&1)
Assert-LastExit 'dumpbin /dependents'
$depsOut | ForEach-Object { Write-Host $_ }

# The removed model names must not appear anywhere in the DLL bytes
# (guards against the assets being embedded via any other path).
$dllBytes = [IO.File]::ReadAllBytes($dll)
$dllAscii = [Text.Encoding]::ASCII.GetString($dllBytes)
foreach ($removedName in @('gemma2b', 'wiki_tocken')) {
    if ($dllAscii.IndexOf($removedName, [StringComparison]::OrdinalIgnoreCase) -ge 0) {
        throw "Removed model name found in DLL bytes: $removedName"
    }
}
Write-Host 'DLL byte scan: no gemma2b/wiki_tocken strings present'

$dllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dll).Hash.ToLowerInvariant()
$dllSize = (Get-Item -LiteralPath $dll).Length
Write-Host "DLL built: $dllSize bytes sha256=$dllHash; $($requiredExports.Count) required exports verified"

# ---- Stage control + SQL files (matching upstream tools/package.sh) --------
$shareStage = Join-Path $work 'share-extension'
[void][IO.Directory]::CreateDirectory($shareStage)

$renderedControl = $controlTemplate.Replace('@CARGO_VERSION@', $ControlVersion)
[IO.File]::WriteAllText((Join-Path $shareStage 'pg_tokenizer.control'), $renderedControl, [Text.UTF8Encoding]::new($false))

$installSqlName = "pg_tokenizer--$Version.sql"
$upgradeSqlName = "pg_tokenizer--0.1.0--$Version.sql"
Copy-NormalizedText $generatedSqlItem.FullName (Join-Path $shareStage $installSqlName)
Copy-Item -LiteralPath (Join-Path $UpstreamDir "sql\upgrade\$upgradeSqlName") -Destination (Join-Path $shareStage $upgradeSqlName) -Force

$installSqlText = [IO.File]::ReadAllText((Join-Path $shareStage $installSqlName))
foreach ($needle in @('CREATE TABLE tokenizer_catalog.tokenizer', 'CREATE TABLE tokenizer_catalog.model', 'tokenize_wrapper', '_pg_tokenizer_stopwords_init')) {
    if ($installSqlText -notmatch [regex]::Escape($needle)) {
        throw "Generated $installSqlName missing expected SQL fragment: $needle"
    }
}

# ---- Smoke test against a disposable PostgreSQL cluster -------------------
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkglibdir 'pg_tokenizer.dll') -Force
$extShare = Join-Path $sharedir 'extension'
Get-ChildItem -LiteralPath $shareStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $extShare -Force
}

$dataDir = Join-Path $work 'data'
$logFile = Join-Path $work 'postgres.log'
$port = 15540 + $PgMajor
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'

@"
port = $port
listen_addresses = '127.0.0.1'
shared_preload_libraries = 'pg_tokenizer'
"@ | Add-Content -LiteralPath (Join-Path $dataDir 'postgresql.conf') -Encoding ascii

$smokeOutput = @()
$started = $false
try {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -w start
    Assert-LastExit 'pg_ctl start'
    $started = $true
    $smokeSql = Join-Path $PSScriptRoot 'tests\smoke.sql'
    $smokeOutput = @(& (Join-Path $bindir 'psql.exe') -X -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -At -f $smokeSql 2>&1)
    $psqlExit = $LASTEXITCODE
    $smokeOutput | ForEach-Object { Write-Host $_ }
    if ($psqlExit -ne 0) { throw "psql smoke failed with exit code $psqlExit" }
} finally {
    if ($started) {
        & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop
    }
    if (Test-Path -LiteralPath $logFile) {
        Write-Host '--- postgres.log (tail) ---'
        Get-Content -LiteralPath $logFile -Tail 40 | ForEach-Object { Write-Host $_ }
    }
}

$smokeText = $smokeOutput -join "`n"
$smokeChecks = @(
    'extversion=0.1.1',
    'analyzer_en={postgresql,power,open,sourc,object,relat,databas,system,15,year,activ,develop}',
    'bert_tokens={2695,17603,2015,4160,2140,2003,1037,3928,1010,2330,1011,3120,4874,1011,28771,7809,2291,1012,2009,2038,2058,2321,2086,1997,3161,2458,1012}',
    'llmlingua2_tokens={2795,7134,158897,83,10,113138,4,9803,9,60427,36746,9,25653,43315,63399,5426,5,1650,1556,645,423,5369,111,36457,34754,5}',
    'jieba_full={我们,中,出,了,一个,叛徒}',
    'ngram_tokens={Qu,Qui,ui,uic,ic,ick,ck,Quick,fo,fox,ox}',
    'custom_stopwords={apple}',
    'custom_synonym={pgsql,index}',
    'custom_model_roundtrip=true',
    'removed_gemma2b=true',
    'removed_wiki_tocken=true',
    'hf_model_tokens={0,1,2}'
)
foreach ($check in $smokeChecks) {
    if ($smokeText -notmatch [regex]::Escape($check)) { throw "Smoke check missing/false: $check" }
}
Write-Host "Smoke: all $($smokeChecks.Count) checks passed"

# ---- Candidate ZIP --------------------------------------------------------
$pkgStage = Join-Path $work 'pkg-stage'
foreach ($d in @('lib', 'share\extension')) {
    [void][IO.Directory]::CreateDirectory((Join-Path $pkgStage $d))
}
Copy-Item -LiteralPath $dll -Destination (Join-Path $pkgStage 'lib\pg_tokenizer.dll') -Force
Get-ChildItem -LiteralPath $shareStage -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $pkgStage 'share\extension') -Force
}
Copy-Item -LiteralPath (Join-Path $UpstreamDir 'LICENSE') -Destination (Join-Path $pkgStage 'LICENSE') -Force
Copy-NormalizedText (Join-Path $PSScriptRoot 'licenses\THIRD-PARTY-NOTICES.md') (Join-Path $pkgStage 'THIRD-PARTY-NOTICES.md')
Copy-NormalizedText (Join-Path $PSScriptRoot 'LIMITATIONS.md') (Join-Path $pkgStage 'LIMITATIONS.md')

$packageInfo = @"
pg_tokenizer $Version Windows x64 candidate (unofficial pgextwin staging build)
Status: CANDIDATE ONLY - not a formal inclusion, not for public redistribution
Upstream repository: $UpstreamRepo (formerly tensorchord/pg_tokenizer.rs)
Upstream tag: $Version
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL tested: $pgVersion
Architecture: x64
Rust toolchain: $rustcVer ; $pgrxVer
Cargo features: --no-default-features --features $PgFeature (no embedded Lindera dictionaries)
Applied Windows patches (separate from pinned upstream): $($appliedPatches -join ', ')
License: $LicenseSpdx (see LICENSE, THIRD-PARTY-NOTICES.md and LIMITATIONS.md)
Builtin models: bert_base_uncased (Apache-2.0), llmlingua2 (MIT, preloaded by default)
Removed builtin models: gemma2b and wiki_tocken are stripped from this build
  (Gemma Terms of Use flow-down / unconfirmed WikiText-103 provenance);
  register your own tokenizer via tokenizer_catalog.create_huggingface_model
  with tokenizer.json contents you obtained under its own terms.
pg_tokenizer.dll sha256: $dllHash
Install by copying lib/pg_tokenizer.dll to the PostgreSQL lib directory and
share/extension files to the PostgreSQL share/extension directory, setting
shared_preload_libraries = 'pg_tokenizer' in postgresql.conf, restarting
PostgreSQL, and running CREATE EXTENSION pg_tokenizer.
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
    'lib/pg_tokenizer.dll',
    'share/extension/pg_tokenizer.control',
    "share/extension/$installSqlName",
    "share/extension/$upgradeSqlName",
    'LICENSE',
    'THIRD-PARTY-NOTICES.md',
    'LIMITATIONS.md',
    'package-info.txt'
)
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
    extension             = $Name
    version               = $Version
    candidateOnly         = $true
    upstreamRepository    = $UpstreamRepo
    upstreamTag           = $Version
    upstreamCommit        = $ExpectedCommit
    upstreamTree          = $ExpectedTree
    postgresql            = $pgVersion
    postgresqlMajor       = $PgMajor
    architecture          = 'x64'
    rustc                 = $rustcVer
    cargoPgrx             = $pgrxVer
    cargoFeatures         = @($PgFeature)
    appliedPatches        = $appliedPatches
    linderaEmbeddedDicts  = $false
    builtinModels         = @('bert_base_uncased', 'llmlingua2')
    removedBuiltinModels  = @('gemma2b', 'wiki_tocken')
    cargoLockSha256       = $lockSha256
    resolvedKeyCrates     = $resolvedKeyCrates
    license               = $LicenseSpdx
    dllBytes              = $dllSize
    dllSha256             = $dllHash
    exportsVerified       = $requiredExports.Count
    smokeChecksPassed     = $smokeChecks.Count
    zip                   = $zipName
    zipSha256             = $zipHash
    zipEntries            = $entries
}
[IO.File]::WriteAllText((Join-Path $DistDir 'build-info.json'),
    ($info | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
Write-Host 'Candidate build, smoke and packaging complete.'
