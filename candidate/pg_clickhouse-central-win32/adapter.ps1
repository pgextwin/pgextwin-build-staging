#Requires -Version 7.0
[CmdletBinding()]
param(
 [Parameter(Mandatory)][string]$PgRoot,
 [Parameter(Mandatory)][string]$UpstreamDir,
 [Parameter(Mandatory)][string]$BuildOutputDir,
 [Parameter(Mandatory)][int]$PostgreSqlMajor
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ($PostgreSqlMajor -ne 18) {throw 'PG18 candidate only'}
$c=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'input.json') -Raw | ConvertFrom-Json
$pg=(Resolve-Path -LiteralPath $PgRoot).Path
$pgVersion=(& (Join-Path $pg 'bin/pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 18.7') {throw 'PG18.7 expected'}
$up=(Resolve-Path -LiteralPath $UpstreamDir).Path
$lz4=(Resolve-Path -LiteralPath (Join-Path $BuildOutputDir 'lz4-source')).Path
$zstd=(Resolve-Path -LiteralPath (Join-Path $BuildOutputDir 'zstd-source')).Path
function N([string]$Exe,[string[]]$Arg) {
 & $Exe @Arg | Out-Host
 if ($LASTEXITCODE -ne 0) {throw "Native command failed ($LASTEXITCODE)"}
}
function Head([string]$Repo,[string]$Pin) {
 $actual=(& git -C $Repo rev-parse HEAD).Trim()
 if ($LASTEXITCODE -ne 0 -or $actual -cne $Pin) {throw 'Source HEAD mismatch'}
}
function Blob([string]$Path,[string]$Expected) {
 $actual=(& git hash-object --no-filters -- $Path).Trim()
 if ($LASTEXITCODE -ne 0 -or $actual -cne $Expected) {throw 'Original source blob mismatch'}
}
Head $up $c.sourceCommit
foreach ($pin in $c.vendorCommits) {Head (Join-Path $up $pin.path) $pin.commit}
Head $lz4 $c.lz4Commit
Head $zstd $c.zstdCommit
Blob (Join-Path $up 'pg_clickhouse.control') $c.controlBlob
foreach ($row in $c.sql) {Blob (Join-Path $up $row.path) $row.blob}
$archive=Join-Path $BuildOutputDir 'curl-8.24.0.tar.gz'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -cne $c.curl.sha256) {throw 'Pinned curl archive mismatch'}
. (Join-Path $PSScriptRoot '../../scripts/msvc-direct-build.ps1')
Initialize-MsvcEnvironment
$work=[IO.Directory]::CreateTempSubdirectory('pg-clickhouse-central-').FullName
$receipt=[ordered]@{staticNoOpenSsl=$false;httpSchannelProfile=$false;dllSha256=$null;nativeDriverTlsSupported=$false;nativeTlsFallback=$false}
try {
 $out=Join-Path $work 'build'
 New-Item -ItemType Directory -Path $out | Out-Null
 N tar @('-xzf',$archive,'-C',$work)
 $curl=Join-Path $work 'curl-8.24.0'
 $roots=@{upstream=$up;curl=$curl;lz4=$lz4;zstd=$zstd}
 foreach ($pin in $c.licenses) {Blob (Join-Path ($roots[$pin.source]) $pin.path) $pin.blob}
 if ((Get-FileHash -LiteralPath (Join-Path $curl 'COPYING') -Algorithm SHA256).Hash.ToLowerInvariant() -cne $c.curl.copyingSha256) {throw 'Pinned curl license mismatch'}
# --- static libcurl + Windows Schannel (http extension policy) ---
$curlPrefix = "$work\curl-install"
$curlArgs = @(
  '-S', "$work\curl-8.24.0",
  '-B', "$work\curl-build",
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
$cache = Get-Content -LiteralPath "$work\curl-build\CMakeCache.txt" -Raw
foreach ($on in @('BUILD_STATIC_LIBS','CURL_USE_SCHANNEL','USE_WIN32_IDN')) {
  if ($cache -cnotmatch ('(?m)^' + $on + ':BOOL=ON\r?$')) { throw "curl profile expected $on=ON" }
}
foreach ($off in @('BUILD_SHARED_LIBS','CURL_USE_OPENSSL')) {
  if ($cache -cnotmatch ('(?m)^' + $off + ':(?:BOOL|INTERNAL)=OFF\r?$')) { throw "curl profile expected $off=OFF" }
}
$receipt.httpSchannelProfile=$true
Write-Host 'CURL_PROFILE_OK Schannel ON, OpenSSL OFF, static'
cmake --build "$work\curl-build" --parallel
if ($LASTEXITCODE -ne 0) { throw 'curl cmake build failed' }
cmake --install "$work\curl-build"
if ($LASTEXITCODE -ne 0) { throw 'curl cmake install failed' }
$curlLib = Get-ChildItem $curlPrefix -Recurse -Filter 'libcurl*.lib' | Select-Object -First 1
if (-not $curlLib) { throw 'static libcurl not found' }
Write-Host "CURL_LIB $($curlLib.FullName)"

# --- static lz4 / zstd (native driver compression) ---
cmake -S "$lz4\build\cmake" -B "$work\lz4-build" -G Ninja `
  -DCMAKE_BUILD_TYPE=Release "-DCMAKE_INSTALL_PREFIX=$work\lz4-install" `
  -DBUILD_SHARED_LIBS=OFF -DBUILD_STATIC_LIBS=ON -DLZ4_BUILD_CLI=OFF -DLZ4_BUILD_LEGACY_LZ4C=OFF
if ($LASTEXITCODE -ne 0) { throw 'lz4 cmake configure failed' }
cmake --build "$work\lz4-build" --parallel
if ($LASTEXITCODE -ne 0) { throw 'lz4 cmake build failed' }
cmake --install "$work\lz4-build"
if ($LASTEXITCODE -ne 0) { throw 'lz4 cmake install failed' }
$lz4Lib = Get-ChildItem "$work\lz4-install" -Recurse -Filter '*lz4*.lib' | Select-Object -First 1
if (-not $lz4Lib) { throw 'static lz4 not found' }
Write-Host "LZ4_LIB $($lz4Lib.FullName)"

cmake -S "$zstd\build\cmake" -B "$work\zstd-build" -G Ninja `
  -DCMAKE_BUILD_TYPE=Release "-DCMAKE_INSTALL_PREFIX=$work\zstd-install" `
  -DZSTD_BUILD_SHARED=OFF -DZSTD_BUILD_STATIC=ON -DZSTD_BUILD_PROGRAMS=OFF -DZSTD_BUILD_TESTS=OFF -DZSTD_BUILD_CONTRIB=OFF
if ($LASTEXITCODE -ne 0) { throw 'zstd cmake configure failed' }
cmake --build "$work\zstd-build" --parallel
if ($LASTEXITCODE -ne 0) { throw 'zstd cmake build failed' }
cmake --install "$work\zstd-build"
if ($LASTEXITCODE -ne 0) { throw 'zstd cmake install failed' }
$zstdLib = Get-ChildItem "$work\zstd-install" -Recurse -Filter '*zstd*.lib' | Select-Object -First 1
if (-not $zstdLib) { throw 'static zstd not found' }
Write-Host "ZSTD_LIB $($zstdLib.FullName)"

# --- pg_clickhouse ---
$patchPath=Join-Path $PSScriptRoot 'win32-port.patch'
Blob $patchPath $c.patch.gitBlob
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
$incs += "/I$lz4\lib"
$incs += "/I$zstd\lib"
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


 Copy-Item -LiteralPath (Join-Path $out 'pg_clickhouse.dll') -Destination $BuildOutputDir
 foreach ($row in $c.sql) {
   if ($row.blob -ceq 'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391') {
     [IO.File]::WriteAllBytes((Join-Path $BuildOutputDir $row.name),[byte[]]@())
     continue
   }
   (Get-Content -LiteralPath (Join-Path $up $row.path) -Raw) -replace 'MODULE_PATHNAME','pg_clickhouse' |
     Set-Content -LiteralPath (Join-Path $BuildOutputDir $row.name) -Encoding ascii
   if (!(Test-Path -LiteralPath (Join-Path $BuildOutputDir $row.name) -PathType Leaf)) {throw 'Generated SQL missing'}
 }
 $lic=Join-Path $BuildOutputDir 'licenses'
 New-Item -ItemType Directory -Path $lic | Out-Null
 foreach ($pin in $c.licenses | Select-Object -Skip 1) {
   Copy-Item -LiteralPath (Join-Path ($roots[$pin.source]) $pin.path) -Destination (Join-Path $lic $pin.name)
 }
 N python @('-B',(Join-Path $PSScriptRoot 'make-notice.py'),'--upstream',$up,'--curl',$curl,'--lz4',$lz4,'--zstd',$zstd,'--output',(Join-Path $lic 'THIRD-PARTY-NOTICES.txt'))
 $receipt | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $BuildOutputDir 'click-build.json') -Encoding utf8NoBOM
} finally {
 Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction Stop
}
