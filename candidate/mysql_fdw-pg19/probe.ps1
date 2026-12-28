[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('19')][string]$PgMajor,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference='Stop'
$runnerTemp=$env:RUNNER_TEMP
if(-not $runnerTemp){throw 'RUNNER_TEMP missing'}
$root=Join-Path $runnerTemp ('mysql-fdw-pg19-'+[Guid]::NewGuid().ToString('N'))
$receiptPath=Join-Path $runnerTemp 'mysql-fdw-pg19-receipt.json'
$receipt=[ordered]@{
    status='fail';phase='preflight';pgMajor=19;candidateCommit=$null;sourceCommit=$null;sourceLicenseBlob=$null
    mariaDbCommit=$null;mariaDbLicenseBlob=$null;sdkSha256=$null;sdkBytes=$null;postgres=$null
    dllSha256=$null;mariaDbDllSha256=$null;schannelDynamic=$false;load=$false;createExtension=$false;extensionVersion=$null
    zipSha256=$null;zipBytes=$null;zipEntries=0;cleanup=$false;originalUpload=$false;formalRedistribution=$false
    candidateOnly=$true;liveMySqlConnectionTested=$false
}
$problem=$null;$owned=$false
try {
    New-Item -ItemType Directory -Path $root|Out-Null;$owned=$true
    $env:MYSQL_SCRATCH=$root
    $head=(& git rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $head -cne $ExpectedCommit -or $head -cne $env:GITHUB_SHA){throw 'Candidate commit mismatch'}
    $receipt.candidateCommit=$head
    git merge-base --is-ancestor c2aa081037f58669bbc5cac9928017915591c541 $head
    if($LASTEXITCODE -ne 0){throw 'PG15-success baseline not an ancestor'}
    git diff --quiet c2aa081037f58669bbc5cac9928017915591c541 $head -- candidate/mysql_fdw-win32 candidate/mysql_fdw-pg18 candidate/mysql_fdw-pg16 candidate/mysql_fdw-pg15
    if($LASTEXITCODE -ne 0){throw 'PG15-success source patch or candidate baseline changed'}
    $receipt.phase='sdk-download'
$ErrorActionPreference = 'Stop'
$file = 'postgresql-19.0-1-windows-x64-binaries.zip'
$sha  = 'bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff'
Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$file" -OutFile "$env:MYSQL_SCRATCH\$file" -TimeoutSec 300
$got = (Get-FileHash -LiteralPath "$env:MYSQL_SCRATCH\$file" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "EDB_ZIP_SHA256 $got"
if ($got -cne $sha) { throw "EDB ZIP SHA-256 mismatch: $got" }
Expand-Archive -LiteralPath "$env:MYSQL_SCRATCH\$file" -DestinationPath "$env:MYSQL_SCRATCH\edb"
$pg = "$env:MYSQL_SCRATCH\edb\pgsql"
$pgVersion=(& "$pg\bin\pg_config.exe" --version).Trim()
if($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 19.0'){throw "Unexpected PG SDK: $pgVersion"}
$receipt.postgres=$pgVersion
$receipt.sdkSha256=$got
$receipt.sdkBytes=(Get-Item -LiteralPath "$env:MYSQL_SCRATCH\$file").Length
Write-Host '--- pg lib import libraries ---'
Get-ChildItem "$pg\lib" -Filter *.lib | Select-Object -ExpandProperty Name | Out-Host
Write-Host '--- pg bin dlls (ssl/crypto/iconv/intl) ---'
Get-ChildItem "$pg\bin" -Filter *.dll | Where-Object { $_.Name -match 'ssl|crypto|iconv|intl' } | Select-Object -ExpandProperty Name | Out-Host
Write-Host "OPENSSL_HEADER $(Test-Path "$pg\include\openssl\ssl.h")"
Write-Host "ICONV_HEADER $(Test-Path "$pg\include\iconv.h")"

    $receipt.phase='sources'
    $ErrorActionPreference='Stop'
function Get-PinnedSource([string]$Url,[string]$Path,[string]$Commit){
    git -c core.autocrlf=false -c core.eol=lf clone --no-checkout --quiet $Url $Path
    if($LASTEXITCODE -ne 0){throw "Clone failed: $Url"}
    git -C $Path config core.autocrlf false
    if($LASTEXITCODE -ne 0){throw 'Config failed'}
    # MariaDB .gitattributes: '* text=auto'. Pin LF before checkout on Windows
    # so worktree COPYING.LIB matches the exact committed license blob.
    git -C $Path config core.eol lf
    if($LASTEXITCODE -ne 0){throw 'EOL config failed'}
    git -C $Path checkout --detach --quiet $Commit
    if($LASTEXITCODE -ne 0){throw "Checkout failed: $Url"}
    $fixed=(& git -C $Path rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $fixed -cne $Commit){throw "Source pin mismatch: $Url"}
}
$up="$env:MYSQL_SCRATCH\upstream"
Get-PinnedSource 'https://github.com/EnterpriseDB/mysql_fdw.git' $up 'de822edd6c1229677d9a9174d2d3b10082d59d24'
$receipt.sourceCommit='de822edd6c1229677d9a9174d2d3b10082d59d24'
$lic=(& git -C $up hash-object --no-filters LICENSE).Trim()
if($LASTEXITCODE -ne 0 -or $lic -cne 'a6b6da451d1fdc3d20ea3debcde25b86cf39da51'){throw 'Extension license blob mismatch'}
$receipt.sourceLicenseBlob=$lic
Get-PinnedSource 'https://github.com/mariadb-corporation/mariadb-connector-c.git' "$env:MYSQL_SCRATCH\mariadb-connector-c" '660ebb9518d6aad20d2aa09386909880a3d6ae06'
$receipt.mariaDbCommit='660ebb9518d6aad20d2aa09386909880a3d6ae06'
$lic=(& git -C "$env:MYSQL_SCRATCH\mariadb-connector-c" hash-object --no-filters COPYING.LIB).Trim()
if($LASTEXITCODE -ne 0 -or $lic -cne '4362b49151d7b34ef83b3067a8f9c9f877d72a0e'){throw 'MariaDB license blob mismatch'}
$receipt.mariaDbLicenseBlob=$lic
    $receipt.phase='mariadb-build'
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
# MariaDB Connector/C 3.4.12, LGPL-2.1, Schannel TLS, dynamic DLL.
# (MySQL Connector/C GPL-2.0 is intentionally not used.)
cmake -S "$env:MYSQL_SCRATCH\mariadb-connector-c" -B "$env:MYSQL_SCRATCH\mariadb-build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$env:MYSQL_SCRATCH\dep-mariadb" -DWITH_SSL=SCHANNEL -DWITH_CURL=OFF -DWITH_UNIT_TESTS=OFF -DWITH_MSI=OFF -DWITH_SIGNCODE=OFF -DWITH_EXTERNAL_ZLIB=OFF -DCLIENT_PLUGIN_REMOTE_IO=OFF
if ($LASTEXITCODE -ne 0) { throw 'MariaDB Connector/C cmake failed' }
cmake --build "$env:MYSQL_SCRATCH\mariadb-build"
if ($LASTEXITCODE -ne 0) { throw 'MariaDB Connector/C build failed' }
cmake --install "$env:MYSQL_SCRATCH\mariadb-build"
if ($LASTEXITCODE -ne 0) { throw 'MariaDB Connector/C install failed' }
Write-Host 'MARIADB_BUILD_OK'
Get-ChildItem "$env:MYSQL_SCRATCH\dep-mariadb" -Recurse -Include *.dll,*.lib,mysql.h | Select-Object FullName,Length | Format-Table | Out-Host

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
$up = "$env:MYSQL_SCRATCH\upstream"
# Restore exact original LF patch bytes regardless of Windows checkout EOL.
$patchSource="$env:GITHUB_WORKSPACE\candidate\mysql_fdw-win32\win32-port.patch"
$patchPath=Join-Path $root 'win32-port-lf.patch'
$patchText=([IO.File]::ReadAllText($patchSource)).Replace("`r`n","`n")
[IO.File]::WriteAllText($patchPath,$patchText,[Text.UTF8Encoding]::new($false))
$patchBlob=(& git -C $up hash-object --no-filters $patchPath).Trim()
if($LASTEXITCODE -ne 0 -or $patchBlob -cne '5bd75d3dc01e6f532de4ad2ea9b902c0fad64940'){throw 'Original win32 patch blob mismatch'}
git -C $up apply --check $patchPath
if($LASTEXITCODE -ne 0){throw 'win32 patch preimage mismatch'}
git -C $up apply $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch apply failed' }
Write-Host 'PATCH_APPLIED'
$mysqlH = (Get-ChildItem "$env:MYSQL_SCRATCH\dep-mariadb" -Recurse -Filter mysql.h | Select-Object -First 1).FullName
$mariaInc = Split-Path $mysqlH -Parent
$depDlls = @(Get-ChildItem "$env:MYSQL_SCRATCH\dep-mariadb" -Recurse -Filter libmariadb.dll | Select-Object -ExpandProperty FullName)
Write-Host "MARIADB_INCLUDE $mariaInc"
$depDlls | ForEach-Object { Write-Host "DEP_DLL $_" }
if ($depDlls.Count -ne 1) { throw 'Expected one libmariadb.dll' }

$pg = "$env:MYSQL_SCRATCH\edb\pgsql"
$up = "$env:MYSQL_SCRATCH\upstream"
$out = "$env:MYSQL_SCRATCH\build"
New-Item -ItemType Directory -Path $out -Force | Out-Null
$srvIncs = @('include/server/port/win32_msvc','include/server/port/win32','include/server','include') |
           ForEach-Object { '/I' + (Join-Path $pg $_) }
$srcs = @('connection.c','option.c','deparse.c','mysql_query.c','mysql_fdw.c','mysql_pushability.c') | ForEach-Object { Join-Path $up $_ }
$extraIncs = @("/I$up", "/I$mariaInc")
$extraDefs = @('/D_MYSQL_LIBNAME="libmariadb.dll"')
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
foreach ($d in @($up)) {
  Get-ChildItem $d -Recurse -Filter *.c | ForEach-Object {
    Select-String -Path $_.FullName -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
      ForEach-Object { $_.Matches | ForEach-Object { $exports += $_.Groups[1].Value; $exports += ('pg_finfo_' + $_.Groups[1].Value) } }
  }
}
$exports = $exports | Sort-Object -Unique
@('LIBRARY mysql_fdw','EXPORTS') + @($exports | ForEach-Object { "  $_" }) |
  Set-Content -LiteralPath "$out\mysql_fdw.def" -Encoding ascii
$linkLibs = @()
& link.exe /nologo /DLL /MACHINE:X64 "/DEF:$out\mysql_fdw.def" "/OUT:$out\mysql_fdw.dll" @objs "$pg\lib\postgres.lib" @linkLibs ws2_32.lib advapi32.lib secur32.lib crypt32.lib
if ($LASTEXITCODE -ne 0) { throw "DLL link failed ($LASTEXITCODE)" }
Write-Host 'EXT_DLL_LINK_OK'

Write-Host '--- dumpbin /dependents ---'
foreach ($f in @("$out\mysql_fdw.dll") + $depDlls) {
  Write-Host "DEPENDENTS $f"
  $deps=(& dumpbin.exe /nologo /dependents $f | Out-String)
  if($LASTEXITCODE -ne 0){throw 'dumpbin dependency inspection failed'}
  Write-Host $deps
  if($deps -match '(?i)libssl[^ \r\n]*\.dll|libcrypto[^ \r\n]*\.dll|libmysql[^ \r\n]*\.dll'){throw 'Unexpected OpenSSL or Oracle MySQL DLL dependency'}
  if($f -eq $depDlls[0]){
    if($deps -notmatch '(?i)secur32\.dll'){throw 'Expected Schannel secur32 DLL dependency absent'}
    $receipt.mariaDbDllSha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  } else {
    $receipt.dllSha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  }
  $h = (Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  Write-Host "SHA256 $f $h size=$((Get-Item $f).Length)"
}

$pg = "$env:MYSQL_SCRATCH\edb\pgsql"
$receipt.schannelDynamic=$true
Copy-Item "$out\mysql_fdw.dll" "$pg\lib\"
$depDlls | Copy-Item -Destination "$pg\lib\"
Copy-Item "$up\mysql_fdw.control" "$pg\share\extension\"
foreach ($f in @('mysql_fdw--1.2.sql','mysql_fdw--1.1.sql','mysql_fdw--1.0.sql','mysql_fdw--1.1--1.2.sql','mysql_fdw--1.0--1.1.sql','mysql_fdw_pushdown.config')) {
  Copy-Item "$up\$f" "$pg\share\extension\"
}
$notice = "$out\THIRD-PARTY-NOTICES.txt"
@(
 'mysql_fdw REL-2_10_0 (EnterpriseDB/mysql_fdw, commit de822edd6c1229677d9a9174d2d3b10082d59d24) - PostgreSQL License',
 'MariaDB Connector/C 3.4.12 (mariadb-corporation/mariadb-connector-c, commit 660ebb9518d6aad20d2aa09386909880a3d6ae06) - LGPL-2.1, dynamic DLL (libmariadb.dll) shipped separately and loaded at runtime; source: https://github.com/mariadb-corporation/mariadb-connector-c/releases/tag/v3.4.12',
 'MySQL Connector/C (GPL-2.0) is not used, not linked, and not redistributed.',
 'TLS: Windows Schannel via WITH_SSL=SCHANNEL; no OpenSSL DLL redistributed.',
 ''
) | Set-Content -LiteralPath $notice -Encoding ascii
Add-Content -LiteralPath $notice -Value '===== mysql_fdw LICENSE ====='
Get-Content "$up\LICENSE" | Add-Content -LiteralPath $notice
foreach ($f in @("$env:MYSQL_SCRATCH\mariadb-connector-c\COPYING.LIB","$env:MYSQL_SCRATCH\mariadb-connector-c\LICENSE.txt","$env:MYSQL_SCRATCH\mariadb-connector-c\COPYING")) {
  if (Test-Path $f) {
    Add-Content -LiteralPath $notice -Value "===== $f ====="
    Get-Content $f | Add-Content -LiteralPath $notice
  } else { Write-Host "NOTICE_SOURCE_MISSING $f" }
}
Write-Host "NOTICES_BYTES $((Get-Item $notice).Length)"
Write-Host 'INSTALL_OK'

    $receipt.phase='smoke'
$ErrorActionPreference = 'Continue'
$pg = "$env:MYSQL_SCRATCH\edb\pgsql"
$data = "$env:MYSQL_SCRATCH\data"
$env:PGCONNECT_TIMEOUT = '10'
Write-Host 'STAGE initdb'
& "$pg\bin\initdb.exe" -D $data -U postgres --auth=trust -E UTF8 | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'initdb failed' }
$conf = @('port = 55443', "listen_addresses = '127.0.0.1'", 'logging_collector = on', "log_directory = 'log'", "log_filename = 'postgresql.log'")
Add-Content -LiteralPath "$data\postgresql.conf" -Value $conf -Encoding ascii
Write-Host 'STAGE pg_ctl start via Start-Process'
$ctl = Start-Process -FilePath "$pg\bin\pg_ctl.exe" -ArgumentList @('-D', $data, '-l', "$env:MYSQL_SCRATCH\pg.log", '-w', '-t', '60', 'start') -NoNewWindow -PassThru -RedirectStandardOutput "$env:MYSQL_SCRATCH\pg-out.log" -RedirectStandardError "$env:MYSQL_SCRATCH\pg-err.log"
if (-not $ctl.WaitForExit(90000)) { Write-Host 'PGCTL_TIMEOUT'; $ctl.Kill() }
Write-Host "PGCTL_EXIT $($ctl.ExitCode)"
Get-Content "$env:MYSQL_SCRATCH\pg-out.log" -ErrorAction SilentlyContinue | Out-Host
Get-Content "$env:MYSQL_SCRATCH\pg-err.log" -ErrorAction SilentlyContinue | Out-Host
$server = Get-Process postgres -ErrorAction SilentlyContinue | Select-Object -First 1
if ($server) { Write-Host "SERVER_PID $($server.Id)" }
$ready = $false
foreach ($i in 1..30) {
  Start-Sleep -Seconds 2
  & "$pg\bin\pg_isready.exe" -h 127.0.0.1 -p 55443 | Out-Host
  if ($LASTEXITCODE -eq 0) { $ready = $true; break }
  if (-not (Get-Process postgres -ErrorAction SilentlyContinue)) { Write-Host 'SERVER_EXITED'; break }
}
if (-not $ready) {
  Get-Content "$env:MYSQL_SCRATCH\pg-out.log" -ErrorAction SilentlyContinue | Out-Host
  Get-Content "$env:MYSQL_SCRATCH\pg-err.log" -ErrorAction SilentlyContinue | Out-Host
  Get-Content "$data\log\postgresql.log" -Tail 60 -ErrorAction SilentlyContinue | Out-Host
  throw 'postgres did not become ready'
}
Write-Host 'SERVER_READY'
try {
  Write-Host 'PSQL_BEGIN select1'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55443 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -t -A -c 'SELECT 1;' | Out-Host
  Write-Host "PSQL_EXIT select1 $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'SELECT 1 failed' }
  Write-Host 'PSQL_OK'
  Write-Host 'PSQL_BEGIN createext'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55443 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -c 'CREATE EXTENSION mysql_fdw;' | Out-Host
  Write-Host "PSQL_EXIT createext $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'CREATE EXTENSION failed' }
  $receipt.createExtension=$true
  Write-Host 'CREATE_EXTENSION_OK'
  Write-Host 'PSQL_BEGIN load'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55443 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -c "LOAD 'mysql_fdw';" | Out-Host
  Write-Host "PSQL_EXIT load $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'LOAD failed' }
  $receipt.load=$true
  Write-Host 'LOAD_OK'
  $version=(& "$pg\bin\psql.exe" -h 127.0.0.1 -p 55443 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -t -A -c "SELECT extname || ' ' || extversion FROM pg_extension WHERE extname = 'mysql_fdw';" | Out-String).Trim()
  if($LASTEXITCODE -ne 0 -or $version -cne 'mysql_fdw 1.2'){throw "Unexpected extension version: $version"}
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
    $pg="$env:MYSQL_SCRATCH\edb\pgsql";$up="$env:MYSQL_SCRATCH\upstream";$out="$env:MYSQL_SCRATCH\build"
    $pkg=Join-Path $root 'package';$zip=Join-Path $root 'mysql-fdw-pg19-candidate.zip'
    New-Item -ItemType Directory -Path "$pkg\lib","$pkg\share\extension","$pkg\licenses" -Force|Out-Null
    Copy-Item "$out\mysql_fdw.dll" "$pkg\lib\"
    Copy-Item $depDlls[0] "$pkg\lib\"
    foreach($f in @('mysql_fdw.control','mysql_fdw--1.2.sql','mysql_fdw--1.1.sql','mysql_fdw--1.0.sql','mysql_fdw--1.1--1.2.sql','mysql_fdw--1.0--1.1.sql','mysql_fdw_pushdown.config')){
        Copy-Item "$pg\share\extension\$f" "$pkg\share\extension\"
    }
    Copy-Item "$up\LICENSE" "$pkg\licenses\mysql_fdw-LICENSE"
    Copy-Item "$env:MYSQL_SCRATCH\mariadb-connector-c\COPYING.LIB" "$pkg\licenses\MariaDB-COPYING.LIB"
    Copy-Item "$out\THIRD-PARTY-NOTICES.txt" "$pkg\"
    $expected=@(Get-ChildItem -LiteralPath $pkg -Recurse -File|ForEach-Object {[IO.Path]::GetRelativePath($pkg,$_.FullName).Replace('\','/')}|Sort-Object)
    if($expected.Count -ne 12){throw 'Scratch package member count mismatch'}
    foreach($m in @('lib/mysql_fdw.dll','lib/libmariadb.dll','share/extension/mysql_fdw.control','share/extension/mysql_fdw--1.2.sql','licenses/mysql_fdw-LICENSE','licenses/MariaDB-COPYING.LIB','THIRD-PARTY-NOTICES.txt')){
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
}catch{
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
    Remove-Item Env:MYSQL_SCRATCH -ErrorAction SilentlyContinue
}
if($receipt.status -cne 'pass'){throw "mysql_fdw PG19 candidate failed: $problem"}
