$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = Join-Path $env:RUNNER_TEMP 'pg-parquet-pg19-probe'
New-Item -ItemType Directory -Path $root | Out-Null
$receipt = Join-Path $env:RUNNER_TEMP 'pg-parquet-pg19-receipt.json'
$pin = '65c5cef62a63c67a0852352f6cf78a9837320ea3'
$archive = 'postgresql-19.0-1-windows-x64-binaries.zip'
$expected = 'bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff'
function Invoke-Checked([string]$Exe, [string[]]$ArgsList) {
    & $Exe @ArgsList | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed ($LASTEXITCODE)" }
}
# pg_ctl can print "server started" while its inherited pipe stays open on Windows.
# File-redirection plus bounded process waits avoid retaining a native pipeline.
function Invoke-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label) {
 Write-Host "PROBE_PHASE $Label begin"
 $stdout=Join-Path $root "$Label.stdout"
 $stderr=Join-Path $root "$Label.stderr"
 # All arguments here are fixed flags or isolated filesystem paths; reject embedded quotes.
 if(@($ArgsList | Where-Object { $_.Contains('"') }).Count){throw 'Unexpected quoted process argument'}
 $quoted=($ArgsList | ForEach-Object { '"' + $_ + '"' }) -join ' '
 $proc=Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
 try {
  if(!$proc.WaitForExit($Seconds*1000)){
   $proc.Kill($true)
   throw "$Label timed out after $Seconds seconds"
  }
  $exit=$proc.ExitCode
  Get-Content $stdout -Tail 40 -ErrorAction SilentlyContinue | Out-Host
  Get-Content $stderr -Tail 40 -ErrorAction SilentlyContinue | Out-Host
  if($exit -ne 0){throw "$Label failed ($exit)"}
  Write-Host "PROBE_PHASE $Label passed"
 } finally { $proc.Dispose() }
}
function Read-Checked([string]$Exe, [string]$Arg) {
    $value = (& $Exe $Arg | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or !$value) { throw "$Exe $Arg failed" }
    return $value
}
$started = $false
$phase = 'build'
$portPatchHash = $null
$portPatchApplied = $false
$pgrxOverridePrepared = $false
$pgrxCrateHash = $null
$pgrxIncludeBefore = $null
$pgrxIncludeAfter = $null
try {
    $zip = Join-Path $root $archive
    Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$archive" -OutFile $zip -TimeoutSec 300
    if ((Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant() -cne $expected) { throw 'EDB SHA mismatch' }
    Expand-Archive $zip (Join-Path $root 'edb')
    $pg = Join-Path $root 'edb\pgsql'
    $pgConfig = Join-Path $pg 'bin\pg_config.exe'
    $version = Read-Checked $pgConfig '--version'
    if ($version -notmatch '^PostgreSQL 19\.') { throw "Unexpected PostgreSQL version $version" }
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
    $portPatch = Join-Path $PSScriptRoot '../pg_parquet-win32/windows-port.patch'
    $portPatchHash = (Get-FileHash $portPatch -Algorithm SHA256).Hash.ToLowerInvariant()
    $candidateInput = Get-Content (Join-Path $PSScriptRoot 'input.json') -Raw | ConvertFrom-Json
    if ($portPatchHash -cne $candidateInput.windowsPortPatch.sha256) { throw 'Windows port patch SHA mismatch' }
    Invoke-Checked 'git' @('-C',$src,'apply','--check','--whitespace=error-all',$portPatch)
    Invoke-Checked 'git' @('-C',$src,'apply','--whitespace=error-all',$portPatch)
    $portPatchApplied = $true
    $lock = Join-Path $src 'Cargo.lock'
    $lockHash = (Get-FileHash $lock -Algorithm SHA256).Hash.ToLowerInvariant()
    # Backport only the three PG19 root-alias casts from upstream pgrx #2524.
    # Use the exact published crate from the fixed original Cargo.lock and a scratch path override.
    # This does not rewrite the Cargo registry or change dependency manifests/versions.
    $aliasFix = $candidateInput.windowsPg19PgrxAliasBackport
    $actualLockBlob = (& git hash-object --no-filters $lock).Trim()
    if ($LASTEXITCODE -ne 0 -or $actualLockBlob -cne $aliasFix.crate.lockBlob) { throw 'Original Cargo.lock blob mismatch' }
    $crateFile = Join-Path $root 'pgrx-pg-sys-0.19.3.crate'
    Invoke-WebRequest -Uri $aliasFix.crate.url -OutFile $crateFile -TimeoutSec 300
    $pgrxCrateHash = (Get-FileHash -LiteralPath $crateFile -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($pgrxCrateHash -cne $aliasFix.crate.sha256) { throw 'Locked pgrx-pg-sys crate SHA mismatch' }
    Invoke-Checked 'tar.exe' @('-xzf',$crateFile,'-C',$root)
    $crateRoot = Join-Path $root 'pgrx-pg-sys-0.19.3'
    $includeRs = Join-Path $crateRoot 'src\include.rs'
    $pgrxIncludeBefore = (Get-FileHash -LiteralPath $includeRs -Algorithm SHA256).Hash.ToLowerInvariant()
    $includeBlob = (& git hash-object --no-filters $includeRs).Trim()
    if ($LASTEXITCODE -ne 0 -or $includeBlob -cne $aliasFix.include.preimageBlob -or $pgrxIncludeBefore -cne $aliasFix.include.preimageSha256) { throw 'pgrx include.rs preimage mismatch' }
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $includeText = [IO.File]::ReadAllText($includeRs,$utf8)
    $oldAliases = @(
        '        pub const BUFFER_LOCK_UNLOCK: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_UNLOCK;',
        '        pub const BUFFER_LOCK_SHARE: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_SHARE;',
        '        pub const BUFFER_LOCK_EXCLUSIVE: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_EXCLUSIVE;'
    ) -join "`n"
    $newAliases = @(
        '        pub const BUFFER_LOCK_UNLOCK: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_UNLOCK as u32;',
        '        pub const BUFFER_LOCK_SHARE: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_SHARE as u32;',
        '        pub const BUFFER_LOCK_EXCLUSIVE: u32 =',
        '            crate::pg19::BufferLockMode::BUFFER_LOCK_EXCLUSIVE as u32;'
    ) -join "`n"
    $firstAlias = $includeText.IndexOf($oldAliases,[StringComparison]::Ordinal)
    if ($firstAlias -lt 0 -or $firstAlias -ne $includeText.LastIndexOf($oldAliases,[StringComparison]::Ordinal)) { throw 'pgrx alias preimage not unique' }
    [IO.File]::WriteAllText($includeRs,$includeText.Replace($oldAliases,$newAliases),$utf8)
    $pgrxIncludeAfter = (Get-FileHash -LiteralPath $includeRs -Algorithm SHA256).Hash.ToLowerInvariant()
    $patchedBlob = (& git hash-object --no-filters $includeRs).Trim()
    if ($LASTEXITCODE -ne 0 -or $patchedBlob -cne $aliasFix.include.postimageBlob -or $pgrxIncludeAfter -cne $aliasFix.include.postimageSha256) { throw 'pgrx include.rs postimage mismatch' }
    # The parent scratch config is discovered by cargo run from $src; upstream .cargo/config.toml is unchanged.
    $cargoScratch = Join-Path $root '.cargo'
    New-Item -ItemType Directory -Path $cargoScratch | Out-Null
    $cargoScratchConfig = Join-Path $cargoScratch 'config.toml'
    [IO.File]::WriteAllText($cargoScratchConfig,'paths = ["pgrx-pg-sys-0.19.3"]' + "`n",$utf8)
    $pgrxOverridePrepared = $true
    Write-Host 'PG19 pgrx-pg-sys 0.19.3 scratch alias backport prepared; original lock preserved'
    Push-Location $src
    try {
        Invoke-Checked 'cargo' @('pgrx','init','--pg19',$pgConfig)
        # PG19 requires C11. The reproduced pgrx C shim invocation used bare MSVC C mode.
        # Use the exact cc-rs x64 MSVC CFLAGS key for this child build only;
        # keep the existing source, SDK bytes, Cargo.lock and Rust/C++ flags unchanged.
        $cflagsKey = 'CFLAGS_x86_64-pc-windows-msvc'
        $savedCflags = [Environment]::GetEnvironmentVariable($cflagsKey,'Process')
        # cc-rs stops supplying its default warning flags when any CFLAGS key is set.
        # Preserve the prior MSVC /W4 default from the failed run when none was set.
        $cflagsKeys = @($cflagsKey,'CFLAGS_x86_64_pc_windows_msvc','HOST_CFLAGS','CFLAGS')
        $hadCflags = @($cflagsKeys | Where-Object { $null -ne [Environment]::GetEnvironmentVariable($_,'Process') }).Count -gt 0
        $standardFlags = if ($hadCflags) { '/std:c11' } else { '/W4 /std:c11' }
        try {
            $pg19Cflags = ($savedCflags + ' ' + $standardFlags).Trim()
            [Environment]::SetEnvironmentVariable($cflagsKey,$pg19Cflags,'Process')
            Write-Host 'PG19 MSVC C standard: /std:c11 (isolated cargo pgrx install)'
            Invoke-Checked 'cargo' @('pgrx','install','--release','--pg-config',$pgConfig,'--features','pg19','--no-default-features','--cargo=--locked')
        } finally { [Environment]::SetEnvironmentVariable($cflagsKey,$savedCflags,'Process') }
    } finally { Pop-Location; Remove-Item -LiteralPath $cargoScratchConfig -Force }
    if ((Get-FileHash $lock -Algorithm SHA256).Hash.ToLowerInvariant() -cne $lockHash) { throw 'Cargo.lock changed' }
    $dll = Join-Path $lib 'pg_parquet.dll'
    $control = Join-Path $ext 'pg_parquet.control'
    if (!(Test-Path $dll) -or !(Test-Path $control)) { throw 'Installed extension DLL/control missing' }
    $data = Join-Path $root 'data'
    $serverLog = Join-Path $root 'server.log'
    $pgCtl = Join-Path $pg 'bin\pg_ctl.exe'
    $phase = 'pg-init'
    Invoke-Checked (Join-Path $pg 'bin\initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8')
    @"
port=55439
listen_addresses='127.0.0.1'
shared_preload_libraries='pg_parquet'
"@ | Add-Content (Join-Path $data 'postgresql.conf') -Encoding ascii
    $phase = 'pg-start'
    $started = $true
    Invoke-Bounded $pgCtl @('-D',$data,'-l',$serverLog,'-w','-t','30','start') 45 'pg-start'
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
    $phase = 'pg-smoke'
    Write-Host 'PROBE_PHASE pg-smoke begin'
    Invoke-Checked (Join-Path $pg 'bin\psql.exe') @('-X','-h','127.0.0.1','-p','55439','-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-f',$sqlPath)
    Write-Host 'PROBE_PHASE pg-smoke passed'
    $phase = 'scratch-package'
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
    $package = Join-Path $root 'pg_parquet-0.6.2-pg19-windows-x64-candidate.zip'
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $package
    $sha = (Get-FileHash $package -Algorithm SHA256).Hash.ToLowerInvariant()
    $phase = 'pg-stop'
    Invoke-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop'
    $started = $false
    @{ status='pass'; upstreamCommit=$pin; pgMajor=19; pgrx='0.19.3'; sdkSha256=$expected; cargoLockSha256=$lockHash; windowsPortPatchSha256=$portPatchHash; windowsPortApplied=$portPatchApplied; pgrxPgSysOverridePrepared=$pgrxOverridePrepared; pgrxPgSysOriginalCrateSha256=$pgrxCrateHash; pgrxPgSysIncludePreimageSha256=$pgrxIncludeBefore; pgrxPgSysIncludePostimageSha256=$pgrxIncludeAfter; zipSha256=$sha; zipBytes=(Get-Item $package).Length; sqlCount=$sqlFiles.Count; createExtension=$true; localParquetRoundTrip=$true; redistributionNoticeComplete=$false; originalUpload=$false } | ConvertTo-Json | Set-Content $receipt -Encoding utf8NoBOM
} catch {
    @{status='fail'; phase=$phase; upstreamCommit=$pin; pgMajor=19; windowsPortPatchSha256=$portPatchHash; windowsPortApplied=$portPatchApplied; pgrxPgSysOverridePrepared=$pgrxOverridePrepared; pgrxPgSysOriginalCrateSha256=$pgrxCrateHash; pgrxPgSysIncludePreimageSha256=$pgrxIncludeBefore; pgrxPgSysIncludePostimageSha256=$pgrxIncludeAfter; originalUpload=$false} | ConvertTo-Json | Set-Content $receipt -Encoding utf8NoBOM
    throw
} finally {
    if ($started) { Invoke-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop-cleanup' }
}
