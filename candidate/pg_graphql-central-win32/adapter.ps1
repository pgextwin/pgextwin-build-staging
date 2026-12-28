[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$PgRoot,
    [Parameter(Mandatory=$true)][string]$UpstreamDir,
    [Parameter(Mandatory=$true)][string]$BuildOutputDir,
    [Parameter(Mandatory=$true)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$c=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'central-input.json') -Raw | ConvertFrom-Json
function N([string]$Exe,[string[]]$Argv) { & $Exe @Argv | Out-Host; if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" } }
function Digest([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function Blob([string]$path,[string]$expected) {
    if ((git -C $UpstreamDir hash-object -- (Join-Path $UpstreamDir $path)).Trim() -cne $expected -or $LASTEXITCODE -ne 0) { throw "Pinned source blob mismatch: $path" }
}
if ($PostgreSqlMajor -notin $c.majors) { throw 'PG major outside the verified PG15-18 candidate range' }
if ((git -C $UpstreamDir rev-parse HEAD).Trim() -cne $c.sourceCommit -or $LASTEXITCODE -ne 0) { throw 'Wrong upstream commit' }
Blob 'Cargo.toml' $c.manifestGitBlob
Blob 'Cargo.lock' $c.lockGitBlob
Blob 'LICENSE' $c.licenseGitBlob
Blob 'pg_graphql.control' $c.controlGitBlob
$lockPath=Join-Path $UpstreamDir 'Cargo.lock'
if ((Digest $lockPath) -cne $c.lockSha256 -or @(Select-String -LiteralPath $lockPath -Pattern '^\[\[package\]\]$').Count -ne $c.lockPackages) { throw 'Fixed Cargo.lock mismatch' }
$pgConfig=Join-Path $PgRoot 'bin/pg_config.exe'
$pgVersion=(& $pgConfig --version).Trim()
$majorKey=[string]$PostgreSqlMajor
$minor=$c.pgMinor.PSObject.Properties[$majorKey].Value
if ($LASTEXITCODE -ne 0 -or $pgVersion -cne ("PostgreSQL "+$minor)) { throw 'Wrong pinned PG version' }
$rust=(& rustc --version).Trim()
if ($LASTEXITCODE -ne 0 -or $rust -notmatch ('^rustc '+[regex]::Escape($c.rust)+'\b')) { throw 'Wrong Rust toolchain' }
$pgrx=(& cargo pgrx --version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $pgrx -notmatch ('\b'+[regex]::Escape($c.pgrx)+'\b')) { throw 'Wrong cargo-pgrx version' }
if (-not (Get-Command dumpbin -ErrorAction SilentlyContinue)) {
    $vswhere=Join-Path ([Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) 'Microsoft Visual Studio\Installer\vswhere.exe'
    $vs=(& $vswhere -latest -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
    if (-not $vs) { throw 'MSVC unavailable' }
    Import-Module (Join-Path $vs 'Common7\Tools\Microsoft.VisualStudio.DevShell.dll')
    Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
}
if (-not $env:LIBCLANG_PATH) { $env:LIBCLANG_PATH=Join-Path $env:ProgramFiles 'LLVM\bin' }
if (-not (Test-Path -LiteralPath (Join-Path $env:LIBCLANG_PATH 'libclang.dll'))) { throw 'libclang missing' }
$env:Path="$(Join-Path $PgRoot 'bin');$env:Path"
$work=[IO.Directory]::CreateTempSubdirectory('pgextwin-pg-graphql-pgrx-').FullName
$out=Join-Path $work 'package'
$oldPgrx=$env:PGRX_HOME
$oldTarget=$env:CARGO_TARGET_DIR
$oldOffline=$env:CARGO_NET_OFFLINE
$env:PGRX_HOME=Join-Path $work 'pgrx'
$env:CARGO_TARGET_DIR=Join-Path $work 'target'
New-Item -ItemType Directory -Path $env:PGRX_HOME,$out | Out-Null
$feature="pg$PostgreSqlMajor"
Push-Location -LiteralPath $UpstreamDir
try {
    N cargo @('pgrx','init',"--$feature",$pgConfig,'--no-run')
    N cargo @('fetch','--locked')
    if ((Digest $lockPath) -cne $c.lockSha256) { throw 'Lock changed after fetch' }
    $env:CARGO_NET_OFFLINE='true'
    N cargo @('pgrx','package','--manifest-path','Cargo.toml','--package',$c.extension,'--pg-config',$pgConfig,'--out-dir',$out,'--target',$c.target,'--no-default-features','--features',$feature)
    if ((Digest $lockPath) -cne $c.lockSha256) { throw 'Lock changed after package' }
    $dlls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter 'pg_graphql.dll')
    $ctls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter 'pg_graphql.control')
    $sqls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter 'pg_graphql--*.sql')
    if ($dlls.Count -ne 1 -or $ctls.Count -ne 1 -or $sqls.Count -ne 1 -or $sqls[0].Name -cne ('pg_graphql--'+$c.version+'.sql')) { throw 'Expected exactly one DLL, control and versioned SQL' }
    $controlText=Get-Content -LiteralPath $ctls[0].FullName -Raw
    if ($controlText -notmatch ("(?m)^\s*default_version\s*=\s*'"+[regex]::Escape($c.version)+"'\s*$")) { throw 'Control default_version mismatch' }
    $image=(& dumpbin /headers $dlls[0].FullName | Out-String)
    if ($LASTEXITCODE -ne 0 -or $image -notmatch '8664 machine [(]x64[)]') { throw 'DLL not x64' }
    New-Item -ItemType Directory -Force -Path (Join-Path $BuildOutputDir 'lib'),(Join-Path $BuildOutputDir 'share\extension') | Out-Null
    Copy-Item -LiteralPath $dlls[0].FullName -Destination (Join-Path $BuildOutputDir 'lib')
    Copy-Item -LiteralPath $ctls[0].FullName -Destination (Join-Path $BuildOutputDir 'share\extension')
    Copy-Item -LiteralPath $sqls[0].FullName -Destination (Join-Path $BuildOutputDir 'share\extension')
} finally {
    Pop-Location
    $env:PGRX_HOME=$oldPgrx
    $env:CARGO_TARGET_DIR=$oldTarget
    $env:CARGO_NET_OFFLINE=$oldOffline
    Remove-Item -LiteralPath $work -Recurse -Force
}
