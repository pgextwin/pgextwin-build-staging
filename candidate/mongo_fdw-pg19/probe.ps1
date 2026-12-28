[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('19')][string]$PgMajor,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference='Stop'
if(-not $env:RUNNER_TEMP){throw 'RUNNER_TEMP missing'}
$root=Join-Path $env:RUNNER_TEMP ('mongo19-'+[Guid]::NewGuid().ToString('N').Substring(0,8))
$receiptPath=Join-Path $env:RUNNER_TEMP 'mongo-fdw-pg19-receipt.json'
$receipt=[ordered]@{
    status='fail';phase='preflight';pgMajor=19;candidateCommit=$null;sourceCommits=[ordered]@{}
    sourceLicenseBlobs=[ordered]@{};sdkSha256=$null;sdkBytes=$null;postgres=$null
    tlsMode=$null;dllSha256=$null;dllHashes=[ordered]@{};dynamicDependencies=$false
    load=$false;createExtension=$false;extensionVersion=$null
    zipSha256=$null;zipBytes=$null;zipEntries=0;cleanup=$false;originalUpload=$false;formalRedistribution=$false
    candidateOnly=$true;liveMongoConnectionTested=$false
}
$problem=$null;$owned=$false
try {
    New-Item -ItemType Directory -Path $root|Out-Null;$owned=$true
    $env:MONGO_SCRATCH=$root
    $head=(& git rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $head -cne $ExpectedCommit -or $head -cne $env:GITHUB_SHA){throw 'Candidate commit mismatch'}
    $receipt.candidateCommit=$head
    & git merge-base --is-ancestor c6255f57646dd13b01b44bdadbe5b0b37707ebaf $head
    if($LASTEXITCODE -ne 0){throw 'PG17-success baseline not an ancestor'}
    & git diff --quiet c6255f57646dd13b01b44bdadbe5b0b37707ebaf $head -- candidate/mongo_fdw-win32
    if($LASTEXITCODE -ne 0){throw 'PG17 source patch or notice baseline changed'}
    & git merge-base --is-ancestor b3e45f12a0e80eb05cf048a776316313a65e3009 $head
    if($LASTEXITCODE -ne 0){throw 'PG18-success baseline not an ancestor'}
    & git diff --quiet b3e45f12a0e80eb05cf048a776316313a65e3009 $head -- candidate/mongo_fdw-pg18
    if($LASTEXITCODE -ne 0){throw 'PG18 success candidate baseline changed'}
    & git merge-base --is-ancestor 164e2e1e3345c2556fc755a03b0b603ec324f58b $head
    if($LASTEXITCODE -ne 0){throw 'PG16-success baseline not an ancestor'}
    & git diff --quiet 164e2e1e3345c2556fc755a03b0b603ec324f58b $head -- candidate/mongo_fdw-pg16
    if($LASTEXITCODE -ne 0){throw 'PG16 success candidate baseline changed'}
    & git merge-base --is-ancestor f177a8907d1b0f2864fb043a4f9fb4434b242eed $head
    if($LASTEXITCODE -ne 0){throw 'PG15-success baseline not an ancestor'}
    & git diff --quiet f177a8907d1b0f2864fb043a4f9fb4434b242eed $head -- candidate/mongo_fdw-pg15
    if($LASTEXITCODE -ne 0){throw 'PG15 success candidate baseline changed'}
    $receipt.phase='sdk-download'
    $file='postgresql-19.0-1-windows-x64-binaries.zip';$sha='bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff'
    Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$file" -OutFile (Join-Path $root $file) -TimeoutSec 300
    $got=(Get-FileHash -LiteralPath (Join-Path $root $file) -Algorithm SHA256).Hash.ToLowerInvariant()
    if($got -cne $sha){throw "EDB ZIP SHA mismatch: $got"}
    Expand-Archive -LiteralPath (Join-Path $root $file) -DestinationPath (Join-Path $root 'edb')
    $pg=Join-Path $root 'edb\pgsql'
    $pgVersion=(& "$pg\bin\pg_config.exe" --version).Trim()
    if($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 19.0'){throw "Unexpected PG SDK: $pgVersion"}
    $receipt.postgres=$pgVersion;$receipt.sdkSha256=$got;$receipt.sdkBytes=(Get-Item (Join-Path $root $file)).Length

    $receipt.phase='sources'
    function Clone-Pinned($url,$directory,$commit) {
        git -c core.autocrlf=false -c core.eol=lf clone --no-checkout --quiet $url $directory
        if($LASTEXITCODE -ne 0){throw "Clone failed: $url"}
        git -C $directory config core.autocrlf false
        if($LASTEXITCODE -ne 0){throw 'autocrlf config failed'}
        git -C $directory config core.eol lf
        if($LASTEXITCODE -ne 0){throw 'EOL config failed'}
        git -C $directory checkout --detach --quiet $commit
        if($LASTEXITCODE -ne 0){throw "Checkout failed: $url"}
        $actual=(& git -C $directory rev-parse HEAD).Trim()
        if($LASTEXITCODE -ne 0 -or $actual -cne $commit){throw "Source commit mismatch: $url"}
        $receipt.sourceCommits[$url]=$actual
    }
    function Check-License($directory,$rel,$expected) {
        $actual=(& git -C $directory hash-object --no-filters $rel).Trim()
        if($LASTEXITCODE -ne 0 -or $actual -cne $expected){throw "License blob mismatch: $directory/$rel"}
        $receipt.sourceLicenseBlobs[([IO.Path]::GetFileName($directory)+'/'+$rel)]=$actual
    }
    Clone-Pinned 'https://github.com/EnterpriseDB/mongo_fdw.git' (Join-Path $root 'upstream') '9f7a925acb72f7b2f4128316eb82006671b8b31a'
    Clone-Pinned 'https://github.com/mongodb/mongo-c-driver.git' (Join-Path $root 'mongo-c-driver') 'd3180598cb2a1078a077fde4d15383c44f710256'
    Clone-Pinned 'https://github.com/json-c/json-c.git' (Join-Path $root 'json-c') '41a55cfcedb54d9c1874f2f0eb07b504091d7e37'
    Check-License (Join-Path $root 'upstream') 'LICENSE' '6600f1c98d995efe077a253b2314cf26e633f32e'
    Check-License (Join-Path $root 'mongo-c-driver') 'COPYING' 'f433b1a53f5b830a205fd2df78e2b34974656c7b'
    Check-License (Join-Path $root 'mongo-c-driver') 'THIRD_PARTY_NOTICES' 'dbab9f4dc0ef32d3fabae6d48b5b3404797d7d25'
    Check-License (Join-Path $root 'json-c') 'COPYING' '740d1258d42539203c6749da1c893cf6a46fd94f'

    $receipt.phase='dependencies'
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
# json-c 0.18-20240915 (version pinned by upstream mongo_fdw INSTALL.md), shared DLL
cmake -S "$env:MONGO_SCRATCH\json-c" -B "$env:MONGO_SCRATCH\json-c-build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$env:MONGO_SCRATCH\dep-jsonc" -DBUILD_SHARED_LIBS=ON -DBUILD_STATIC_LIBS=OFF -DBUILD_TESTING=OFF -DDISABLE_EXTRA_LIBS=ON
if ($LASTEXITCODE -ne 0) { throw 'json-c cmake failed' }
cmake --build "$env:MONGO_SCRATCH\json-c-build"
if ($LASTEXITCODE -ne 0) { throw 'json-c build failed' }
cmake --install "$env:MONGO_SCRATCH\json-c-build"
if ($LASTEXITCODE -ne 0) { throw 'json-c install failed' }
Write-Host 'JSONC_BUILD_OK'
# Mongo C Driver 1.30.2 (version pinned by upstream mongo_fdw INSTALL.md)
# TLS: Windows Schannel (ENABLE_SSL=WINDOWS), no OpenSSL dependency.
cmake -S "$env:MONGO_SCRATCH\mongo-c-driver" -B "$env:MONGO_SCRATCH\mongoc-build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$env:MONGO_SCRATCH\dep-mongoc" -DENABLE_AUTOMATIC_INIT_AND_CLEANUP=OFF -DENABLE_SSL=WINDOWS -DENABLE_SASL=OFF -DENABLE_SNAPPY=OFF -DENABLE_ZLIB=OFF -DENABLE_ZSTD=OFF -DENABLE_TESTS=OFF -DENABLE_EXAMPLES=OFF -DENABLE_STATIC=OFF
if ($LASTEXITCODE -ne 0) { throw 'mongo-c-driver cmake failed' }
cmake --build "$env:MONGO_SCRATCH\mongoc-build"
if ($LASTEXITCODE -ne 0) { throw 'mongo-c-driver build failed' }
cmake --install "$env:MONGO_SCRATCH\mongoc-build"
if ($LASTEXITCODE -ne 0) { throw 'mongo-c-driver install failed' }
Write-Host 'MONGOC_BUILD_OK'
Get-ChildItem "$env:MONGO_SCRATCH\dep-mongoc","$env:MONGO_SCRATCH\dep-jsonc" -Recurse -Include *.dll,*.lib | Select-Object FullName,Length | Format-Table | Out-Host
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
$up = "$env:MONGO_SCRATCH\upstream"
# Source checkout is LF; restore original LF patch bytes from Windows checkout.
$patchSource="$env:GITHUB_WORKSPACE\candidate\mongo_fdw-win32\win32-port.patch"
$patchPath=Join-Path $root 'win32-port-lf.patch'
$patchText=([IO.File]::ReadAllText($patchSource)).Replace("`r`n","`n")
[IO.File]::WriteAllText($patchPath,$patchText,[Text.UTF8Encoding]::new($false))
$patchBlob=(& git -C $up hash-object --no-filters $patchPath).Trim()
if($LASTEXITCODE -ne 0 -or $patchBlob -cne 'e776510ab3f0d5857c4f4fae94dd3a936feb20b8'){throw 'Original win32 patch blob mismatch'}
git -C $up apply --check $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch apply --check failed' }
git -C $up apply $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch apply failed' }
Write-Host 'PATCH_APPLIED'
$mongocLib = (Get-ChildItem "$env:MONGO_SCRATCH\dep-mongoc" -Recurse -Filter mongoc-1.0.lib | Select-Object -First 1).FullName
$bsonLib = (Get-ChildItem "$env:MONGO_SCRATCH\dep-mongoc" -Recurse -Filter bson-1.0.lib | Select-Object -First 1).FullName
$jsoncLib = (Get-ChildItem "$env:MONGO_SCRATCH\dep-jsonc" -Recurse -Filter json-c.lib | Select-Object -First 1).FullName
$depDlls = @(Get-ChildItem "$env:MONGO_SCRATCH\dep-mongoc","$env:MONGO_SCRATCH\dep-jsonc" -Recurse -Filter *.dll | Where-Object { $_.Name -notmatch '^(msvcp|vcruntime|concrt)' } | Select-Object -ExpandProperty FullName)
if(!$mongocLib -or !$bsonLib -or !$jsoncLib){throw 'Pinned dynamic import libraries missing'}
$expectedDeps=@('bson-1.0.dll','json-c.dll','mongoc-1.0.dll')
$actualDeps=@($depDlls | ForEach-Object {[IO.Path]::GetFileName($_)} | Sort-Object)
if($actualDeps.Count -ne 3 -or @(Compare-Object $expectedDeps $actualDeps -CaseSensitive).Count){throw 'Unexpected candidate DLL inventory'}
Write-Host "MONGOC_LIB $mongocLib"
Write-Host "BSON_LIB $bsonLib"
Write-Host "JSONC_LIB $jsoncLib"
$depDlls | ForEach-Object { Write-Host "DEP_DLL $_" }

$pg = "$env:MONGO_SCRATCH\edb\pgsql"
$up = "$env:MONGO_SCRATCH\upstream"
$out = "$env:MONGO_SCRATCH\build"
New-Item -ItemType Directory -Path $out -Force | Out-Null
$srvIncs = @('include/server/port/win32_msvc','include/server/port/win32','include/server','include') |
           ForEach-Object { '/I' + (Join-Path $pg $_) }
$srcs = @('connection.c','option.c','mongo_wrapper.c','mongo_fdw.c','mongo_query.c','deparse.c') | ForEach-Object { Join-Path $up $_ }
$extraIncs = @("/I$up", "/I$env:MONGO_SCRATCH\dep-mongoc\include\libmongoc-1.0", "/I$env:MONGO_SCRATCH\dep-mongoc\include\libbson-1.0", "/I$env:MONGO_SCRATCH\dep-jsonc\include\json-c")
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
foreach ($d in @($up)) {
  Get-ChildItem $d -Recurse -Filter *.c | ForEach-Object {
    Select-String -Path $_.FullName -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
      ForEach-Object { $_.Matches | ForEach-Object { $exports += $_.Groups[1].Value; $exports += ('pg_finfo_' + $_.Groups[1].Value) } }
  }
}
$exports = $exports | Sort-Object -Unique
@('LIBRARY mongo_fdw','EXPORTS') + @($exports | ForEach-Object { "  $_" }) |
  Set-Content -LiteralPath "$out\mongo_fdw.def" -Encoding ascii
$linkLibs = @($mongocLib, $bsonLib, $jsoncLib)
& link.exe /nologo /DLL /MACHINE:X64 "/DEF:$out\mongo_fdw.def" "/OUT:$out\mongo_fdw.dll" @objs "$pg\lib\postgres.lib" @linkLibs ws2_32.lib advapi32.lib secur32.lib crypt32.lib
if ($LASTEXITCODE -ne 0) { throw "DLL link failed ($LASTEXITCODE)" }
Write-Host 'EXT_DLL_LINK_OK'

Write-Host '--- dumpbin /dependents ---'
foreach ($f in @("$out\mongo_fdw.dll") + $depDlls) {
  Write-Host "DEPENDENTS $f"
  $deps=(& dumpbin.exe /nologo /dependents $f | Out-String)
  if($LASTEXITCODE -ne 0){throw "dumpbin failed: $f"}
  Write-Host $deps
  if($deps -match '(?im)^\s*lib(?:ssl|crypto)[^\s]*\.dll\s*$'){throw 'Unexpected OpenSSL DLL dependency in Schannel candidate'}
  $name=[IO.Path]::GetFileName($f)
  if($name -ceq 'mongo_fdw.dll'){
    foreach($dll in $expectedDeps){if($deps -notmatch ('(?im)^\s*'+[regex]::Escape($dll)+'\s*$')){throw "Expected dynamic dependency missing: $dll"}}
    $receipt.dllSha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  } elseif($name -ceq 'mongoc-1.0.dll'){
    foreach($dll in @('bson-1.0.dll','Secur32.dll','CRYPT32.dll')){if($deps -notmatch ('(?im)^\s*'+[regex]::Escape($dll)+'\s*$')){throw "Expected Schannel/bson dependency missing: $dll"}}
  }
  $h = (Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()
  $receipt.dllHashes[$name]=$h
  Write-Host "SHA256 $f $h size=$((Get-Item $f).Length)"
}
$receipt.dynamicDependencies=$true
$receipt.tlsMode='Schannel'

$pg = "$env:MONGO_SCRATCH\edb\pgsql"
Copy-Item "$out\mongo_fdw.dll" "$pg\lib\"
$depDlls | Copy-Item -Destination "$pg\bin\"  # dependency DLLs must be in bin (postgres.exe dir); lib is not in the DLL search path
Copy-Item "$up\mongo_fdw.control" "$pg\share\extension\"
Copy-Item "$up\mongo_fdw--1.1.sql" "$pg\share\extension\"
Copy-Item "$up\mongo_fdw--1.0.sql" "$pg\share\extension\"
Copy-Item "$up\mongo_fdw--1.0--1.1.sql" "$pg\share\extension\"
$notice = "$out\THIRD-PARTY-NOTICES.txt"
@(
 'mongo_fdw REL-5_6_0 (EnterpriseDB/mongo_fdw, commit 9f7a925acb72f7b2f4128316eb82006671b8b31a) - LGPL-3.0',
 'Mongo C Driver 1.30.2 (mongodb/mongo-c-driver, commit d3180598cb2a1078a077fde4d15383c44f710256) - Apache-2.0, dynamic DLLs shipped separately; source: https://github.com/mongodb/mongo-c-driver/releases/tag/1.30.2',
 'json-c 0.18-20240915 (json-c/json-c, commit 41a55cfcedb54d9c1874f2f0eb07b504091d7e37) - MIT, dynamic DLL shipped separately; source: https://github.com/json-c/json-c/releases/tag/json-c-0.18-20240915',
 'TLS: Windows Schannel via ENABLE_SSL=WINDOWS; no OpenSSL DLL redistributed.',
 ''
) | Set-Content -LiteralPath $notice -Encoding ascii
Add-Content -LiteralPath $notice -Value '===== mongo_fdw LICENSE (LGPL-3.0) ====='
Get-Content "$up\LICENSE" | Add-Content -LiteralPath $notice
foreach ($f in @("$env:MONGO_SCRATCH\mongo-c-driver\COPYING","$env:MONGO_SCRATCH\mongo-c-driver\THIRD_PARTY_NOTICES","$env:MONGO_SCRATCH\json-c\COPYING")) {
  if (Test-Path $f) {
    Add-Content -LiteralPath $notice -Value "===== $f ====="
    Get-Content $f | Add-Content -LiteralPath $notice
  } else { throw "NOTICE_SOURCE_MISSING $f" }
}
Write-Host "NOTICES_BYTES $((Get-Item $notice).Length)"
Write-Host 'INSTALL_OK'
    $receipt.phase='smoke'
$ErrorActionPreference = 'Continue'
$pg = "$env:MONGO_SCRATCH\edb\pgsql"
$data = "$env:MONGO_SCRATCH\data"
$env:PGCONNECT_TIMEOUT = '10'
Write-Host 'STAGE initdb'
& "$pg\bin\initdb.exe" -D $data -U postgres --auth=trust -E UTF8 | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'initdb failed' }
$conf = @('port = 55442', "listen_addresses = '127.0.0.1'", 'logging_collector = on', "log_directory = 'log'", "log_filename = 'postgresql.log'")
Add-Content -LiteralPath "$data\postgresql.conf" -Value $conf -Encoding ascii
Write-Host 'STAGE pg_ctl start via Start-Process'
$ctl = Start-Process -FilePath "$pg\bin\pg_ctl.exe" -ArgumentList @('-D', $data, '-l', "$env:MONGO_SCRATCH\pg.log", '-w', '-t', '60', 'start') -NoNewWindow -PassThru -RedirectStandardOutput "$env:MONGO_SCRATCH\pg-out.log" -RedirectStandardError "$env:MONGO_SCRATCH\pg-err.log"
if (-not $ctl.WaitForExit(90000)) { Write-Host 'PGCTL_TIMEOUT'; $ctl.Kill() }
Write-Host "PGCTL_EXIT $($ctl.ExitCode)"
Get-Content "$env:MONGO_SCRATCH\pg-out.log" -ErrorAction SilentlyContinue | Out-Host
Get-Content "$env:MONGO_SCRATCH\pg-err.log" -ErrorAction SilentlyContinue | Out-Host
$server = Get-Process postgres -ErrorAction SilentlyContinue | Select-Object -First 1
if ($server) { Write-Host "SERVER_PID $($server.Id)" }
$ready = $false
foreach ($i in 1..30) {
  Start-Sleep -Seconds 2
  & "$pg\bin\pg_isready.exe" -h 127.0.0.1 -p 55442 | Out-Host
  if ($LASTEXITCODE -eq 0) { $ready = $true; break }
  if (-not (Get-Process postgres -ErrorAction SilentlyContinue)) { Write-Host 'SERVER_EXITED'; break }
}
if (-not $ready) {
  Get-Content "$env:MONGO_SCRATCH\pg-out.log" -ErrorAction SilentlyContinue | Out-Host
  Get-Content "$env:MONGO_SCRATCH\pg-err.log" -ErrorAction SilentlyContinue | Out-Host
  Get-Content "$data\log\postgresql.log" -Tail 60 -ErrorAction SilentlyContinue | Out-Host
  throw 'postgres did not become ready'
}
Write-Host 'SERVER_READY'
try {
  Write-Host 'PSQL_BEGIN select1'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55442 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -t -A -c 'SELECT 1;' | Out-Host
  Write-Host "PSQL_EXIT select1 $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'SELECT 1 failed' }
  Write-Host 'PSQL_OK'
  Write-Host 'PSQL_BEGIN createext'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55442 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -c 'CREATE EXTENSION mongo_fdw;' | Out-Host
  Write-Host "PSQL_EXIT createext $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'CREATE EXTENSION failed' }
  $receipt.createExtension=$true
  Write-Host 'CREATE_EXTENSION_OK'
  Write-Host 'PSQL_BEGIN load'
  & "$pg\bin\psql.exe" -h 127.0.0.1 -p 55442 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -c "LOAD 'mongo_fdw';" | Out-Host
  Write-Host "PSQL_EXIT load $LASTEXITCODE"
  if ($LASTEXITCODE -ne 0) { throw 'LOAD failed' }
  $receipt.load=$true
  Write-Host 'LOAD_OK'
  $version=(& "$pg\bin\psql.exe" -h 127.0.0.1 -p 55442 -U postgres -d postgres -w -v ON_ERROR_STOP=1 -t -A -c "SELECT extname || ' ' || extversion FROM pg_extension WHERE extname = 'mongo_fdw';" | Out-String).Trim()
  if($LASTEXITCODE -ne 0 -or $version -cne 'mongo_fdw 1.1'){throw "Unexpected extension version: $version"}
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
    $pkg=Join-Path $root 'package';$zip=Join-Path $root 'mongo-fdw-pg19-candidate.zip'
    New-Item -ItemType Directory -Path "$pkg\lib","$pkg\bin","$pkg\share\extension","$pkg\licenses" -Force|Out-Null
    Copy-Item "$out\mongo_fdw.dll" "$pkg\lib\"
    $depDlls | Copy-Item -Destination "$pkg\bin\"
    foreach($f in @('mongo_fdw.control','mongo_fdw--1.1.sql','mongo_fdw--1.0.sql','mongo_fdw--1.0--1.1.sql')){
        Copy-Item (Join-Path $up $f) "$pkg\share\extension\"
    }
    Copy-Item "$up\LICENSE" "$pkg\licenses\mongo_fdw-LICENSE"
    Copy-Item "$root\mongo-c-driver\COPYING" "$pkg\licenses\mongo-c-driver-COPYING"
    Copy-Item "$root\mongo-c-driver\THIRD_PARTY_NOTICES" "$pkg\licenses\mongo-c-driver-THIRD_PARTY_NOTICES"
    Copy-Item "$root\json-c\COPYING" "$pkg\licenses\json-c-COPYING"
    Copy-Item "$out\THIRD-PARTY-NOTICES.txt" "$pkg\"
    $required=@('lib/mongo_fdw.dll','bin/bson-1.0.dll','bin/json-c.dll','bin/mongoc-1.0.dll',
       'share/extension/mongo_fdw.control','share/extension/mongo_fdw--1.1.sql','share/extension/mongo_fdw--1.0.sql','share/extension/mongo_fdw--1.0--1.1.sql',
       'licenses/mongo_fdw-LICENSE','licenses/mongo-c-driver-COPYING','licenses/mongo-c-driver-THIRD_PARTY_NOTICES','licenses/json-c-COPYING','THIRD-PARTY-NOTICES.txt') | Sort-Object
    $expected=@(Get-ChildItem -LiteralPath $pkg -Recurse -File | ForEach-Object { [IO.Path]::GetRelativePath($pkg,$_.FullName).Replace('\','/') } | Sort-Object)
    if($expected.Count -ne $required.Count -or @(Compare-Object $required $expected -CaseSensitive).Count){throw 'Scratch package member inventory mismatch'}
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
    Remove-Item Env:MONGO_SCRATCH -ErrorAction SilentlyContinue
}
if($receipt.status -cne 'pass'){throw "mongo_fdw PG19 candidate failed: $problem"}
