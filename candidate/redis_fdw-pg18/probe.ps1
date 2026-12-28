[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('18')][string]$PgMajor,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference='Stop'
$runnerTemp=$env:RUNNER_TEMP
if(-not $runnerTemp){throw 'RUNNER_TEMP missing'}
$root=Join-Path $runnerTemp ('redis-fdw-pg18-'+[Guid]::NewGuid().ToString('N'))
$receiptPath=Join-Path $runnerTemp 'redis-fdw-pg18-receipt.json'
$receipt=[ordered]@{
    status='fail';phase='preflight';pgMajor=18;candidateCommit=$null;sourceCommit=$null;sourceLicenseBlob=$null
    hiredisCommit=$null;hiredisLicenseBlob=$null;sdkSha256=$null;sdkBytes=$null;postgres=$null
    dllSha256=$null;nonTlsStaticDependencies=$false;load=$false;createExtension=$false;extensionVersion=$null;versionFunctions=$null
    zipSha256=$null;zipBytes=$null;zipEntries=0;cleanup=$false;originalUpload=$false;formalRedistribution=$false
    candidateOnly=$true;liveRedisConnectionTested=$false
}
$problem=$null;$owned=$false
try {
    New-Item -ItemType Directory -Path $root|Out-Null;$owned=$true
    $env:SCRATCH_ROOT=$root
    $head=(& git rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $head -cne $ExpectedCommit -or $head -cne $env:GITHUB_SHA){throw 'Candidate commit mismatch'}
    $receipt.candidateCommit=$head
    & git merge-base --is-ancestor 9b32730c42ae10f055fe3c33d55dd43c70ebd018 $head
    if($LASTEXITCODE -ne 0){throw 'PG17-success baseline not an ancestor'}
    & git diff --quiet 9b32730c42ae10f055fe3c33d55dd43c70ebd018 $head -- candidate/redis_fdw-win32
    if($LASTEXITCODE -ne 0){throw 'PG17 source patch or notice baseline changed'}
    $receipt.phase='sdk-download'
$ErrorActionPreference = 'Stop'
$file = 'postgresql-18.7-4-windows-x64-binaries.zip'
$sha  = 'c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347'
Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$file" -OutFile "$env:SCRATCH_ROOT\$file" -TimeoutSec 300
$got = (Get-FileHash -LiteralPath "$env:SCRATCH_ROOT\$file" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "EDB_ZIP_SHA256 $got size=$((Get-Item "$env:SCRATCH_ROOT\$file").Length)"
if ($got -cne $sha) { throw "EDB ZIP SHA-256 mismatch: $got" }
Expand-Archive -LiteralPath "$env:SCRATCH_ROOT\$file" -DestinationPath "$env:SCRATCH_ROOT\edb"
$pg = "$env:SCRATCH_ROOT\edb\pgsql"
$pgVersion = (& "$pg\bin\pg_config.exe" --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 18.7') { throw "Unexpected PG SDK: $pgVersion" }
$receipt.sdkSha256=$got
$receipt.sdkBytes=(Get-Item -LiteralPath "$env:SCRATCH_ROOT\$file").Length
$receipt.postgres=$pgVersion
    $receipt.phase='sources'
$ErrorActionPreference = 'Stop'
git -c core.autocrlf=false clone --no-checkout --quiet https://github.com/pg-redis-fdw/redis_fdw.git "$env:SCRATCH_ROOT\upstream"
if ($LASTEXITCODE -ne 0) { throw 'redis_fdw clone failed' }
git -C "$env:SCRATCH_ROOT\upstream" config core.autocrlf false
if ($LASTEXITCODE -ne 0) { throw 'redis_fdw config failed' }
git -C "$env:SCRATCH_ROOT\upstream" checkout --detach --quiet 44cb2f1491ca31ad7d331f15516fdde16f5dac04
if ($LASTEXITCODE -ne 0) { throw 'redis_fdw checkout failed' }
$sourceHead = (& git -C "$env:SCRATCH_ROOT\upstream" rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $sourceHead -cne '44cb2f1491ca31ad7d331f15516fdde16f5dac04') { throw 'redis_fdw HEAD mismatch' }
$receipt.sourceCommit=$sourceHead
$license = (& git -C "$env:SCRATCH_ROOT\upstream" hash-object --no-filters License).Trim()
if ($LASTEXITCODE -ne 0 -or $license -cne 'ba8e925f8a94f81a2e7e6eb49861cd006c9543ac') { throw 'redis_fdw License blob mismatch' }
$receipt.sourceLicenseBlob=$license
git -c core.autocrlf=false clone --no-checkout --quiet https://github.com/redis/hiredis.git "$env:SCRATCH_ROOT\hiredis"
if ($LASTEXITCODE -ne 0) { throw 'hiredis clone failed' }
git -C "$env:SCRATCH_ROOT\hiredis" config core.autocrlf false
if ($LASTEXITCODE -ne 0) { throw 'hiredis config failed' }
git -C "$env:SCRATCH_ROOT\hiredis" checkout --detach --quiet 644e39907c7722a992a51e54f892f4d416a910bd
if ($LASTEXITCODE -ne 0) { throw 'hiredis checkout failed' }
$hiredisHead = (& git -C "$env:SCRATCH_ROOT\hiredis" rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $hiredisHead -cne '644e39907c7722a992a51e54f892f4d416a910bd') { throw 'hiredis HEAD mismatch' }
$receipt.hiredisCommit=$hiredisHead
$copying = (& git -C "$env:SCRATCH_ROOT\hiredis" hash-object --no-filters COPYING).Trim()
if ($LASTEXITCODE -ne 0 -or $copying -cne 'a5fc9739551f607c73895576f1e62c0d744f7f48') { throw 'hiredis COPYING blob mismatch' }
$receipt.hiredisLicenseBlob=$copying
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
$pg = "$env:SCRATCH_ROOT\edb\pgsql"
$up = "$env:SCRATCH_ROOT\upstream"
$out = "$env:SCRATCH_ROOT\build"
New-Item -ItemType Directory -Path $out -Force | Out-Null

# hiredis: static, non-TLS (ENABLE_SSL=OFF), dynamic CRT to match PG.
$hiPrefix = "$env:SCRATCH_ROOT\hiredis-install"
cmake -S "$env:SCRATCH_ROOT\hiredis" -B "$env:SCRATCH_ROOT\hiredis-build" -G Ninja `
  -DCMAKE_BUILD_TYPE=Release "-DCMAKE_INSTALL_PREFIX=$hiPrefix" `
  -DBUILD_SHARED_LIBS=OFF -DENABLE_SSL=OFF -DDISABLE_TESTS=ON
if ($LASTEXITCODE -ne 0) { throw 'hiredis cmake configure failed' }
cmake --build "$env:SCRATCH_ROOT\hiredis-build" --parallel
if ($LASTEXITCODE -ne 0) { throw 'hiredis cmake build failed' }
cmake --install "$env:SCRATCH_ROOT\hiredis-build"
if ($LASTEXITCODE -ne 0) { throw 'hiredis cmake install failed' }
Get-ChildItem $hiPrefix -Recurse -Filter *.lib | Select-Object -ExpandProperty FullName | Out-Host
$hiLib = Get-ChildItem $hiPrefix -Recurse -Filter 'hiredis*.lib' | Select-Object -First 1
if (-not $hiLib) { throw 'hiredis static library not found' }
Write-Host "HIREDIS_LIB $($hiLib.FullName)"
if (-not (Test-Path "$hiPrefix\include\hiredis\hiredis.h")) { throw 'hiredis.h not installed' }

# The pinned upstream checkout is LF. Windows checkout can materialize this patch as CRLF.
# Normalize only line endings into scratch and require the exact existing Git blob.
$patchSource="$env:GITHUB_WORKSPACE\candidate\redis_fdw-win32\win32-port.patch"
$patchPath=Join-Path $root 'win32-port-lf.patch'
$patchText=([IO.File]::ReadAllText($patchSource)).Replace("`r`n","`n")
[IO.File]::WriteAllText($patchPath,$patchText,[Text.UTF8Encoding]::new($false))
$patchBlob=(& git -C $up hash-object --no-filters $patchPath).Trim()
if($LASTEXITCODE -ne 0 -or $patchBlob -cne 'ff2f83e46a5b26f323df9a847ff2f065595ae3b7'){throw 'Original win32 patch blob mismatch'}
git -C $up apply --check $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch preimage mismatch' }
git -C $up apply $patchPath
if ($LASTEXITCODE -ne 0) { throw 'win32 patch apply failed' }
Write-Host 'PATCH_OK'

$incs = @('include/server/port/win32_msvc','include/server/port/win32','include/server','include') |
        ForEach-Object { '/I' + (Join-Path $pg $_) }
$incs += "/I$hiPrefix\include"
$obj = "$out\redis_fdw.obj"
$text = & cl.exe /nologo /O2 /MD /TC /std:c17 /W1 /utf-8 /DWIN32 /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS @incs /c "$up\redis_fdw.c" "/Fo$obj" 2>&1 | Out-String
Write-Host $text
if ($LASTEXITCODE -ne 0) { throw 'redis_fdw.c compile failed' }
Write-Host 'COMPILE_OK'

$exports = @('Pg_magic_func','_PG_init')
Select-String -Path "$up\redis_fdw.c" -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
  ForEach-Object { $_.Matches | ForEach-Object { $exports += $_.Groups[1].Value; $exports += ('pg_finfo_' + $_.Groups[1].Value) } }
$exports = $exports | Sort-Object -Unique
Write-Host "EXPORTS $($exports -join ',')"
@('LIBRARY redis_fdw','EXPORTS') + @($exports | ForEach-Object { "  $_" }) |
  Set-Content -LiteralPath "$out\redis_fdw.def" -Encoding ascii
& link.exe /nologo /DLL /MACHINE:X64 "/DEF:$out\redis_fdw.def" "/OUT:$out\redis_fdw.dll" $obj "$pg\lib\postgres.lib" $hiLib.FullName ws2_32.lib advapi32.lib
if ($LASTEXITCODE -ne 0) { throw "DLL link failed ($LASTEXITCODE)" }
Write-Host 'DLL_LINK_OK'

Write-Host '--- dumpbin /dependents ---'
$depText = & dumpbin.exe /nologo /dependents "$out\redis_fdw.dll" | Out-String
Write-Host $depText
if ($LASTEXITCODE -ne 0) { throw 'dumpbin failed' }
if ($depText -match '(?i)libssl|libcrypto|openssl|hiredis') { throw 'unexpected OpenSSL/hiredis DLL dependency' }
Write-Host 'DEPENDENTS_OK no OpenSSL, no hiredis DLL'
$receipt.nonTlsStaticDependencies=$true
$h = (Get-FileHash -LiteralPath "$out\redis_fdw.dll" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "SHA256 redis_fdw.dll $h size=$((Get-Item "$out\redis_fdw.dll").Length)"
$receipt.dllSha256=$h

Copy-Item "$out\redis_fdw.dll" "$pg\lib\"
Copy-Item "$up\redis_fdw.control" "$pg\share\extension\"
Get-ChildItem "$up\redis_fdw--*.sql" | ForEach-Object {
  (Get-Content $_.FullName -Raw) -replace 'MODULE_PATHNAME','$libdir/redis_fdw' |
    Set-Content -LiteralPath (Join-Path "$pg\share\extension" $_.Name) -Encoding ascii
}
# Assemble candidate notices bundle (license texts + source locations)
$notice = "$out\THIRD-PARTY-NOTICES.txt"
@(
  'redis_fdw 3.0.0 (pg-redis-fdw/redis_fdw, commit 44cb2f1491ca31ad7d331f15516fdde16f5dac04) - PostgreSQL License',
  'hiredis 1.5.1 (redis/hiredis, commit 644e39907c7722a992a51e54f892f4d416a910bd) - BSD-3-Clause, statically linked, non-TLS build (no hiredis_ssl, no OpenSSL); source: https://github.com/redis/hiredis/releases/tag/v1.5.1',
  ''
) | Set-Content -LiteralPath $notice -Encoding ascii
Add-Content -LiteralPath $notice -Value '===== redis_fdw License (PostgreSQL License) ====='
Get-Content "$up\License" | Add-Content -LiteralPath $notice
Add-Content -LiteralPath $notice -Value '===== hiredis COPYING (BSD-3-Clause) ====='
Get-Content "$env:SCRATCH_ROOT\hiredis\COPYING" | Add-Content -LiteralPath $notice
Write-Host "NOTICES_BYTES $((Get-Item $notice).Length)"
Get-Content $notice | Select-Object -First 12 | Out-Host
Write-Host 'INSTALL_OK'
    $receipt.phase='smoke'
$ErrorActionPreference = 'Continue'
$pg = "$env:SCRATCH_ROOT\edb\pgsql"
$data = "$env:SCRATCH_ROOT\data"
# Redirect via cmd: piping pg_ctl/initdb to Out-Host hangs because
# the spawned postgres daemon inherits the pipeline handle.
cmd /c "`"$pg\bin\initdb.exe`" -D `"$data`" -U postgres --auth=trust -E UTF8 > `"$env:SCRATCH_ROOT\initdb.log`" 2>&1"
$initCode = $LASTEXITCODE
Get-Content "$env:SCRATCH_ROOT\initdb.log" -ErrorAction SilentlyContinue | Out-Host
if ($initCode -ne 0) { throw 'initdb failed' }
@"
port = 55442
listen_addresses = '127.0.0.1'
logging_collector = on
log_directory = 'log'
log_filename = 'postgresql.log'
"@ | Add-Content -LiteralPath "$data\postgresql.conf" -Encoding ascii
cmd /c "`"$pg\bin\pg_ctl.exe`" -D `"$data`" -l `"$env:SCRATCH_ROOT\pg.log`" -w -t 60 start > `"$env:SCRATCH_ROOT\pgctl-start.log`" 2>&1"
$ctlCode = $LASTEXITCODE
Get-Content "$env:SCRATCH_ROOT\pgctl-start.log" -ErrorAction SilentlyContinue | Out-Host
if ($ctlCode -ne 0) { Get-Content "$env:SCRATCH_ROOT\pg.log" -ErrorAction SilentlyContinue; throw 'pg_ctl start failed' }
Write-Host 'SERVER_STARTED'
$env:PGCONNECT_TIMEOUT = '10'
function Invoke-Psql([string]$label, [string]$sql) {
  Write-Host "PSQL_BEGIN $label"
  $outFile = "$env:SCRATCH_ROOT\psql-$label.out"
  $errFile = "$env:SCRATCH_ROOT\psql-$label.err"
  $psqlArgs = @('-h','127.0.0.1','-p','55442','-U','postgres','-d','postgres','-w','-v','ON_ERROR_STOP=1','-t','-A','-c',('"' + $sql + '"'))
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
  Invoke-Psql 'load' "LOAD 'redis_fdw';"
  Write-Host 'LOAD_OK'
  $receipt.load=$true
  Invoke-Psql 'create' "CREATE EXTENSION redis_fdw;"
  Write-Host 'CREATE_EXTENSION_OK'
  $receipt.createExtension=$true
  Invoke-Psql 'extversion' "SELECT extname || ' ' || extversion FROM pg_extension WHERE extname = 'redis_fdw';"
  Invoke-Psql 'versionfn' "SELECT redis_fdw_release(), redis_fdw_sql_version(), redis_fdw_version(), redis_fdw_hiredis_version();"
  $ext=(Get-Content -LiteralPath "$env:SCRATCH_ROOT\psql-extversion.out" -Raw).Trim()
  $versions=(Get-Content -LiteralPath "$env:SCRATCH_ROOT\psql-versionfn.out" -Raw).Trim()
  if($ext -cne 'redis_fdw 2.1' -or $versions -cne '3.0.0|2.1|201|10501'){throw 'Existing PG17 version smoke expectations changed'}
  $receipt.extensionVersion=$ext
  $receipt.versionFunctions=$versions
  Write-Host 'PROBE_OK'
} finally {
  Get-Content "$data\log\postgresql.log" -Tail 40 -ErrorAction SilentlyContinue | Out-Host
  cmd /c "`"$pg\bin\pg_ctl.exe`" -D `"$data`" -m fast -w -t 30 stop > `"$env:SCRATCH_ROOT\pgctl-stop.log`" 2>&1"
  Get-Content "$env:SCRATCH_ROOT\pgctl-stop.log" -ErrorAction SilentlyContinue | Out-Host
}
    $ErrorActionPreference='Stop'
    $receipt.phase='scratch-zip'
    $stage=Join-Path $root 'package'
    New-Item -ItemType Directory -Path (Join-Path $stage 'lib'),(Join-Path $stage 'share\extension'),(Join-Path $stage 'licenses')|Out-Null
    Copy-Item -LiteralPath "$root\build\redis_fdw.dll" -Destination "$stage\lib\redis_fdw.dll"
    Copy-Item -LiteralPath "$root\edb\pgsql\share\extension\redis_fdw.control" -Destination "$stage\share\extension"
    $sql=@(Get-ChildItem -LiteralPath "$root\edb\pgsql\share\extension" -Filter 'redis_fdw--*.sql' -File)
    if($sql.Count -ne 5){throw 'Expected 5 fixed SQL scripts'}
    foreach($f in $sql){Copy-Item -LiteralPath $f.FullName -Destination "$stage\share\extension"}
    Copy-Item -LiteralPath "$root\upstream\License" -Destination "$stage\licenses\redis_fdw-License"
    Copy-Item -LiteralPath "$root\hiredis\COPYING" -Destination "$stage\licenses\hiredis-COPYING"
    Copy-Item -LiteralPath "$root\build\THIRD-PARTY-NOTICES.txt" -Destination $stage
    $zip=Join-Path $root 'redis_fdw-3.0.0-pg18-windows-x64-candidate.zip'
    Compress-Archive -Path "$stage\*" -DestinationPath $zip
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $a=[IO.Compression.ZipFile]::OpenRead($zip)
    try {$entries=@($a.Entries|Where-Object{-not [string]::IsNullOrEmpty($_.Name)}|ForEach-Object{$_.FullName.Replace('\','/')})} finally {$a.Dispose()}
    $expected=@('lib/redis_fdw.dll','share/extension/redis_fdw.control','share/extension/redis_fdw--1.0.sql','share/extension/redis_fdw--2.0.sql','share/extension/redis_fdw--2.1.sql','share/extension/redis_fdw--1.0--2.0.sql','share/extension/redis_fdw--2.0--2.1.sql','licenses/redis_fdw-License','licenses/hiredis-COPYING','THIRD-PARTY-NOTICES.txt')
    if($entries.Count -ne $expected.Count -or @(Compare-Object ($entries|Sort-Object) ($expected|Sort-Object)).Count -ne 0){throw 'Scratch package member inventory mismatch'}
    $receipt.zipSha256=(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLowerInvariant()
    $receipt.zipBytes=(Get-Item -LiteralPath $zip).Length
    $receipt.zipEntries=$entries.Count
    $receipt.status='pass';$receipt.phase='complete'
} catch {
    $problem=$_;Write-Host "Probe failed at $($receipt.phase): $($_.Exception.Message)"
} finally {
    $ErrorActionPreference='Stop'
    try {
        if($owned){
            $data=Join-Path $root 'data'
            if(Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')){
                $exe=Join-Path $root 'edb\pgsql\bin\pg_ctl.exe'
                $p=Start-Process -FilePath $exe -ArgumentList ('-D "'+$data+'" -m immediate -w -t 30 stop') -NoNewWindow -PassThru -RedirectStandardOutput (Join-Path $root 'stop-cleanup.out') -RedirectStandardError (Join-Path $root 'stop-cleanup.err')
                try {if(-not $p.WaitForExit(45000)){$p.Kill($true);throw 'Scratch PG cleanup timeout'};if($p.ExitCode -ne 0){throw 'Scratch PG cleanup failed'}} finally {$p.Dispose()}
            }
            if(Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')){throw 'Scratch PG still running'}
            Remove-Item -LiteralPath $root -Recurse -Force
            $receipt.cleanup=-not(Test-Path -LiteralPath $root)
        }
    } catch {$receipt.cleanup=$false;$receipt.status='fail';$receipt.phase='cleanup';if(-not $problem){$problem=$_}}
    if(-not $receipt.cleanup){$receipt.status='fail';if(-not $problem){$problem='Scratch cleanup not confirmed'}}
    $receipt|ConvertTo-Json -Depth 4|Set-Content -LiteralPath $receiptPath -Encoding utf8NoBOM
}
if($problem){throw $problem}
Write-Host 'PG18 redis_fdw static non-TLS candidate smoke and scratch ZIP PASS; receipt only'
