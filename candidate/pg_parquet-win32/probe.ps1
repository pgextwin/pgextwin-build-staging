$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = Join-Path $env:RUNNER_TEMP 'pg-parquet-probe'
New-Item -ItemType Directory -Path $root | Out-Null
$receipt = Join-Path $env:RUNNER_TEMP 'pg-parquet-receipt.json'
$pin = '65c5cef62a63c67a0852352f6cf78a9837320ea3'
$archive = 'postgresql-17.12-4-windows-x64-binaries.zip'
$expected = 'a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08'
function Invoke-Checked([string]$Exe, [string[]]$ArgsList) {
    & $Exe @ArgsList | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed ($LASTEXITCODE)" }
}
function Read-Checked([string]$Exe, [string]$Arg) {
    $value = (& $Exe $Arg | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or !$value) { throw "$Exe $Arg failed" }
    return $value
}
$started = $false
$portPatchHash = $null
$portPatchApplied = $false
try {
    $zip = Join-Path $root $archive
    Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$archive" -OutFile $zip -TimeoutSec 300
    if ((Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant() -cne $expected) { throw 'EDB SHA mismatch' }
    Expand-Archive $zip (Join-Path $root 'edb')
    $pg = Join-Path $root 'edb\pgsql'
    $pgConfig = Join-Path $pg 'bin\pg_config.exe'
    $version = Read-Checked $pgConfig '--version'
    if ($version -notmatch '^PostgreSQL 17\.') { throw "Unexpected PostgreSQL version $version" }
    $lib = [IO.Path]::GetFullPath((Read-Checked $pgConfig '--pkglibdir'))
    $ext = Join-Path ([IO.Path]::GetFullPath((Read-Checked $pgConfig '--sharedir'))) 'extension'
    $boundary = [IO.Path]::GetFullPath($pg) + [IO.Path]::DirectorySeparatorChar
    if (!$lib.StartsWith($boundary,[StringComparison]::OrdinalIgnoreCase) -or !$ext.StartsWith($boundary,[StringComparison]::OrdinalIgnoreCase)) { throw 'pg_config paths escape isolated PG prefix' }
    $env:PATH = (Join-Path $pg 'bin') + ';' + $env:PATH
    $clang = 'C:\Program Files\LLVM\bin'
    if (!(Test-Path (Join-Path $clang 'libclang.dll'))) { throw 'Runner LLVM libclang missing' }
    $env:LIBCLANG_PATH = $clang
    Invoke-Checked 'rustup' @('show')
    Invoke-Checked 'cargo' @('install','--locked','cargo-pgrx@0.19.3')
    $src = Join-Path $root 'src'
    Invoke-Checked 'git' @('clone','--no-checkout','https://github.com/CrunchyData/pg_parquet.git',$src)
    # Apply the port delta to the exact pinned bytes, not a CRLF-converted checkout.
    Invoke-Checked 'git' @('-C',$src,'config','core.autocrlf','false')
    Invoke-Checked 'git' @('-C',$src,'checkout','--detach',$pin)
    $actual = (& git -C $src rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0 -or $actual -cne $pin) { throw 'upstream HEAD mismatch' }
    $portPatch = Join-Path $PSScriptRoot 'windows-port.patch'
    $portPatchHash = (Get-FileHash $portPatch -Algorithm SHA256).Hash.ToLowerInvariant()
    $candidateInput = Get-Content (Join-Path $PSScriptRoot 'input.json') -Raw | ConvertFrom-Json
    if ($portPatchHash -cne $candidateInput.windowsPortPatch.sha256) { throw 'Windows port patch SHA mismatch' }
    Invoke-Checked 'git' @('-C',$src,'apply','--check','--whitespace=error-all',$portPatch)
    Invoke-Checked 'git' @('-C',$src,'apply','--whitespace=error-all',$portPatch)
    $portPatchApplied = $true
    $lock = Join-Path $src 'Cargo.lock'
    $lockHash = (Get-FileHash $lock -Algorithm SHA256).Hash.ToLowerInvariant()
    Push-Location $src
    try {
        Invoke-Checked 'cargo' @('pgrx','init','--pg17',$pgConfig)
        Invoke-Checked 'cargo' @('pgrx','install','--release','--pg-config',$pgConfig,'--features','pg17','--no-default-features','--cargo=--locked')
    } finally { Pop-Location }
    if ((Get-FileHash $lock -Algorithm SHA256).Hash.ToLowerInvariant() -cne $lockHash) { throw 'Cargo.lock changed' }
    $dll = Join-Path $lib 'pg_parquet.dll'
    $control = Join-Path $ext 'pg_parquet.control'
    if (!(Test-Path $dll) -or !(Test-Path $control)) { throw 'Installed extension DLL/control missing' }
    $data = Join-Path $root 'data'
    $serverLog = Join-Path $root 'server.log'
    $pgCtl = Join-Path $pg 'bin\pg_ctl.exe'
    Invoke-Checked (Join-Path $pg 'bin\initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8')
    @"
port=55439
listen_addresses='127.0.0.1'
shared_preload_libraries='pg_parquet'
"@ | Add-Content (Join-Path $data 'postgresql.conf') -Encoding ascii
    Invoke-Checked $pgCtl @('-D',$data,'-l',$serverLog,'-w','start')
    $started = $true
    $file = (Join-Path $root 'fixture.parquet').Replace('\','/').Replace("'","''")
    $sql = @'
CREATE EXTENSION pg_parquet;
CREATE TABLE fixture_source (id integer, label text);
INSERT INTO fixture_source VALUES (1,'alpha'),(2,'beta');
COPY fixture_source TO '__FIXTURE__' WITH (FORMAT parquet);
CREATE TABLE fixture_result (LIKE fixture_source);
COPY fixture_result FROM '__FIXTURE__' WITH (FORMAT parquet);
DO $dollar$ BEGIN
IF (SELECT array_agg(id ORDER BY id) FROM fixture_result) IS DISTINCT FROM ARRAY[1,2] OR
   (SELECT array_agg(label ORDER BY id) FROM fixture_result) IS DISTINCT FROM ARRAY['alpha','beta'] THEN
  RAISE EXCEPTION 'Parquet round-trip mismatch';
END IF; END $dollar$;
'@
    $sql = $sql.Replace('__FIXTURE__',$file)
    $sqlPath = Join-Path $root 'smoke.sql'
    Set-Content $sqlPath $sql -Encoding utf8NoBOM
    Invoke-Checked (Join-Path $pg 'bin\psql.exe') @('-X','-h','127.0.0.1','-p','55439','-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-f',$sqlPath)
    $stage = Join-Path $root 'package'
    New-Item -ItemType Directory (Join-Path $stage 'lib'),(Join-Path $stage 'share\extension') -Force | Out-Null
    Copy-Item $dll (Join-Path $stage 'lib')
    Copy-Item $control (Join-Path $stage 'share\extension')
    $sqlFiles = @(Get-ChildItem $ext -File -Filter 'pg_parquet--*.sql')
    if (!$sqlFiles.Count) { throw 'Installed SQL missing' }
    $sqlFiles | Copy-Item -Destination (Join-Path $stage 'share\extension')
    Copy-Item (Join-Path $src 'LICENSE') (Join-Path $stage 'LICENSE')
    Copy-Item $lock (Join-Path $stage 'Cargo.lock')
    # Scratch-only ZIP. Cargo.lock is component inventory, not a completed redistribution notice pack.
    $package = Join-Path $root 'pg_parquet-0.6.2-pg17-windows-x64-candidate.zip'
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $package
    $sha = (Get-FileHash $package -Algorithm SHA256).Hash.ToLowerInvariant()
    Invoke-Checked $pgCtl @('-D',$data,'-m','fast','-w','stop')
    $started = $false
    @{ status='pass'; upstreamCommit=$pin; pgMajor=17; pgrx='0.19.3'; sdkSha256=$expected; cargoLockSha256=$lockHash; windowsPortPatchSha256=$portPatchHash; windowsPortApplied=$portPatchApplied; zipSha256=$sha; zipBytes=(Get-Item $package).Length; sqlCount=$sqlFiles.Count; createExtension=$true; localParquetRoundTrip=$true; redistributionNoticeComplete=$false; originalUpload=$false } | ConvertTo-Json | Set-Content $receipt -Encoding utf8NoBOM
} catch {
    @{status='fail'; upstreamCommit=$pin; pgMajor=17; windowsPortPatchSha256=$portPatchHash; windowsPortApplied=$portPatchApplied; originalUpload=$false} | ConvertTo-Json | Set-Content $receipt -Encoding utf8NoBOM
    throw
} finally {
    if ($started) { Invoke-Checked $pgCtl @('-D',$data,'-m','fast','-w','stop') }
}
