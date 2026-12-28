$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$spec = Get-Content (Join-Path $PSScriptRoot 'input.json') -Raw | ConvertFrom-Json
$root = Join-Path $env:RUNNER_TEMP ('parquet-fdw-pg17-' + $env:GITHUB_RUN_ID)
$receipt = Join-Path $env:RUNNER_TEMP 'parquet-fdw-pg17-receipt.json'
$started = $false
$phase = 'prepare'
$cleanup = $false
$ownsRoot = $false
$observed = [ordered]@{
    status='fail'; phase=$phase; candidateCommit=$env:GITHUB_SHA
    pgMajor=17; upstreamCommit=$spec.upstreamCommit; vcpkgCommit=$spec.registry.commit
    arrowVersion=$spec.arrow.version; sourceBlobsMatched=0; patchPostShaMatched=0; portManifestsMatched=0
    installedPortCount=0; windowsDllBuilt=$false; createExtension=$false
    localParquetRead=$false; scratchZipSha256=$null; scratchZipBytes=$null
    runtimeDlls=@(); sdkNameCollisions=@(); noticeCopies=0; noticesNotFound=@(); noticeSources=@(); runtimePortOwners=@()
    formalDependencySelection=$false; redistributionNoticeComplete=$false
    originalUpload=$false; scratchCleanup=$false
}
function Invoke-Checked([string]$Exe, [string[]]$ArgsList) {
    & $Exe @ArgsList | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$Exe exited $LASTEXITCODE" }
}
function Read-Checked([string]$Exe, [string[]]$ArgsList) {
    $value = (& $Exe @ArgsList | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or !$value) { throw "$Exe failed or empty" }
    return $value
}
function Hash-Sha256([string]$File) {
    if (!(Test-Path -LiteralPath $File -PathType Leaf)) { throw "Missing required file: $File" }
    return (Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLowerInvariant()
}
function Match-Sha256([string]$File, [string]$Expected) {
    $actual = Hash-Sha256 $File
    if ($actual -cne $Expected) { throw "SHA-256 mismatch: $File expected=$Expected actual=$actual" }
}
function Download-Pinned($Pin, [string]$File, [string]$Algorithm='SHA256') {
    Invoke-WebRequest -Uri $Pin.url -OutFile $File -TimeoutSec 420
    $expected = if ($Algorithm -eq 'SHA512') { $Pin.sha512 } else { $Pin.sha256 }
    if ((Get-Item -LiteralPath $File).Length -ne $Pin.bytes -or
        (Get-FileHash -LiteralPath $File -Algorithm $Algorithm).Hash.ToLowerInvariant() -cne $expected) { throw "Pinned download mismatch: $File" }
}
function Invoke-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label) {
    Write-Host "PROBE_PHASE $Label begin"
    if (@($ArgsList | Where-Object { $_.Contains('"') }).Count) { throw 'Unexpected embedded quote' }
    $quoted = ($ArgsList | ForEach-Object { '"' + $_ + '"' }) -join ' '
    $stdout = Join-Path $root "$Label.stdout"
    $stderr = Join-Path $root "$Label.stderr"
    $proc = Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    try {
        if (!$proc.WaitForExit($Seconds*1000)) { $proc.Kill($true); throw "$Label timed out" }
        $ec = $proc.ExitCode
        Get-Content $stdout -Tail 40 -ErrorAction SilentlyContinue | Out-Host
        Get-Content $stderr -Tail 40 -ErrorAction SilentlyContinue | Out-Host
        if ($ec -ne 0) { throw "$Label exited $ec" }
    } finally { $proc.Dispose() }
}
# Enumerate native import closure using the same MSVC installation as the build.
# SDK/System32 files are prerequisites, never overwritten or rebundled.
function Resolve-Closure([string]$Entry,[string]$VcpkgBin,[string]$PgBin,[string]$Dumpbin) {
    $found = @{}
    $queue = [Collections.Generic.Queue[string]]::new()
    $queue.Enqueue($Entry)
    while ($queue.Count) {
        $file = $queue.Dequeue()
        $out = Read-Checked $Dumpbin @('/dependents',$file)
        $imports = [regex]::Matches($out,'(?im)^\s+([A-Za-z0-9_.+-]+\.(?:dll|exe))\s*$')
        foreach ($match in $imports) {
            $name = $match.Groups[1].Value
            if ($found.ContainsKey($name)) { continue }
            $p = Join-Path $PgBin $name
            $v = Join-Path $VcpkgBin $name
            $sys = Join-Path (Join-Path $env:WINDIR 'System32') $name
            if (Test-Path -LiteralPath $p -PathType Leaf) {
                $h = Hash-Sha256 $p
                $vh = if(Test-Path -LiteralPath $v -PathType Leaf){Hash-Sha256 $v}else{$null}
                $found[$name] = [pscustomobject]@{name=$name;origin='pg-sdk';sha256=$h;vcpkgCandidateSha256=$vh}
            } elseif (Test-Path -LiteralPath $v -PathType Leaf) {
                $found[$name] = [pscustomobject]@{name=$name;origin='vcpkg';sha256=(Hash-Sha256 $v);vcpkgCandidateSha256=$null}
                $queue.Enqueue($v)
            } elseif ($name -match '^(api-ms-win-|ext-ms-win-)' -or (Test-Path -LiteralPath $sys -PathType Leaf)) {
                $found[$name] = [pscustomobject]@{name=$name;origin='windows';sha256=$null;vcpkgCandidateSha256=$null}
            } else { throw "Unresolved native DLL import: $name" }
        }
    }
    return @($found.Values | Sort-Object name)
}
try {
    if (Test-Path -LiteralPath $root) { throw 'Probe scratch path already exists' }
    if ($root -match '\s' -or $root.Contains("'")) { throw 'Scratch path incompatible with upstream filename-list grammar' }
    New-Item -ItemType Directory -Path $root | Out-Null
    $ownsRoot = $true
    $phase = 'fixed-inputs'
    $srcArchive = Join-Path $root 'upstream.tar.gz'
    Download-Pinned $spec.source $srcArchive
    Invoke-Checked 'tar.exe' @('-xzf',$srcArchive,'-C',$root)
    $src = Join-Path $root ('parquet_fdw-' + $spec.upstreamCommit)
    foreach ($entry in $spec.source.blobs.PSObject.Properties) {
        $file = Join-Path $src $entry.Name
        if ((Read-Checked 'git' @('hash-object','--no-filters',$file)) -cne $entry.Value) {
            throw "Upstream blob mismatch: $($entry.Name)"
        }
        $observed.sourceBlobsMatched++
    }
    $patch = Join-Path $PSScriptRoot 'windows-port.patch'
    Match-Sha256 $patch $spec.patch.sha256
    Push-Location $src
    try {
        # Git for Windows can convert patched LF source to CRLF even outside a
        # repository. Use a command-local LF override; do not normalize hashes.
        Invoke-Checked 'git' @('-c','core.autocrlf=false','-c','core.eol=lf','apply','--check','--whitespace=error-all',$patch)
        Invoke-Checked 'git' @('-c','core.autocrlf=false','-c','core.eol=lf','apply','--whitespace=error-all',$patch)
        Invoke-Checked 'git' @('-c','core.autocrlf=false','-c','core.eol=lf','apply','--reverse','--check','--whitespace=nowarn',$patch)
    } finally { Pop-Location }
    foreach ($entry in $spec.patch.postSha256.PSObject.Properties) {
        Match-Sha256 (Join-Path $src $entry.Name) $entry.Value
        $observed.patchPostShaMatched++
    }
    $sdkZip = Join-Path $root $spec.sdk.file
    Download-Pinned $spec.sdk $sdkZip
    Expand-Archive -LiteralPath $sdkZip -DestinationPath (Join-Path $root 'edb')
    $pg = Join-Path $root 'edb\pgsql'
    $pgBin = Join-Path $pg 'bin'
    foreach ($entry in $spec.sdk.members.PSObject.Properties) { Match-Sha256 (Join-Path $pg $entry.Name) $entry.Value }
    $observed.sdkSha256 = $spec.sdk.sha256
    $pgConfig = Join-Path $pgBin 'pg_config.exe'
    if ((Read-Checked $pgConfig @('--version')) -cne 'PostgreSQL 17.12') { throw 'Unexpected PG SDK version' }
    $pgLib = [IO.Path]::GetFullPath((Read-Checked $pgConfig @('--pkglibdir')))
    $pgExt = Join-Path ([IO.Path]::GetFullPath((Read-Checked $pgConfig @('--sharedir')))) 'extension'
    $bound = [IO.Path]::GetFullPath($pg) + [IO.Path]::DirectorySeparatorChar
    if (!$pgLib.StartsWith($bound,[StringComparison]::OrdinalIgnoreCase) -or !$pgExt.StartsWith($bound,[StringComparison]::OrdinalIgnoreCase)) { throw 'SDK prefix mismatch' }

    $regArchive = Join-Path $root 'vcpkg.tar.gz'
    Download-Pinned $spec.registry $regArchive
    Invoke-Checked 'tar.exe' @('-xzf',$regArchive,'-C',$root)
    $vcpkg = Join-Path $root ('vcpkg-' + $spec.registry.commit)
    foreach ($entry in $spec.registry.manifestsSha256.PSObject.Properties) { Match-Sha256 (Join-Path $vcpkg $entry.Name) $entry.Value }
    foreach ($port in $spec.registry.ports) {
        Match-Sha256 (Join-Path $vcpkg ('ports/' + $port.name + '/vcpkg.json')) $port.manifestSha256
        $observed.portManifestsMatched++
    }
    $vcpkgExe = Join-Path $vcpkg 'vcpkg.exe'
    Download-Pinned $spec.registry.tool $vcpkgExe
    $env:VCPKG_ROOT = $vcpkg
    $env:VCPKG_DISABLE_METRICS = '1'
    $env:VCPKG_BINARY_SOURCES = 'clear'
    $env:VCPKG_DOWNLOADS = Join-Path $vcpkg 'downloads'
    New-Item -ItemType Directory $env:VCPKG_DOWNLOADS -Force | Out-Null
    $arrowArchive = Join-Path $env:VCPKG_DOWNLOADS 'apache-arrow-17.0.0.tar.gz'
    Download-Pinned $spec.arrow $arrowArchive 'SHA512'
    Invoke-Checked 'tar.exe' @('-xzf',$arrowArchive,'-C',$root,'apache-arrow-17.0.0/LICENSE.txt','apache-arrow-17.0.0/NOTICE.txt')
    foreach ($entry in $spec.arrow.notices.PSObject.Properties) {
        Match-Sha256 (Join-Path $root ('apache-arrow-17.0.0/' + $entry.Name)) $entry.Value
    }

    # Run 52410447151: pkg-config host bootstrap at 2.2.0 returned 404.
    # The fixed registry already carries pkgconf 2.3.0 as a host port; use
    # its official MSYS2 archive pinned by the later Microsoft acquire script,
    # without editing any target port/registry or accepting a different hash.
    $phase = 'pkg-config-host'
    $hostPin = $spec.registry.hostPkgConfig.replacement
    $hostArchive = Join-Path $root $hostPin.package
    Download-Pinned $hostPin $hostArchive 'SHA512'
    Match-Sha256 $hostArchive $hostPin.sha256
    $hostRoot = Join-Path $root 'pkg-config-host'
    New-Item -ItemType Directory -Path $hostRoot | Out-Null
    Push-Location $hostRoot
    try { Invoke-Checked 'cmake.exe' @('-E','tar','xf',$hostArchive) } finally { Pop-Location }
    foreach ($entry in $hostPin.members.PSObject.Properties) {
        Match-Sha256 (Join-Path $hostRoot $entry.Name) $entry.Value
    }
    $pkgConfig = Join-Path $hostRoot 'mingw64/bin/pkg-config.exe'
    $pkgConfigVersion = Read-Checked $pkgConfig @('--version')
    if ($pkgConfigVersion -cne $hostPin.version) { throw 'Pinned host pkg-config version mismatch' }
    # Both names are documented/supported by the exact vcpkg acquisition and
    # clean-env code. The explicit path is isolated; no PATH or registry edits.
    $env:PKG_CONFIG = $pkgConfig.Replace('\','/')
    $env:VCPKG_KEEP_ENV_VARS = (@(@($env:VCPKG_KEEP_ENV_VARS -split ';') + 'PKG_CONFIG') |
        Where-Object { $_ } | Sort-Object -Unique) -join ';'
    $observed.hostPkgConfig = [ordered]@{
        version=$pkgConfigVersion; archiveSha512=$hostPin.sha512
        exeSha256=(Hash-Sha256 $pkgConfig)
        dllSha256=(Hash-Sha256 (Join-Path $hostRoot 'mingw64/bin/libpkgconf-5.dll'))
        sourcePinCommit=$hostPin.pinCommit; targetPortCountUnchanged=$spec.registry.ports.Count
    }

    $phase = 'vcpkg-build'
    # VS2022 host/x64. Absolute compiler installation also constrains vcpkg autodetection.
    $vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
    $vs = Read-Checked $vswhere @('-latest','-products','*','-version','[17.0,18.0)','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-property','installationPath')
    $env:VCPKG_VISUAL_STUDIO_PATH = $vs
    $toolset = @(Get-ChildItem (Join-Path $vs 'VC\Tools\MSVC') -Directory |
        Sort-Object { [version]$_.Name } -Descending | Select-Object -First 1)
    if ($toolset.Count -ne 1) { throw 'MSVC v143 installation not found' }
    $dumpbin = Join-Path $toolset[0].FullName 'bin\Hostx64\x64\dumpbin.exe'
    $observed.msvcToolsetObserved = $toolset[0].Name
    Invoke-Checked $vcpkgExe @('version','--disable-metrics')
    Push-Location $vcpkg
    try {
        Invoke-Checked $vcpkgExe @('install',$spec.registry.installSpec,'--host-triplet=x64-windows','--disable-metrics')
        $listed = Read-Checked $vcpkgExe @('list','--disable-metrics')
    } finally { Pop-Location }
    $installMap = @{}
    foreach($line in ($listed -split "\r?\n")){
        if($line -match '^([a-z0-9-]+):x64-windows\s+(\S+)'){
            $installMap[$Matches[1]]=$Matches[2]
        }
    }
    if($installMap.Count -ne $spec.registry.ports.Count){throw 'Installed dependency plan count mismatch'}
    foreach($port in $spec.registry.ports) {
        if(!$installMap.ContainsKey($port.name) -or $installMap[$port.name] -cne $port.version){throw "Installed dependency version mismatch: $($port.name)"}
        $observed.installedPortCount++
    }
    $vcpkgBin = Join-Path $vcpkg 'installed\x64-windows\bin'
    $phase = 'msvc-build'
    $build = Join-Path $root 'build'
    Invoke-Checked 'cmake.exe' @('-S',$PSScriptRoot,'-B',$build,'-G','Visual Studio 17 2022','-A','x64','-T','v143,host=x64',"-DCMAKE_GENERATOR_INSTANCE=$vs","-DCMAKE_TOOLCHAIN_FILE=$vcpkg/scripts/buildsystems/vcpkg.cmake",'-DVCPKG_TARGET_TRIPLET=x64-windows','-DVCPKG_HOST_TRIPLET=x64-windows','-DVCPKG_MANIFEST_MODE=OFF',"-DVCPKG_INSTALLED_DIR=$vcpkg/installed","-DPG_ROOT=$pg","-DUPSTREAM_ROOT=$src")
    Invoke-Checked 'cmake.exe' @('--build',$build,'--config','Release','--parallel','2')
    $dll = Join-Path $build 'bin\parquet_fdw.dll'
    $writer = Join-Path $build 'bin\parquet_fixture.exe'
    $observed.extensionSha256 = Hash-Sha256 $dll
    $observed.windowsDllBuilt = $true
    $phase = 'dll-closure'
    $extensionImports = @(Resolve-Closure $dll $vcpkgBin $pgBin $dumpbin)
    $writerImports = @(Resolve-Closure $writer $vcpkgBin $pgBin $dumpbin)
    $observed.runtimeDlls = $extensionImports
    $ownerFiles = @(Get-ChildItem (Join-Path $vcpkg 'installed/vcpkg/info') -File -Filter '*.list')
    foreach ($dep in @($extensionImports | Where-Object origin -eq 'vcpkg')) {
        $member = 'x64-windows/bin/' + $dep.name
        $owners = @($ownerFiles | Where-Object { @((Get-Content $_.FullName) | Where-Object { $_ -ieq $member }).Count -gt 0 } | ForEach-Object Name)
        $observed.runtimePortOwners += [pscustomobject]@{dll=$dep.name;installedList=$owners}
    }
    $observed.sdkNameCollisions = @($extensionImports | Where-Object {
        $_.origin -eq 'pg-sdk' -and $_.vcpkgCandidateSha256 -and $_.sha256 -cne $_.vcpkgCandidateSha256
    })
    if (!@($extensionImports | Where-Object { $_.origin -eq 'vcpkg' -and $_.name -match '^arrow.*\.dll$' }).Count -or
        !@($extensionImports | Where-Object { $_.origin -eq 'vcpkg' -and $_.name -match '^parquet.*\.dll$' }).Count) { throw 'Dynamic Arrow/Parquet import not observed' }
    $allImports=@($extensionImports+$writerImports | Where-Object origin -eq 'vcpkg' | Sort-Object name -Unique)
    foreach($dep in $allImports){
        $dst = Join-Path $pgBin $dep.name
        if(Test-Path -LiteralPath $dst) { throw "Refusing SDK overwrite: $($dep.name)" }
        Copy-Item -LiteralPath (Join-Path $vcpkgBin $dep.name) -Destination $dst
        Match-Sha256 $dst $dep.sha256
    }
    $env:PATH = $pgBin + ';' + $env:PATH
    Copy-Item -LiteralPath $dll -Destination $pgLib
    $sqlFiles = @(Get-ChildItem $src -File -Filter 'parquet_fdw--*.sql')
    if($sqlFiles.Count -ne 2){throw 'Unexpected upstream SQL installation set'}
    $sqlFiles | Copy-Item -Destination $pgExt
    Copy-Item (Join-Path $src 'parquet_fdw.control') $pgExt
    $phase = 'fixture'
    $fixture = Join-Path $root 'fixture.parquet'
    $writerOutput = Read-Checked $writer @($fixture)
    if ($writerOutput -notmatch 'PARQUET_FIXTURE_PASS rows=2 rowgroups=2 codec=SNAPPY') { throw 'Parquet fixture generation failed' }
    $observed.fixtureSha256 = Hash-Sha256 $fixture
    $observed.fixtureBytes = (Get-Item $fixture).Length

    $phase = 'pg-init'
    $data=Join-Path $root 'data'
    $pgCtl=Join-Path $pgBin 'pg_ctl.exe'
    $serverLog=Join-Path $root 'server.log'
    Invoke-Checked (Join-Path $pgBin 'initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8')
    @"
port=55439
listen_addresses='127.0.0.1'
"@ | Add-Content (Join-Path $data 'postgresql.conf') -Encoding ascii
    $phase='pg-start'
    $started=$true
    Invoke-Bounded $pgCtl @('-D',$data,'-l',$serverLog,'-w','-t','30','start') 45 'pg-start'
    $phase='pg-smoke'
    $sql=@'
CREATE EXTENSION parquet_fdw;
CREATE SERVER parquet_probe FOREIGN DATA WRAPPER parquet_fdw;
CREATE USER MAPPING FOR CURRENT_USER SERVER parquet_probe OPTIONS (user 'postgres');
CREATE FOREIGN TABLE parquet_probe_table(id integer, label text)
SERVER parquet_probe OPTIONS (filename '__FIXTURE__', sorted 'id', use_mmap 'false', use_threads 'false');
DO $body$ BEGIN
 IF (SELECT extversion FROM pg_extension WHERE extname='parquet_fdw') IS DISTINCT FROM '0.2'
 OR (SELECT array_agg(id ORDER BY id) FROM parquet_probe_table) IS DISTINCT FROM ARRAY[1,2]
 OR (SELECT array_agg(label ORDER BY id) FROM parquet_probe_table) IS DISTINCT FROM ARRAY['alpha','beta']
 OR (SELECT label FROM parquet_probe_table WHERE id=2) IS DISTINCT FROM 'beta'
 THEN RAISE EXCEPTION 'native parquet_fdw local read mismatch'; END IF;
END $body$;
SELECT 'PARQUET_FDW_PG17_PASS';
'@
    $sql = $sql.Replace('__FIXTURE__',$fixture.Replace('\','/').Replace("'","''"))
    $sqlPath=Join-Path $root 'smoke.sql'
    Set-Content -LiteralPath $sqlPath $sql -Encoding utf8NoBOM
    $out=Read-Checked (Join-Path $pgBin 'psql.exe') @('-X','-A','-t','-h','127.0.0.1','-p','55439','-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-f',$sqlPath)
    if($out -notmatch 'PARQUET_FDW_PG17_PASS'){throw 'Native SQL pass marker missing'}
    $observed.createExtension=$true; $observed.localParquetRead=$true
    $phase='scratch-package'
    $stage=Join-Path $root 'package'
    $stageLib=Join-Path $stage 'lib'
    $stageExt=Join-Path $stage 'share\extension'
    $stageBin=Join-Path $stage 'bin'
    $stageNotices=Join-Path $stage 'third-party'
    New-Item -ItemType Directory $stageLib,$stageExt,$stageBin,$stageNotices -Force | Out-Null
    Copy-Item $dll $stageLib
    $sqlFiles | Copy-Item -Destination $stageExt
    Copy-Item (Join-Path $src 'parquet_fdw.control') $stageExt
    Copy-Item (Join-Path $src 'LICENSE.md') (Join-Path $stage 'LICENSE.md')
    foreach($dep in @($extensionImports | Where-Object origin -eq 'vcpkg')){
        Copy-Item (Join-Path $vcpkgBin $dep.name) (Join-Path $stageBin $dep.name)
    }
    $arrowNotice=Join-Path $stageNotices 'apache-arrow'
    New-Item -ItemType Directory $arrowNotice -Force | Out-Null
    foreach($entry in $spec.arrow.notices.PSObject.Properties) { Copy-Item (Join-Path $root ('apache-arrow-17.0.0/' + $entry.Name)) $arrowNotice }
    foreach($port in $spec.registry.ports) {
        $notice = Join-Path $vcpkg ('installed/x64-windows/share/'+$port.name+'/copyright')
        if (Test-Path -LiteralPath $notice -PathType Leaf) {
            $dest = Join-Path $stageNotices $port.name
            New-Item -ItemType Directory $dest -Force | Out-Null
            Copy-Item -LiteralPath $notice -Destination $dest
            $observed.noticeCopies++
            $observed.noticeSources += [pscustomobject]@{port=$port.name;sha256=(Hash-Sha256 $notice)}
        } else { $observed.noticesNotFound += $port.name }
    }
    # Scratch only, preserves original licenses and exact dependency evidence; formal
    # redistribution decision and full notices/limitations remain deliberately uncounted.
    $observed.sqlCount=$sqlFiles.Count
    $package=Join-Path $root 'parquet_fdw-0.2.1-pg17-windows-x64-candidate.zip'
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $package
    $observed.scratchZipSha256=Hash-Sha256 $package
    $observed.scratchZipBytes=(Get-Item $package).Length
    $phase='pg-stop'
    Invoke-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop'
    $started=$false
    $observed.status='pass'
    $phase='complete'
} catch {
    $observed.status='fail'
    $observed.errorType=$_.Exception.GetType().FullName
    Write-Error -ErrorRecord $_ -ErrorAction Continue
} finally {
    if ($started) {
        try { Invoke-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop-cleanup'; $started=$false }
        catch { $observed.status='fail'; Write-Error -ErrorRecord $_ -ErrorAction Continue }
    }
    if ($ownsRoot -and !$started -and (Test-Path -LiteralPath $root)) {
        try { Remove-Item -LiteralPath $root -Recurse -Force } catch { $observed.status='fail'; Write-Error -ErrorRecord $_ -ErrorAction Continue }
    }
    $cleanup = $ownsRoot -and !$started -and !(Test-Path -LiteralPath $root)
    if (!$cleanup) { $observed.status='fail' }
    $observed.phase=$phase
    $observed.scratchCleanup=$cleanup
    $observed | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $receipt -Encoding utf8NoBOM
}
if ($observed.status -cne 'pass') { throw "parquet_fdw candidate probe failed at $phase" }
