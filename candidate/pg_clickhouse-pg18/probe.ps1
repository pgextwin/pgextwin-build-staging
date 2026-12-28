[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('18')][string]$PgMajor,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference='Stop'
$runnerTemp=$env:RUNNER_TEMP
if(-not $runnerTemp){throw 'RUNNER_TEMP missing'}
$root=Join-Path $runnerTemp ('pg-clickhouse-pg18-'+[Guid]::NewGuid().ToString('N'))
$receiptPath=Join-Path $runnerTemp 'pg-clickhouse-pg18-receipt.json'
$receipt=[ordered]@{
    status='fail';phase='preflight';pgMajor=18;candidateCommit=$null;sourceCommit=$null;sourceLicenseBlob=$null
    vendorCommits=@();lz4Commit=$null;lz4LicenseBlob=$null;zstdCommit=$null;zstdLicenseBlob=$null
    curlSha256=$null;curlCopyingSha256=$null;sdkSha256=$null;sdkBytes=$null;postgres=$null
    dllSha256=$null;staticNoOpenSsl=$false;httpSchannelProfile=$false
    load=$false;createExtension=$false;extensionVersion=$null;versionFunction=$null
    zipSha256=$null;zipBytes=$null;zipEntries=0;cleanup=$false;originalUpload=$false;formalRedistribution=$false
    candidateOnly=$true;liveClickHouseConnectionTested=$false;nativeDriverTlsSupported=$false;nativeTlsFallback=$false
}
$problem=$null;$owned=$false
try {
    New-Item -ItemType Directory -Path $root|Out-Null;$owned=$true
    $env:CLICK_SCRATCH=$root
    $head=(& git rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $head -cne $ExpectedCommit -or $head -cne $env:GITHUB_SHA){throw 'Candidate commit mismatch'}
    $receipt.candidateCommit=$head
    git merge-base --is-ancestor ed17918f44c7dce2e0e4447c40f53e55b65f86b0 $head
    if($LASTEXITCODE -ne 0){throw 'PG17-success baseline not an ancestor'}
    git diff --quiet ed17918f44c7dce2e0e4447c40f53e55b65f86b0 $head -- candidate/pg_clickhouse-win32
    if($LASTEXITCODE -ne 0){throw 'PG17 source patch or notice baseline changed'}
    $receipt.phase='sdk-download'
$ErrorActionPreference = 'Stop'
$file = 'postgresql-18.7-4-windows-x64-binaries.zip'
$sha  = 'c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347'
Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$file" -OutFile "$env:CLICK_SCRATCH\$file" -TimeoutSec 300
$got = (Get-FileHash -LiteralPath "$env:CLICK_SCRATCH\$file" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "EDB_ZIP_SHA256 $got size=$((Get-Item "$env:CLICK_SCRATCH\$file").Length)"
if ($got -cne $sha) { throw "EDB ZIP SHA-256 mismatch: $got" }
Expand-Archive -LiteralPath "$env:CLICK_SCRATCH\$file" -DestinationPath "$env:CLICK_SCRATCH\edb"
$pgVersion=(& "$env:CLICK_SCRATCH\edb\pgsql\bin\pg_config.exe" --version).Trim()
if($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 18.7'){throw "Unexpected PG SDK: $pgVersion"}
$receipt.postgres=$pgVersion
$receipt.sdkSha256=$got
$receipt.sdkBytes=(Get-Item -LiteralPath "$env:CLICK_SCRATCH\$file").Length

    $receipt.phase='sources'
    $ErrorActionPreference='Stop'
function Get-PinnedSource([string]$Url,[string]$Path,[string]$Commit){
    git -c core.autocrlf=false clone --no-checkout --quiet $Url $Path
    if($LASTEXITCODE -ne 0){throw "Clone failed: $Url"}
    git -C $Path config core.autocrlf false
    if($LASTEXITCODE -ne 0){throw 'Config failed'}
    git -C $Path checkout --detach --quiet $Commit
    if($LASTEXITCODE -ne 0){throw "Checkout failed: $Url"}
    $fixed=(& git -C $Path rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $fixed -cne $Commit){throw "Source pin mismatch: $Url"}
}
$up="$env:CLICK_SCRATCH\upstream"
Get-PinnedSource 'https://github.com/ClickHouse/pg_clickhouse.git' $up '36c797a8a07af7656dbaef2c57677072f63ed23c'
$receipt.sourceCommit='36c797a8a07af7656dbaef2c57677072f63ed23c'
git -c core.autocrlf=false -C $up submodule update --init --recursive --quiet
if($LASTEXITCODE -ne 0){throw 'Vendor checkout failed'}
foreach($sub in @(@{path='vendor\pg-clickhouse-c';commit='153d3e6abf483816f1d8ecd2dabff265aed37a2e'},@{path='vendor\pg-clickhouse-c\clickhouse-c';commit='084498e63a8e814d8f8ab9a32b923d7d6c3c7d9f'})){
    $loc=Join-Path $up $sub.path
    git -C $loc config core.autocrlf false
    if($LASTEXITCODE -ne 0){throw 'Vendor config failed'}
    $actual=(& git -C $loc rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $actual -cne $sub.commit){throw 'Vendor pin mismatch'}
    $receipt.vendorCommits+=@($actual)
}
$lic=(& git -C $up hash-object --no-filters LICENSE.md).Trim()
if($LASTEXITCODE -ne 0 -or $lic -cne '3d5fd7245cd5f24be70500fa522638e80c281ccf'){throw 'Extension license blob mismatch'}
$receipt.sourceLicenseBlob=$lic
Get-PinnedSource 'https://github.com/lz4/lz4.git' "$env:CLICK_SCRATCH\lz4" '36f36d0f3e59668936da3d2b3a48e85cd1613062'
$receipt.lz4Commit='36f36d0f3e59668936da3d2b3a48e85cd1613062'
$lic=(& git -C "$env:CLICK_SCRATCH\lz4" hash-object --no-filters lib/LICENSE).Trim()
if($LASTEXITCODE -ne 0 -or $lic -cne '488491695a6b6984aa3a49a8392b192ed2bcac1d'){throw 'LZ4 license blob mismatch'}
$receipt.lz4LicenseBlob=$lic
Get-PinnedSource 'https://github.com/facebook/zstd.git' "$env:CLICK_SCRATCH\zstd" '916e8e70b33317d469a41ee837e47317807815c8'
$receipt.zstdCommit='916e8e70b33317d469a41ee837e47317807815c8'
$lic=(& git -C "$env:CLICK_SCRATCH\zstd" hash-object --no-filters LICENSE).Trim()
if($LASTEXITCODE -ne 0){throw 'Zstd license read failed'}
$receipt.zstdLicenseBlob=$lic
# curl 8.24.0 pinned tarball: same version/SHA as extensions/http/adapter.ps1
Invoke-WebRequest -Uri 'https://github.com/curl/curl/releases/download/curl-8_24_0/curl-8.24.0.tar.gz' -OutFile "$env:CLICK_SCRATCH\curl-8.24.0.tar.gz" -TimeoutSec 300
$got = (Get-FileHash -LiteralPath "$env:CLICK_SCRATCH\curl-8.24.0.tar.gz" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "CURL_TARBALL_SHA256 $got"
if ($got -cne '879678355aba249bff88332d297dae28c606dbd435720faa52d166c2abf15ef4') { throw "curl tarball SHA-256 mismatch: $got" }
tar -xzf "$env:CLICK_SCRATCH\curl-8.24.0.tar.gz" -C $env:CLICK_SCRATCH
if ($LASTEXITCODE -ne 0) { throw 'curl tarball extract failed' }
$lic = (Get-FileHash -LiteralPath "$env:CLICK_SCRATCH\curl-8.24.0\COPYING" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "CURL_COPYING_SHA256 $lic"
if ($lic -cne '82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681') { throw "curl COPYING SHA-256 mismatch: $lic" }

$receipt.curlSha256=$got;$receipt.curlCopyingSha256=$lic
    $receipt.phase='build'
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (-not $vs) { throw 'MSVC toolchain not found' }
Write-Host "VS_PATH $vs"
$envDump = cmd /c "`"$vs\VC\Auxiliary\Build\vcvars64.bat`" >nul 2>&1 && set"
foreach ($line in $envDump) {
  if ($line -match '^([^=]+)=(.*)$') { Set-Item -Path "Env:$($matches[1])" -Value $matches[2] }
}
& cl.exe 2>&1 | Select-Object -First 2 | Out-Host
cmake --version | Select-Object -First 1 | Out-Host

$ErrorActionPreference = 'Continue'
$pg = "$env:CLICK_SCRATCH\edb\pgsql"
$up = "$env:CLICK_SCRATCH\upstream"
$out = "$env:CLICK_SCRATCH\build"
New-Item -ItemType Directory -Path $out -Force | Out-Null

# --- static libcurl + Windows Schannel (http extension policy) ---
$curlPrefix = "$env:CLICK_SCRATCH\curl-install"
$curlArgs = @(
  '-S', "$env:CLICK_SCRATCH\curl-8.24.0",
  '-B', "$env:CLICK_SCRATCH\curl-build",
  '-G', 'Ninja',
  '-DCMAKE_BUILD_TYPE=Release',
  "-DCMAKE_INSTALL_PREFIX=$curlPrefix",
  '-DBUILD_SHARED_LIBS=OFF',
  '-DBUILD_STATIC_LIBS=ON',
  '-DBUILD_CURL_EXE=OFF',
  '-DBUILD_TESTING=OFF',
  '-DBUILD_EXAMPLES=OFF',
  '-DBUILD_LIBCURL_DOCS=OFF',
  '-DBUILD_MISC_DOCS=OFF',
  '-DENABLE_CURL_MANUAL=OFF',
  '-DCURL_STATIC_CRT=OFF',
  '-DCURL_USE_SCHANNEL=ON',
  '-DCURL_USE_OPENSSL=OFF',
  '-DCURL_USE_MBEDTLS=OFF',
  '-DCURL_USE_WOLFSSL=OFF',
  '-DCURL_USE_GNUTLS=OFF',
  '-DCURL_USE_RUSTLS=OFF',
  '-DCURL_USE_GSASL=OFF',
  '-DCURL_USE_GSSAPI=OFF',
  '-DENABLE_ARES=OFF',
  '-DUSE_QUICHE=OFF',
  '-DCURL_DISABLE_HTTPSIG=ON',
  '-DUSE_WIN32_IDN=ON',
  '-DUSE_LIBIDN2=OFF',
  '-DCURL_USE_LIBPSL=OFF',
  '-DCURL_USE_LIBSSH2=OFF',
  '-DCURL_USE_LIBSSH=OFF',
  '-DCURL_ZLIB=OFF',
  '-DCURL_BROTLI=OFF',
  '-DCURL_ZSTD=OFF',
  '-DUSE_NGHTTP2=OFF',
  '-DCURL_DISABLE_LDAP=ON',
  '-DCURL_DISABLE_LDAPS=ON',
  '-DCURL_DISABLE_FTP=ON',
  '-DCURL_DISABLE_TELNET=ON',
  '-DCURL_DISABLE_DICT=ON',
  '-DCURL_DISABLE_FILE=ON',
  '-DCURL_DISABLE_TFTP=ON',
  '-DCURL_DISABLE_IMAP=ON',
  '-DCURL_DISABLE_POP3=ON',
  '-DCURL_DISABLE_SMTP=ON',
  '-DCURL_DISABLE_GOPHER=ON',
  '-DCURL_DISABLE_RTSP=ON',
  '-DCURL_DISABLE_MQTT=ON',
  '-DCURL_DISABLE_SMB=ON',
  '-DCURL_DISABLE_WEBSOCKETS=ON',
  '-DPICKY_COMPILER=OFF'
)
& cmake @curlArgs
if ($LASTEXITCODE -ne 0) { throw 'curl cmake configure failed' }
$cache = Get-Content -LiteralPath "$env:CLICK_SCRATCH\curl-build\CMakeCache.txt" -Raw
foreach ($on in @('BUILD_STATIC_LIBS','CURL_USE_SCHANNEL','USE_WIN32_IDN')) {
  if ($cache -cnotmatch ('(?m)^' + $on + ':BOOL=ON\r?$')) { throw "curl profile expected $on=ON" }
}
foreach ($off in @('BUILD_SHARED_LIBS','CURL_USE_OPENSSL')) {
  if ($cache -cnotmatch ('(?m)^' + $off + ':(?:BOOL|INTERNAL)=OFF\r?$')) { throw "curl profile expected $off=OFF" }
}
$receipt.httpSchannelProfile=$true
Write-Host 'CURL_PROFILE_OK Schannel ON, OpenSSL OFF, static'
cmake --build "$env:CLICK_SCRATCH\curl-build" --parallel
if ($LASTEXITCODE -ne 0) { throw 'curl cmake build failed' }
cmake --install "$env:CLICK_SCRATCH\curl-build"
if ($LASTEXITCODE -ne 0) { throw 'curl cmake install failed' }
$curlLib = Get-ChildItem $curlPrefix -Recurse -Filter 'libcurl*.lib' | Select-Object -First 1
if (-not $curlLib) { throw 'static libcurl not found' }
Write-Host "CURL_LIB $($curlLib.FullName)"

# --- static lz4 / zstd (native driver compression) ---
cmake -S "$env:CLICK_SCRATCH\lz4\build\cmake" -B "$env:CLICK_SCRATCH\lz4-build" -G Ninja `
  -DCMAKE_BUILD_TYPE=Release "-DCMAKE_INSTALL_PREFIX=$env:CLICK_SCRATCH\lz4-install" `
  -DBUILD_SHARED_LIBS=OFF -DBUILD_STATIC_LIBS=ON -DLZ4_BUILD_CLI=OFF -DLZ4_BUILD_LEGACY_LZ4C=OFF
if ($LASTEXITCODE -ne 0) { throw 'lz4 cmake configure failed' }
cmake --build "$env:CLICK_SCRATCH\lz4-build" --parallel
if ($LASTEXITCODE -ne 0) { throw 'lz4 cmake build failed' }
cmake --install "$env:CLICK_SCRATCH\lz4-build"
if ($LASTEXITCODE -ne 0) { throw 'lz4 cmake install failed' }
$lz4Lib = Get-ChildItem "$env:CLICK_SCRATCH\lz4-install" -Recurse -Filter '*lz4*.lib' | Select-Object -First 1
if (-not $lz4Lib) { throw 'static lz4 not found' }
Write-Host "LZ4_LIB $($lz4Lib.FullName)"

cmake -S "$env:CLICK_SCRATCH\zstd\build\cmake" -B "$env:CLICK_SCRATCH\zstd-build" -G Ninja `
  -DCMAKE_BUILD_TYPE=Release "-DCMAKE_INSTALL_PREFIX=$env:CLICK_SCRATCH\zstd-install" `
  -DZSTD_BUILD_SHARED=OFF -DZSTD_BUILD_STATIC=ON -DZSTD_BUILD_PROGRAMS=OFF -DZSTD_BUILD_TESTS=OFF -DZSTD_BUILD_CONTRIB=OFF
if ($LASTEXITCODE -ne 0) { throw 'zstd cmake configure failed' }
cmake --build "$env:CLICK_SCRATCH\zstd-build" --parallel
if ($LASTEXITCODE -ne 0) { throw 'zstd cmake build failed' }
cmake --install "$env:CLICK_SCRATCH\zstd-build"
if ($LASTEXITCODE -ne 0) { throw 'zstd cmake install failed' }
$zstdLib = Get-ChildItem "$env:CLICK_SCRATCH\zstd-install" -Recurse -Filter '*zstd*.lib' | Select-Object -First 1
if (-not $zstdLib) { throw 'static zstd not found' }
Write-Host "ZSTD_LIB $($zstdLib.FullName)"

# --- pg_clickhouse ---
# Transport only: restore original LF patch independently of Windows checkout CRLF.
$patchSource="$env:GITHUB_WORKSPACE\candidate\pg_clickhouse-win32\win32-port.patch"
$patchPath=Join-Path $root 'win32-port-lf.patch'
$patchText=([IO.File]::ReadAllText($patchSource)).Replace("`r`n","`n")
[IO.File]::WriteAllText($patchPath,$patchText,[Text.UTF8Encoding]::new($false))
$patchBlob=(& git -C $up hash-object --no-filters $patchPath).Trim()
if($LASTEXITCODE -ne 0 -or $patchBlob -cne '53ce3a09290dac7ea2a10d9a8f19d571a827d31e'){throw 'Original win32 patch blob mismatch'}
git -C $up apply --check $patchPath
if($LASTEXITCODE -ne 0){throw 'win32 patch preimage mismatch'}
git -C $up apply $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch apply failed' }
Write-Host 'PATCH_OK'
(Get-Content "$up\src\include\version.h.in" -Raw) -replace '__VERSION__','0.11.1' |
  Set-Content -LiteralPath "$up\src\include\version.h" -Encoding ascii

$forced = "$out\pgch-forced.h"
@('#define PGCH_MSG_PREFIX "pg_clickhouse: "', '#define CHC_ERR_MSG_LEN 4096') |
  Set-Content -LiteralPath $forced -Encoding ascii
$incs = @('include/server/port/win32_msvc','include/server/port/win32','include/server','include') |
        ForEach-Object { '/I' + (Join-Path $pg $_) }
$incs += "/I$up\src\include"
$incs += "/I$up\vendor\pg-clickhouse-c\clickhouse-c"
$incs += "/I$up\vendor\pg-clickhouse-c"
$incs += "/I$curlPrefix\include"
$incs += "/I$env:CLICK_SCRATCH\lz4\lib"
$incs += "/I$env:CLICK_SCRATCH\zstd\lib"
$srcs = @(Get-ChildItem "$up\src" -Filter *.c | Select-Object -ExpandProperty FullName)
$srcs += @(Get-ChildItem "$up\src\binary" -Filter *.c | Select-Object -ExpandProperty FullName)
Write-Host "SOURCES $($srcs.Count)"
$objs = @(); $failed = @()
foreach ($s in $srcs) {
  $obj = Join-Path $out ((Split-Path -Leaf (Split-Path -Parent $s)) + '_' + [IO.Path]::GetFileNameWithoutExtension($s) + '.obj')
  $text = & cl.exe /nologo /O2 /MD /TC /std:c17 /W1 /utf-8 /DWIN32 /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS /DCURL_STATICLIB "/FI$forced" @incs /c $s "/Fo$obj" 2>&1 | Out-String
  if ($LASTEXITCODE -ne 0) {
    Write-Host "COMPILE_FAIL $s"
    Write-Host $text
    $failed += [IO.Path]::GetFileName($s)
  } else { $objs += $obj }
}
Write-Host "FAILED_COUNT $($failed.Count) $($failed -join ',')"
if ($failed.Count -gt 0) { throw "compile failures: $($failed -join ', ')" }
Write-Host 'COMPILE_OK'

$exports = @('Pg_magic_func','_PG_init')
Get-ChildItem "$up\src" -Recurse -Filter *.c | ForEach-Object {
  Select-String -Path $_.FullName -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
    ForEach-Object { $_.Matches | ForEach-Object { $exports += $_.Groups[1].Value; $exports += ('pg_finfo_' + $_.Groups[1].Value) } }
}
$exports = $exports | Sort-Object -Unique
Write-Host "EXPORTS $($exports -join ',')"
@('LIBRARY pg_clickhouse','EXPORTS') + @($exports | ForEach-Object { "  $_" }) |
  Set-Content -LiteralPath "$out\pg_clickhouse.def" -Encoding ascii
& link.exe /nologo /DLL /MACHINE:X64 "/DEF:$out\pg_clickhouse.def" "/OUT:$out\pg_clickhouse.dll" @objs "$pg\lib\postgres.lib" $curlLib.FullName $lz4Lib.FullName $zstdLib.FullName ws2_32.lib advapi32.lib crypt32.lib normaliz.lib bcrypt.lib secur32.lib iphlpapi.lib user32.lib rpcrt4.lib
if ($LASTEXITCODE -ne 0) { throw "DLL link failed ($LASTEXITCODE)" }
Write-Host 'DLL_LINK_OK'

Write-Host '--- dumpbin /dependents ---'
$depText = & dumpbin.exe /nologo /dependents "$out\pg_clickhouse.dll" | Out-String
if($LASTEXITCODE -ne 0){throw 'dumpbin dependency inspection failed'}
Write-Host $depText
if ($depText -match '(?i)libssl|libcrypto|openssl|libcurl|lz4|zstd') { throw 'unexpected OpenSSL/curl/lz4/zstd DLL dependency' }
$receipt.staticNoOpenSsl=$true
Write-Host 'DEPENDENTS_OK no OpenSSL, static curl/lz4/zstd'
$h = (Get-FileHash -LiteralPath "$out\pg_clickhouse.dll" -Algorithm SHA256).Hash.ToLowerInvariant()
$receipt.dllSha256=$h
Write-Host "SHA256 pg_clickhouse.dll $h size=$((Get-Item "$out\pg_clickhouse.dll").Length)"

Copy-Item "$out\pg_clickhouse.dll" "$pg\lib\"
Copy-Item "$up\pg_clickhouse.control" "$pg\share\extension\"
(Get-Content "$up\sql\pg_clickhouse.sql" -Raw) -replace 'MODULE_PATHNAME','pg_clickhouse' |
  Set-Content -LiteralPath "$pg\share\extension\pg_clickhouse--0.11.sql" -Encoding ascii
Get-ChildItem "$up\sql\pg_clickhouse--*.sql" | ForEach-Object {
  (Get-Content $_.FullName -Raw) -replace 'MODULE_PATHNAME','pg_clickhouse' |
    Set-Content -LiteralPath (Join-Path "$pg\share\extension" $_.Name) -Encoding ascii
}
# Assemble candidate notices bundle (license texts + source locations)
$notice = "$out\THIRD-PARTY-NOTICES.txt"
@(
  'pg_clickhouse 0.11.1 (ClickHouse/pg_clickhouse, commit 36c797a8a07af7656dbaef2c57677072f63ed23c) - Apache-2.0',
  'pg-clickhouse-c (vendored, commit 153d3e6abf483816f1d8ecd2dabff265aed37a2e) - Apache-2.0, header-only',
  'clickhouse-c (vendored, commit 084498e63a8e814d8f8ab9a32b923d7d6c3c7d9f) - Apache-2.0, header-only',
  'curl 8.24.0 (curl/curl, tag curl-8_24_0) - curl license, statically linked libcurl with Windows Schannel TLS (no OpenSSL); source: https://github.com/curl/curl/releases/tag/curl-8_24_0',
  'LZ4 1.12.0 (lz4/lz4, commit 36f36d0f3e59668936da3d2b3a48e85cd1613062) - BSD-2-Clause (lib/), statically linked; source: https://github.com/lz4/lz4/releases/tag/v1.12.0',
  'Zstandard 1.6.0 (facebook/zstd, commit 916e8e70b33317d469a41ee837e47317807815c8) - BSD-3-Clause, statically linked; source: https://github.com/facebook/zstd/releases/tag/v1.6.0',
  'OpenSSL: not linked and not redistributed. Native (binary) driver TLS is unsupported in this Windows build; HTTP driver TLS uses Windows Schannel via libcurl.',
  ''
) | Set-Content -LiteralPath $notice -Encoding ascii
Add-Content -LiteralPath $notice -Value '===== pg_clickhouse LICENSE.md (Apache-2.0) ====='
Get-Content "$up\LICENSE.md" | Add-Content -LiteralPath $notice
Add-Content -LiteralPath $notice -Value '===== pg-clickhouse-c LICENSE (Apache-2.0) ====='
Get-Content "$up\vendor\pg-clickhouse-c\LICENSE" | Add-Content -LiteralPath $notice
Add-Content -LiteralPath $notice -Value '===== clickhouse-c LICENSE (Apache-2.0) ====='
Get-Content "$up\vendor\pg-clickhouse-c\clickhouse-c\LICENSE" | Add-Content -LiteralPath $notice
Add-Content -LiteralPath $notice -Value '===== curl COPYING ====='
Get-Content "$env:CLICK_SCRATCH\curl-8.24.0\COPYING" | Add-Content -LiteralPath $notice
Add-Content -LiteralPath $notice -Value '===== LZ4 lib/LICENSE (BSD-2-Clause) ====='
Get-Content "$env:CLICK_SCRATCH\lz4\lib\LICENSE" | Add-Content -LiteralPath $notice
Add-Content -LiteralPath $notice -Value '===== Zstandard LICENSE (BSD-3-Clause) ====='
Get-Content "$env:CLICK_SCRATCH\zstd\LICENSE" | Add-Content -LiteralPath $notice
Write-Host "NOTICES_BYTES $((Get-Item $notice).Length)"
Get-Content $notice | Select-Object -First 14 | Out-Host
Write-Host 'INSTALL_OK'

    $receipt.phase='smoke'
$ErrorActionPreference = 'Continue'
$pg = "$env:CLICK_SCRATCH\edb\pgsql"
$data = "$env:CLICK_SCRATCH\data"
# Redirect via cmd: piping pg_ctl/initdb to Out-Host hangs because
# the spawned postgres daemon inherits the pipeline handle.
cmd /c "`"$pg\bin\initdb.exe`" -D `"$data`" -U postgres --auth=trust -E UTF8 > `"$env:CLICK_SCRATCH\initdb.log`" 2>&1"
$initCode = $LASTEXITCODE
Get-Content "$env:CLICK_SCRATCH\initdb.log" -ErrorAction SilentlyContinue | Out-Host
if ($initCode -ne 0) { throw 'initdb failed' }
@"
port = 55443
listen_addresses = '127.0.0.1'
logging_collector = on
log_directory = 'log'
log_filename = 'postgresql.log'
"@ | Add-Content -LiteralPath "$data\postgresql.conf" -Encoding ascii
cmd /c "`"$pg\bin\pg_ctl.exe`" -D `"$data`" -l `"$env:CLICK_SCRATCH\pg.log`" -w -t 60 start > `"$env:CLICK_SCRATCH\pgctl-start.log`" 2>&1"
$ctlCode = $LASTEXITCODE
Get-Content "$env:CLICK_SCRATCH\pgctl-start.log" -ErrorAction SilentlyContinue | Out-Host
if ($ctlCode -ne 0) { Get-Content "$env:CLICK_SCRATCH\pg.log" -ErrorAction SilentlyContinue; throw 'pg_ctl start failed' }
Write-Host 'SERVER_STARTED'
$env:PGCONNECT_TIMEOUT = '10'
function Invoke-Psql([string]$label, [string]$sql) {
  Write-Host "PSQL_BEGIN $label"
  $outFile = "$env:CLICK_SCRATCH\psql-$label.out"
  $errFile = "$env:CLICK_SCRATCH\psql-$label.err"
  $psqlArgs = @('-h','127.0.0.1','-p','55443','-U','postgres','-d','postgres','-w','-v','ON_ERROR_STOP=1','-t','-A','-c',('"' + $sql + '"'))
  $proc = Start-Process -FilePath "$pg\bin\psql.exe" -ArgumentList $psqlArgs -NoNewWindow -PassThru -RedirectStandardOutput $outFile -RedirectStandardError $errFile
  if (-not $proc.WaitForExit(60000)) {
    Write-Host "PSQL_TIMEOUT $label"
    try { $proc.Kill() } catch {}
    Get-Content $outFile -ErrorAction SilentlyContinue | Out-Host
    Get-Content $errFile -ErrorAction SilentlyContinue | Out-Host
    throw "psql timeout: $label"
  }
  Get-Content $outFile -ErrorAction SilentlyContinue | Out-Host
  Get-Content $errFile -ErrorAction SilentlyContinue | Out-Host
  Write-Host "PSQL_EXIT $label $($proc.ExitCode)"
  if ($proc.ExitCode -ne 0) { throw "psql failed: $label" }
}
try {
  Invoke-Psql 'select1' "SELECT 1;"
  Write-Host 'CONNECT_OK'
  Invoke-Psql 'load' "LOAD 'pg_clickhouse';"
  $receipt.load=$true
  Write-Host 'LOAD_OK'
  Invoke-Psql 'create' "CREATE EXTENSION pg_clickhouse;"
  $receipt.createExtension=$true
  Write-Host 'CREATE_EXTENSION_OK'
  Invoke-Psql 'extversion' "SELECT extname || ' ' || extversion FROM pg_extension WHERE extname = 'pg_clickhouse';"
  $version=(Get-Content -LiteralPath "$env:CLICK_SCRATCH\psql-extversion.out" -Raw).Trim()
  if($version -cne 'pg_clickhouse 0.11'){throw "Unexpected extension version: $version"}
  $receipt.extensionVersion=$version
  Invoke-Psql 'versionfn' "SELECT pgch_version();"
  $versionFn=(Get-Content -LiteralPath "$env:CLICK_SCRATCH\psql-versionfn.out" -Raw).Trim()
  if($versionFn -cne '0.11.1'){throw "Unexpected version function: $versionFn"}
  $receipt.versionFunction=$versionFn
  Write-Host 'PROBE_OK'
} finally {
  Get-Content "$data\log\postgresql.log" -Tail 40 -ErrorAction SilentlyContinue | Out-Host
  cmd /c "`"$pg\bin\pg_ctl.exe`" -D `"$data`" -m fast -w -t 30 stop > `"$env:CLICK_SCRATCH\pgctl-stop.log`" 2>&1"
  Get-Content "$env:CLICK_SCRATCH\pgctl-stop.log" -ErrorAction SilentlyContinue | Out-Host
}

    $receipt.phase='scratch-package'
    $ErrorActionPreference='Stop'
    $pg="$env:CLICK_SCRATCH\edb\pgsql";$up="$env:CLICK_SCRATCH\upstream";$out="$env:CLICK_SCRATCH\build"
    $pkg=Join-Path $root 'package';$zip=Join-Path $root 'pg-clickhouse-pg18-candidate.zip'
    New-Item -ItemType Directory -Path "$pkg\lib","$pkg\share\extension","$pkg\licenses" -Force|Out-Null
    Copy-Item "$out\pg_clickhouse.dll" "$pkg\lib\"
    Copy-Item "$pg\share\extension\pg_clickhouse.control" "$pkg\share\extension\"
    Get-ChildItem "$pg\share\extension\pg_clickhouse--*.sql"|Copy-Item -Destination "$pkg\share\extension\"
    Copy-Item "$up\LICENSE.md" "$pkg\licenses\pg_clickhouse-LICENSE.md"
    Copy-Item "$up\vendor\pg-clickhouse-c\LICENSE" "$pkg\licenses\pg-clickhouse-c-LICENSE"
    Copy-Item "$up\vendor\pg-clickhouse-c\clickhouse-c\LICENSE" "$pkg\licenses\clickhouse-c-LICENSE"
    Copy-Item "$env:CLICK_SCRATCH\curl-8.24.0\COPYING" "$pkg\licenses\curl-COPYING"
    Copy-Item "$env:CLICK_SCRATCH\lz4\lib\LICENSE" "$pkg\licenses\LZ4-LICENSE"
    Copy-Item "$env:CLICK_SCRATCH\zstd\LICENSE" "$pkg\licenses\Zstandard-LICENSE"
    Copy-Item "$out\THIRD-PARTY-NOTICES.txt" "$pkg\"
    $expected=@(Get-ChildItem -LiteralPath $pkg -Recurse -File | ForEach-Object { [IO.Path]::GetRelativePath($pkg,$_.FullName).Replace('\','/') } | Sort-Object)
    foreach($m in @('lib/pg_clickhouse.dll','share/extension/pg_clickhouse.control','share/extension/pg_clickhouse--0.11.sql','licenses/pg_clickhouse-LICENSE.md','licenses/pg-clickhouse-c-LICENSE','licenses/clickhouse-c-LICENSE','licenses/curl-COPYING','licenses/LZ4-LICENSE','licenses/Zstandard-LICENSE','THIRD-PARTY-NOTICES.txt')){
        if($m -cnotin $expected){throw "Scratch member missing: $m"}
    }
    Compress-Archive -Path "$pkg\*" -DestinationPath $zip -CompressionLevel Optimal
    $archive=[IO.Compression.ZipFile]::OpenRead($zip)
    try{
        $files=@($archive.Entries|Where-Object {$_.Name}|ForEach-Object {$_.FullName.Replace('\','/')}|Sort-Object)
        if($files.Count -ne $expected.Count -or @(Compare-Object $expected $files -CaseSensitive).Count){throw 'Scratch package member inventory mismatch'}
        foreach($member in $archive.Entries|Where-Object {$_.Name}){
            $stream=$member.Open()
            try{
                $actual=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($stream)).ToLowerInvariant()
                $want=(Get-FileHash -LiteralPath (Join-Path $pkg $member.FullName) -Algorithm SHA256).Hash.ToLowerInvariant()
                if($actual -cne $want){throw "Archive member hash mismatch: $($member.FullName)"}
            }finally{$stream.Dispose()}
        }
        $receipt.zipEntries=$files.Count
    }finally{$archive.Dispose()}
    $receipt.zipSha256=(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLowerInvariant()
    $receipt.zipBytes=(Get-Item -LiteralPath $zip).Length
    $receipt.status='pass';$receipt.phase='complete'
}catch {
    $problem=$_.Exception.Message
    Write-Warning "$($receipt.phase): $problem"
}finally{
    $ErrorActionPreference='Stop'
    if($owned){
        $postgresPath=Join-Path $root 'edb\pgsql\bin\postgres.exe'
        Get-Process postgres -ErrorAction SilentlyContinue|Where-Object {$_.Path -eq $postgresPath}|Stop-Process -Force -ErrorAction SilentlyContinue
        for($i=0;$i -lt 3 -and (Test-Path -LiteralPath $root);$i++){
            Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue
            if(Test-Path -LiteralPath $root){Start-Sleep -Seconds 2}
        }
        $receipt.cleanup=-not (Test-Path -LiteralPath $root)
    }
    if(-not $receipt.cleanup){$receipt.status='fail';$receipt.phase='cleanup';$problem='Scratch cleanup failed'}
    if($problem){$receipt['error']=$problem}
    $receipt|ConvertTo-Json -Depth 6|Set-Content -LiteralPath $receiptPath -Encoding utf8NoBOM
    Remove-Item Env:CLICK_SCRATCH -ErrorAction SilentlyContinue
}
if($receipt.status -cne 'pass'){throw "pg_clickhouse PG18 candidate failed: $problem"}
