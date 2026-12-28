[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('19')][string]$PgMajor,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference='Stop'
$runnerTemp=$env:RUNNER_TEMP
if(-not $runnerTemp){throw 'RUNNER_TEMP missing'}
$root=Join-Path $runnerTemp ('tds-fdw-pg19-'+[Guid]::NewGuid().ToString('N'))
$receiptPath=Join-Path $runnerTemp 'tds-fdw-pg19-receipt.json'
$receipt=[ordered]@{
    status='fail';phase='preflight';pgMajor=19;candidateCommit=$null;sourceCommit=$null;sourceLicenseBlob=$null
    freeTdsCommit=$null;freeTdsLicenseBlob=$null;sdkSha256=$null;sdkBytes=$null;postgres=$null;portPatchBlob=$null
    gperfVersion=$null;iconvMode=$null;tlsMode=$null;dllSha256=$null;sybdbSha256=$null;dynamicDependencies=$false
    iconvSdkImportSha256=$null;iconvRuntimeSha256=$null;iconvGeneratedImportSha256=$null;iconvExports=@()
    load=$false;createExtension=$false;extensionVersion=$null
    zipSha256=$null;zipBytes=$null;zipEntries=0;cleanup=$false;originalUpload=$false;formalRedistribution=$false
    candidateOnly=$true;liveTdsConnectionTested=$false
}
$problem=$null;$owned=$false
try {
    New-Item -ItemType Directory -Path $root|Out-Null;$owned=$true
    $env:TDS_SCRATCH=$root
    $head=(& git rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $head -cne $ExpectedCommit -or $head -cne $env:GITHUB_SHA){throw 'Candidate commit mismatch'}
    $receipt.candidateCommit=$head
    & git merge-base --is-ancestor cfd7b3ae8d1fafabbca58b463bbac23c2a09eee7 $head
    if($LASTEXITCODE -ne 0){throw 'PG17-success baseline not an ancestor'}
    & git diff --quiet cfd7b3ae8d1fafabbca58b463bbac23c2a09eee7 $head -- candidate/tds_fdw-win32
    if($LASTEXITCODE -ne 0){throw 'PG17 source patch or notice baseline changed'}
    & git merge-base --is-ancestor 63ce0d731db91e33fb88ed44da34f813583aa4cd $head
    if($LASTEXITCODE -ne 0){throw 'PG18-success baseline not an ancestor'}
    & git diff --quiet 63ce0d731db91e33fb88ed44da34f813583aa4cd $head -- candidate/tds_fdw-pg18
    if($LASTEXITCODE -ne 0){throw 'PG18 success candidate baseline changed'}
    & git merge-base --is-ancestor 1d92b17d36d7cb87628fcd85a2dac4eae68787f6 $head
    if($LASTEXITCODE -ne 0){throw 'PG16-success baseline not an ancestor'}
    & git diff --quiet 1d92b17d36d7cb87628fcd85a2dac4eae68787f6 $head -- candidate/tds_fdw-pg16
    if($LASTEXITCODE -ne 0){throw 'PG16 success candidate baseline changed'}
    & git merge-base --is-ancestor 1988bd9bcd5e07c2f56f6e60827272119580e2de $head
    if($LASTEXITCODE -ne 0){throw 'PG15-success baseline not an ancestor'}
    & git diff --quiet 1988bd9bcd5e07c2f56f6e60827272119580e2de $head -- candidate/tds_fdw-pg15
    if($LASTEXITCODE -ne 0){throw 'PG15 success candidate baseline changed'}
    $receipt.phase='sdk-download'
$ErrorActionPreference = 'Stop'
$file = 'postgresql-19.0-1-windows-x64-binaries.zip'
$sha  = 'bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff'
Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$file" -OutFile "$env:TDS_SCRATCH\$file" -TimeoutSec 300
$got = (Get-FileHash -LiteralPath "$env:TDS_SCRATCH\$file" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "EDB_ZIP_SHA256 $got"
if ($got -cne $sha) { throw "EDB ZIP SHA-256 mismatch: $got" }
Expand-Archive -LiteralPath "$env:TDS_SCRATCH\$file" -DestinationPath "$env:TDS_SCRATCH\edb"
$pg = "$env:TDS_SCRATCH\edb\pgsql"
$pgVersion=(& "$pg\bin\pg_config.exe" --version).Trim()
if($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 19.0'){throw "Unexpected PG SDK: $pgVersion"}
$receipt.postgres=$pgVersion
$receipt.sdkSha256=$got
$receipt.sdkBytes=(Get-Item -LiteralPath "$env:TDS_SCRATCH\$file").Length

Write-Host '--- pg lib import libraries ---'
Get-ChildItem "$pg\lib" -Filter *.lib | Select-Object -ExpandProperty Name | Out-Host
Write-Host '--- pg bin dlls (ssl/crypto/iconv/intl) ---'
Get-ChildItem "$pg\bin" -Filter *.dll | Where-Object { $_.Name -match 'ssl|crypto|iconv|intl' } | Select-Object -ExpandProperty Name | Out-Host
Write-Host "OPENSSL_HEADER $(Test-Path "$pg\include\openssl\ssl.h")"
Write-Host "ICONV_HEADER $(Test-Path "$pg\include\iconv.h")"

    $receipt.phase='sources'
    $ErrorActionPreference='Stop'
    git -c core.autocrlf=false clone --no-checkout --quiet https://github.com/tds-fdw/tds_fdw.git "$env:TDS_SCRATCH\upstream"
    if($LASTEXITCODE -ne 0){throw 'tds_fdw clone failed'}
    git -C "$env:TDS_SCRATCH\upstream" config core.autocrlf false
    if($LASTEXITCODE -ne 0){throw 'tds_fdw config failed'}
    # Upstream * text=auto uses native CRLF unless the checkout EOL is explicit.
    git -C "$env:TDS_SCRATCH\upstream" config core.eol lf
    if($LASTEXITCODE -ne 0){throw 'tds_fdw EOL config failed'}
    git -C "$env:TDS_SCRATCH\upstream" checkout --detach --quiet 15d8d5179a853cc07de67b4ea1366c12d5d1a0c9
    if($LASTEXITCODE -ne 0){throw 'tds_fdw checkout failed'}
    $sourceHead=(& git -C "$env:TDS_SCRATCH\upstream" rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $sourceHead -cne '15d8d5179a853cc07de67b4ea1366c12d5d1a0c9'){throw 'tds_fdw HEAD mismatch'}
    $license=(& git -C "$env:TDS_SCRATCH\upstream" hash-object --no-filters LICENSE).Trim()
    if($LASTEXITCODE -ne 0 -or $license -cne 'b2dd6a78b79526a8aa4f33d99325bbdbc8395c21'){throw 'tds_fdw license blob mismatch'}
    $receipt.sourceCommit=$sourceHead;$receipt.sourceLicenseBlob=$license
    git -c core.autocrlf=false clone --no-checkout --quiet https://github.com/FreeTDS/freetds.git "$env:TDS_SCRATCH\freetds"
    if($LASTEXITCODE -ne 0){throw 'FreeTDS clone failed'}
    git -C "$env:TDS_SCRATCH\freetds" config core.autocrlf false
    if($LASTEXITCODE -ne 0){throw 'FreeTDS config failed'}
    git -C "$env:TDS_SCRATCH\freetds" config core.eol lf
    if($LASTEXITCODE -ne 0){throw 'FreeTDS EOL config failed'}
    git -C "$env:TDS_SCRATCH\freetds" checkout --detach --quiet c66eb9eb569f13a6b5f2785e217cdff5777c9b6b
    if($LASTEXITCODE -ne 0){throw 'FreeTDS checkout failed'}
    $freeTdsHead=(& git -C "$env:TDS_SCRATCH\freetds" rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $freeTdsHead -cne 'c66eb9eb569f13a6b5f2785e217cdff5777c9b6b'){throw 'FreeTDS HEAD mismatch'}
    $freeTdsLicense=(& git -C "$env:TDS_SCRATCH\freetds" hash-object --no-filters COPYING_LIB.txt).Trim()
    if($LASTEXITCODE -ne 0 -or $freeTdsLicense -cne '5bc8fb2c8f757e34a0d8f4644f589d57609e213f'){throw 'FreeTDS license blob mismatch'}
    $receipt.freeTdsCommit=$freeTdsHead;$receipt.freeTdsLicenseBlob=$freeTdsLicense
    $receipt.phase='freetds'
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
$pg = "$env:TDS_SCRATCH\edb\pgsql"
$ft = "$env:TDS_SCRATCH\freetds"
# Preserve the measured PG17 dynamic EDB path; no silent TLS downgrade.
# PG19.0-1 SDK libiconv.lib has the same descriptor-only blob as PG18.7-4.
# Its same-SDK libiconv-2.dll exports the three missing functions; create
# a scratch MSVC import library for these verified exports, not a new DLL.
$edbIconvLib=Join-Path $pg 'lib\libiconv.lib'
$edbIconvDll=Join-Path $pg 'bin\libiconv-2.dll'
if (-not ((Test-Path "$pg\include\iconv.h") -and (Test-Path -LiteralPath $edbIconvLib) -and (Test-Path -LiteralPath $edbIconvDll))){throw 'EDB libiconv dynamic input unavailable'}
$receipt.iconvSdkImportSha256=(Get-FileHash -LiteralPath $edbIconvLib -Algorithm SHA256).Hash.ToLowerInvariant()
$receipt.iconvRuntimeSha256=(Get-FileHash -LiteralPath $edbIconvDll -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "EDB_ICONV_IMPORT_SHA256 $($receipt.iconvSdkImportSha256)"
Write-Host "EDB_ICONV_RUNTIME_SHA256 $($receipt.iconvRuntimeSha256)"
if($receipt.iconvSdkImportSha256 -cne 'f4a08d9044ffe9f31e60dc36ad6df66f1f6ec751a451e2a52c1d0806061cb176' -or $receipt.iconvRuntimeSha256 -cne '08b6412f23a98258080a6143ada0a1b976ef0dd06249d66e2b3b0e045ba7c082'){throw 'EDB iconv member readback mismatch'}
$requiredIconvExports=@('libiconv_open','libiconv','libiconv_close')
$exportsText=(& dumpbin.exe /nologo /exports $edbIconvDll | Out-String)
if($LASTEXITCODE -ne 0){throw 'EDB libiconv DLL export inspection failed'}
foreach($symbol in $requiredIconvExports){
    if($exportsText -notmatch ('(?m)^\s+\d+\s+[0-9A-Fa-f]+\s+[0-9A-Fa-f]+\s+'+[regex]::Escape($symbol)+'\s*$')){throw "EDB libiconv DLL missing exact export: $symbol"}
}
$receipt.iconvExports=$requiredIconvExports
New-Item -ItemType Directory -Path "$ft\iconv\include","$ft\iconv\lib" -Force | Out-Null
Copy-Item "$pg\include\iconv.h" "$ft\iconv\include\"
$ftIconvLib=Join-Path $ft 'iconv\lib\iconv.lib'
$iconvDef=Join-Path $ft 'iconv\lib\iconv.def'
@('LIBRARY libiconv-2.dll','EXPORTS')+@($requiredIconvExports | ForEach-Object {'    '+$_}) |
    Set-Content -LiteralPath $iconvDef -Encoding ascii
& lib.exe /nologo /machine:x64 "/def:$iconvDef" "/out:$ftIconvLib" | Out-Host
if($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $ftIconvLib)){throw 'EDB libiconv import library generation failed'}
$coff=(& dumpbin.exe /nologo /linkermember:1 $ftIconvLib | Out-String)
if($LASTEXITCODE -ne 0){throw 'Generated iconv import library inspection failed'}
foreach($symbol in $requiredIconvExports){
    if($coff -notmatch ('(?m)\s+'+[regex]::Escape($symbol)+'\s*$')){throw "Generated iconv import library missing symbol: $symbol"}
}
$receipt.iconvGeneratedImportSha256=(Get-FileHash -LiteralPath $ftIconvLib -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "GEN_ICONV_IMPORT_SHA256 $($receipt.iconvGeneratedImportSha256)"
$receipt.iconvMode='edb-libiconv-dynamic'
choco install gperf --version=3.1.0 -y --no-progress | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'gperf install failed' }
$gperf=(& gperf --version | Select-Object -First 1)
if($LASTEXITCODE -ne 0 -or $gperf -notmatch '\b3\.1(?:\.0)?\b'){throw "Unexpected gperf version: $gperf"}
$receipt.gperfVersion=$gperf
if (-not ((Test-Path "$pg\include\openssl\ssl.h") -and (Test-Path "$pg\lib\libssl.lib") -and (Test-Path "$pg\lib\libcrypto.lib"))){throw 'EDB OpenSSL dynamic input unavailable'}
$sslArgs=@('-DWITH_OPENSSL=ON',"-DOPENSSL_ROOT_DIR=$pg")
$receipt.tlsMode='edb-openssl-dynamic'
cmake -S $ft -B "$env:TDS_SCRATCH\freetds-build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$env:TDS_SCRATCH\dep-freetds" @sslArgs
if ($LASTEXITCODE -ne 0) { throw 'FreeTDS cmake failed' }
cmake --build "$env:TDS_SCRATCH\freetds-build" --target sybdb
if ($LASTEXITCODE -ne 0) { throw 'FreeTDS sybdb build failed' }
Write-Host 'FREETDS_BUILD_OK'
Get-ChildItem "$env:TDS_SCRATCH\freetds-build" -Recurse -Include sybdb.dll,sybdb.lib | Select-Object FullName,Length | Format-Table | Out-Host

    $receipt.phase='extension-build'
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
$up = "$env:TDS_SCRATCH\upstream"
# The candidate checkout may convert the tracked patch to CRLF; the pinned
# upstream tree uses LF. Restore the exact successful PG17 patch blob in scratch.
$trackedPatch=Join-Path $env:GITHUB_WORKSPACE 'candidate\tds_fdw-win32\win32-port.patch'
$patchPath=Join-Path $root 'win32-port.patch'
$utf8=[Text.UTF8Encoding]::new($false,$true)
$crlf=[string][char]13+[string][char]10
$lf=[string][char]10
$patchText=[IO.File]::ReadAllText($trackedPatch,$utf8).Replace($crlf,$lf)
[IO.File]::WriteAllText($patchPath,$patchText,$utf8)
$patchBlob=(& git hash-object --no-filters $patchPath).Trim()
if($LASTEXITCODE -ne 0 -or $patchBlob -cne '440bb1e733c3303d126df3a3fb4a83a1dd4048bc'){throw 'PG17 successful patch blob mismatch'}
$receipt.portPatchBlob=$patchBlob
foreach($pre in @(
    @{file='include/tds_fdw.h';sha='8078b017fc1e36c13bb4bc62187e7560bc479925'},
    @{file='src/tds_fdw.c';sha='81aac1228217277170618c63fd7bb032fe690567'}
)){
    $actual=(& git -C $up hash-object --no-filters $pre.file).Trim()
    if($LASTEXITCODE -ne 0 -or $actual -cne $pre.sha){throw "Win32 patch preimage blob mismatch: $($pre.file)"}
}
git -C $up apply --check $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch apply --check failed' }
git -C $up apply $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch apply failed' }
Write-Host 'PATCH_APPLIED'
$sybDll = (Get-ChildItem "$env:TDS_SCRATCH\freetds-build" -Recurse -Filter sybdb.dll | Select-Object -First 1).FullName
$sybLib = (Get-ChildItem "$env:TDS_SCRATCH\freetds-build" -Recurse -Filter sybdb.lib | Select-Object -First 1).FullName
Write-Host "SYBDB_DLL $sybDll"
Write-Host "SYBDB_LIB $sybLib"
$script:sybDll = $sybDll

$pg = "$env:TDS_SCRATCH\edb\pgsql"
$up = "$env:TDS_SCRATCH\upstream"
$out = "$env:TDS_SCRATCH\build"
New-Item -ItemType Directory -Path $out -Force | Out-Null
$srvIncs = @('include/server/port/win32_msvc','include/server/port/win32','include/server','include') |
           ForEach-Object { '/I' + (Join-Path $pg $_) }
$srcs = @('src\tds_fdw.c','src\options.c','src\deparse.c') | ForEach-Object { Join-Path $up $_ }
$extraIncs = @("/I$up\include", "/I$env:TDS_SCRATCH\freetds\include", "/I$env:TDS_SCRATCH\freetds-build\include")
$extraDefs = @()
$objs = @()
$failed = @()
foreach ($s in $srcs) {
  $obj = Join-Path $out ([IO.Path]::GetFileNameWithoutExtension($s) + '.obj')
  $text = & cl.exe /nologo /O2 /MD /TC /std:c17 /W1 /DWIN32 /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS @extraDefs @srvIncs @extraIncs /c $s "/Fo$obj" 2>&1 | Out-String
  if ($LASTEXITCODE -ne 0) {
    Write-Host "COMPILE_FAIL $s"
    Write-Host $text
    $failed += $s
  } else { $objs += $obj; Write-Host "COMPILE_OK $([IO.Path]::GetFileName($s))" }
}
if ($failed.Count -gt 0) { throw "compile failures: $($failed -join ', ')" }
$exports = @('Pg_magic_func','_PG_init')
foreach ($d in @("$up\src")) {
  Get-ChildItem $d -Recurse -Filter *.c | ForEach-Object {
    Select-String -Path $_.FullName -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
      ForEach-Object { $_.Matches | ForEach-Object { $exports += $_.Groups[1].Value; $exports += ('pg_finfo_' + $_.Groups[1].Value) } }
  }
}
$exports = $exports | Sort-Object -Unique
@('LIBRARY tds_fdw','EXPORTS') + @($exports | ForEach-Object { "  $_" }) |
  Set-Content -LiteralPath "$out\tds_fdw.def" -Encoding ascii
$linkLibs = @($sybLib)
& link.exe /nologo /DLL /MACHINE:X64 "/DEF:$out\tds_fdw.def" "/OUT:$out\tds_fdw.dll" @objs "$pg\lib\postgres.lib" @linkLibs ws2_32.lib advapi32.lib secur32.lib crypt32.lib
if ($LASTEXITCODE -ne 0) { throw "DLL link failed ($LASTEXITCODE)" }
Write-Host 'EXT_DLL_LINK_OK'

Write-Host '--- dumpbin /dependents ---'
foreach ($f in @("$out\tds_fdw.dll", $sybDll)) {
  Write-Host "DEPENDENTS $f"
  $deps=(& dumpbin.exe /nologo /dependents $f | Out-String)
  if($LASTEXITCODE -ne 0){throw 'dumpbin dependency inspection failed'}
  Write-Host $deps
  if($f -eq $sybDll){
    if($deps -notmatch '(?i)libssl[^ \r\n]*\.dll' -or $deps -notmatch '(?i)libcrypto[^ \r\n]*\.dll'){throw 'Expected EDB OpenSSL dynamic dependencies absent'}
    if($deps -notmatch '(?im)^\s*libiconv-2\.dll\s*$'){throw 'Expected EDB iconv dynamic dependency absent'}
    $receipt.sybdbSha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  } else {
    if($deps -notmatch '(?i)sybdb\.dll'){throw 'Expected sybdb dynamic dependency absent'}
    $receipt.dllSha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  }
  $h = (Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  Write-Host "SHA256 $f $h size=$((Get-Item $f).Length)"
}

$pg = "$env:TDS_SCRATCH\edb\pgsql"
Copy-Item "$out\tds_fdw.dll" "$pg\lib\"
Copy-Item $sybDll "$pg\bin\"  # dependency DLLs must be in bin (postgres.exe dir); lib is not in the DLL search path
Copy-Item "$up\tds_fdw.control" "$pg\share\extension\"
Copy-Item "$up\sql\tds_fdw.sql" "$pg\share\extension\tds_fdw--2.0.6.sql"
Get-ChildItem "$up\tds_fdw--*.sql" | Copy-Item -Destination "$pg\share\extension\"
$receipt.dynamicDependencies=$true
# Assemble candidate notices bundle (license texts + source locations)
$notice = "$out\THIRD-PARTY-NOTICES.txt"
@(
 'tds_fdw 2.0.6 (tds-fdw/tds_fdw, commit 15d8d5179a853cc07de67b4ea1366c12d5d1a0c9) - PostgreSQL License',
 'FreeTDS 1.6.7 (FreeTDS/freetds, commit c66eb9eb569f13a6b5f2785e217cdff5777c9b6b) - LGPL-2.0-or-later, dynamic DLL (sybdb.dll) shipped separately; source: https://github.com/FreeTDS/freetds/releases/tag/v1.6.7',
 'OpenSSL: EDB PostgreSQL-bundled DLLs used dynamically, not redistributed by this package.',
 'iconv: EDB-bundled libiconv used dynamically, not redistributed by this package.',
 ''
) | Set-Content -LiteralPath $notice -Encoding ascii
Add-Content -LiteralPath $notice -Value '===== tds_fdw LICENSE ====='
Get-Content "$up\LICENSE" | Add-Content -LiteralPath $notice
Add-Content -LiteralPath $notice -Value '===== FreeTDS COPYING_LIB.txt (LGPL-2.0) ====='
Get-Content "$env:TDS_SCRATCH\freetds\COPYING_LIB.txt" | Add-Content -LiteralPath $notice
Write-Host "NOTICES_BYTES $((Get-Item $notice).Length)"
Write-Host 'INSTALL_OK'

    $receipt.phase='smoke'
$ErrorActionPreference = 'Continue'
$pg = "$env:TDS_SCRATCH\edb\pgsql"
$data = "$env:TDS_SCRATCH\data"
$env:PGCONNECT_TIMEOUT = '10'
Write-Host 'STAGE initdb'
& "$pg\bin\initdb.exe" -D $data -U postgres --auth=trust -E UTF8 | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'initdb failed' }
$conf = @('port = 55441', "listen_addresses = '127.0.0.1'", 'logging_collector = on', "log_directory = 'log'", "log_filename = 'postgresql.log'")
Add-Content -LiteralPath "$data\postgresql.conf" -Value $conf -Encoding ascii
Write-Host 'STAGE pg_ctl start via Start-Process'
$ctl = Start-Process -FilePath "$pg\bin\pg_ctl.exe" -ArgumentList @('-D', $data, '-l', "$env:TDS_SCRATCH\pg.log", '-w', '-t', '60', 'start') -NoNewWindow -PassThru -RedirectStandardOutput "$env:TDS_SCRATCH\pg-out.log" -RedirectStandardError "$env:TDS_SCRATCH\pg-err.log"
if (-not $ctl.WaitForExit(90000)) { Write-Host 'PGCTL_TIMEOUT'; $ctl.Kill() }
Write-Host "PGCTL_EXIT $($ctl.ExitCode)"
Get-Content "$env:TDS_SCRATCH\pg-out.log" -ErrorAction SilentlyContinue | Out-Host
Get-Content "$env:TDS_SCRATCH\pg-err.log" -ErrorAction SilentlyContinue | Out-Host
$server = Get-Process postgres -ErrorAction SilentlyContinue | Select-Object -First 1
if ($server) { Write-Host "SERVER_PID $($server.Id)" }
$ready = $false
foreach ($i in 1..30) {
  Start-Sleep -Seconds 2
  & "$pg\bin\pg_isready.exe" -h 127.0.0.1 -p 55441 | Out-Host
  if ($LASTEXITCODE -eq 0) { $ready = $true; break }
  if (-not (Get-Process postgres -ErrorAction SilentlyContinue)) { Write-Host 'SERVER_EXITED'; break }
}
if (-not $ready) {
  Get-Content "$env:TDS_SCRATCH\pg-out.log" -ErrorAction SilentlyContinue | Out-Host
  Get-Content "$env:TDS_SCRATCH\pg-err.log" -ErrorAction SilentlyContinue | Out-Host
  Get-Content "$data\log\postgresql.log" -Tail 60 -ErrorAction SilentlyContinue | Out-Host
  throw 'postgres did not become ready'
}
Write-Host 'SERVER_READY'
try {
  Write-Host 'PSQL_BEGIN select1'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55441 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -t -A -c 'SELECT 1;' | Out-Host
  Write-Host "PSQL_EXIT select1 $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'SELECT 1 failed' }
  Write-Host 'PSQL_OK'
  Write-Host 'PSQL_BEGIN createext'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55441 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -c 'CREATE EXTENSION tds_fdw;' | Out-Host
  Write-Host "PSQL_EXIT createext $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'CREATE EXTENSION failed' }
  $receipt.createExtension=$true
  Write-Host 'CREATE_EXTENSION_OK'
  Write-Host 'PSQL_BEGIN load'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55441 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -c "LOAD 'tds_fdw';" | Out-Host
  Write-Host "PSQL_EXIT load $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'LOAD failed' }
  $receipt.load=$true
  Write-Host 'LOAD_OK'
  $version=(& "$pg\bin\psql.exe" -h 127.0.0.1 -p 55441 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -t -A -c "SELECT extname || ' ' || extversion FROM pg_extension WHERE extname = 'tds_fdw';" | Out-String).Trim()
  if($LASTEXITCODE -ne 0 -or $version -cne 'tds_fdw 2.0.6'){throw "Unexpected extension version: $version"}
  $receipt.extensionVersion=$version
  Write-Host $version
  Write-Host 'PROBE_OK'
} finally {
  Get-Content "$data\log\postgresql.log" -Tail 60 -ErrorAction SilentlyContinue | Out-Host
  & "$pg\bin\pg_ctl.exe" -D $data -m fast -w -t 30 stop | Out-Host
  if($LASTEXITCODE -ne 0){throw 'PostgreSQL stop failed'}
}

    $receipt.phase='scratch-package'
    $ErrorActionPreference='Stop'
    $pg="$env:TDS_SCRATCH\edb\pgsql"; $up="$env:TDS_SCRATCH\upstream";$out="$env:TDS_SCRATCH\build"
    $pkg=Join-Path $root 'package';$zip=Join-Path $root 'tds-fdw-pg19-candidate.zip'
    New-Item -ItemType Directory -Path "$pkg\lib","$pkg\bin","$pkg\share\extension","$pkg\licenses" -Force|Out-Null
    Copy-Item "$out\tds_fdw.dll" "$pkg\lib\"
    Copy-Item $sybDll "$pkg\bin\"
    Copy-Item "$up\tds_fdw.control" "$pkg\share\extension\"
    Copy-Item "$up\sql\tds_fdw.sql" "$pkg\share\extension\tds_fdw--2.0.6.sql"
    Get-ChildItem "$up\tds_fdw--*.sql" | Copy-Item -Destination "$pkg\share\extension\"
    Copy-Item "$up\LICENSE" "$pkg\licenses\tds_fdw-LICENSE"
    Copy-Item "$env:TDS_SCRATCH\freetds\COPYING_LIB.txt" "$pkg\licenses\FreeTDS-COPYING_LIB.txt"
    Copy-Item "$out\THIRD-PARTY-NOTICES.txt" "$pkg\"
    $expected=@(Get-ChildItem -LiteralPath $pkg -Recurse -File | ForEach-Object { [IO.Path]::GetRelativePath($pkg,$_.FullName).Replace('\','/') } | Sort-Object)
    foreach($m in @('lib/tds_fdw.dll','bin/sybdb.dll','share/extension/tds_fdw.control','share/extension/tds_fdw--2.0.6.sql','licenses/tds_fdw-LICENSE','licenses/FreeTDS-COPYING_LIB.txt','THIRD-PARTY-NOTICES.txt')){
        if($m -cnotin $expected){throw "Scratch member missing: $m"}
    }
    Compress-Archive -Path "$pkg\*" -DestinationPath $zip -CompressionLevel Optimal
    $archive=[IO.Compression.ZipFile]::OpenRead($zip)
    try{
        $files=@($archive.Entries | Where-Object {$_.Name} | ForEach-Object {$_.FullName.Replace('\','/')} | Sort-Object)
        if($files.Count -ne $expected.Count -or @(Compare-Object $expected $files -CaseSensitive).Count){throw 'Scratch package member inventory mismatch'}
        foreach($member in $archive.Entries | Where-Object {$_.Name}){
            $s=$member.Open()
            try{
                $actual=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($s)).ToLowerInvariant()
                $want=(Get-FileHash -LiteralPath (Join-Path $pkg $member.FullName) -Algorithm SHA256).Hash.ToLowerInvariant()
                if($actual -cne $want){throw "Archive member hash mismatch: $($member.FullName)"}
            }finally{$s.Dispose()}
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
        # Only terminate processes whose executable is inside this scratch prefix.
        Get-Process postgres -ErrorAction SilentlyContinue | Where-Object {$_.Path -eq $postgresPath} | Stop-Process -Force -ErrorAction SilentlyContinue
        for($i=0;$i -lt 3 -and (Test-Path -LiteralPath $root);$i++){
            Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue
            if(Test-Path -LiteralPath $root){Start-Sleep -Seconds 2}
        }
        $receipt.cleanup=-not (Test-Path -LiteralPath $root)
    }
    if(-not $receipt.cleanup){$receipt.status='fail';$receipt.phase='cleanup';$problem='Scratch cleanup failed'}
    if($problem){$receipt['error']=$problem}
    $receipt | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $receiptPath -Encoding utf8NoBOM
    Remove-Item Env:TDS_SCRATCH -ErrorAction SilentlyContinue
}
if($receipt.status -cne 'pass'){throw "tds_fdw PG19 candidate failed: $problem"}
