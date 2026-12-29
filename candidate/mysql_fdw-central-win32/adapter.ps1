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
if ($PostgreSqlMajor -ne 18) { throw 'PG18 candidate only' }
$c=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'input.json') -Raw | ConvertFrom-Json
$pgConfig=Join-Path $PgRoot 'bin\pg_config.exe'
$pgVersion=(& $pgConfig --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 18.7') {throw 'PG18.7 expected'}
$up=(Resolve-Path -LiteralPath $UpstreamDir).Path
$ma=(Resolve-Path -LiteralPath (Join-Path $BuildOutputDir 'mariadb-source')).Path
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
Head $ma $c.mariaDbCommit
foreach ($pin in $c.licenses) {
 $root=if ($pin.source -eq 'upstream') {$up} else {$ma}
 Blob (Join-Path $root $pin.path) $pin.blob
}
foreach ($entry in $c.upstreamFiles) {Blob (Join-Path $up $entry.name) $entry.blob}
$patch=Join-Path $PSScriptRoot 'win32-port.patch'
Blob $patch $c.patch.gitBlob
N git @('-C',$up,'apply','--check',$patch)
N git @('-C',$up,'apply',$patch)
. (Join-Path $PSScriptRoot '../../scripts/msvc-direct-build.ps1')
Initialize-MsvcEnvironment
$work=[IO.Directory]::CreateTempSubdirectory('mysql-fdw-central-').FullName
try {
 $maPrefix=Join-Path $work 'mariadb-install'
 $maBuild=Join-Path $work 'mariadb-build'
 # Exact existing #1815 MariaDB dynamic/Schannel configuration; no plugin DLLs added to the package.
 N cmake @('-S',$ma,'-B',$maBuild,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release',"-DCMAKE_INSTALL_PREFIX=$maPrefix",'-DWITH_SSL=SCHANNEL','-DWITH_CURL=OFF','-DWITH_UNIT_TESTS=OFF','-DWITH_MSI=OFF','-DWITH_SIGNCODE=OFF','-DWITH_EXTERNAL_ZLIB=OFF','-DCLIENT_PLUGIN_REMOTE_IO=OFF')
 $cache=Get-Content -LiteralPath (Join-Path $maBuild 'CMakeCache.txt') -Raw
 # Prior successful run found no external ZSTD; do not accidentally add unpinned dependency.
 if ($cache -cnotmatch '(?m)^ZSTD_LIBRARIES:FILEPATH=ZSTD_LIBRARIES-NOTFOUND\r?$' -or $cache -cnotmatch '(?m)^ZSTD_INCLUDE_DIRS:PATH=ZSTD_INCLUDE_DIRS-NOTFOUND\r?$') {throw 'Build dependency scope differs from measured MariaDB source configuration'}
 N cmake @('--build',$maBuild)
 N cmake @('--install',$maBuild)
 $client=@(Get-ChildItem -LiteralPath $maPrefix -Recurse -File -Filter 'libmariadb.dll')
 $header=@(Get-ChildItem -LiteralPath $maPrefix -Recurse -File -Filter 'mysql.h')
 if ($client.Count -ne 1 -or $header.Count -ne 1) {throw 'Pinned MariaDB outputs missing or ambiguous'}
 $incs=@('include/server/port/win32_msvc','include/server/port/win32','include/server','include') | ForEach-Object {'/I'+(Join-Path $PgRoot $_)}
 $incs+=@("/I$up",('/I'+$header[0].DirectoryName))
 $objects=@()
 $sources=@('connection.c','option.c','deparse.c','mysql_query.c','mysql_fdw.c','mysql_pushability.c')
 foreach ($source in $sources) {
   $obj=Join-Path $work ([IO.Path]::GetFileNameWithoutExtension($source)+'.obj')
   N cl.exe (@('/nologo','/O2','/MD','/TC','/std:c17','/W1','/DWIN32','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS','/D_MYSQL_LIBNAME="libmariadb.dll"')+$incs+@('/c',(Join-Path $up $source),"/Fo$obj"))
   $objects+=$obj
 }
 $exports=@('Pg_magic_func','_PG_init')
 foreach ($source in $sources) {
   Select-String -LiteralPath (Join-Path $up $source) -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
     ForEach-Object {$_.Matches | ForEach-Object {$exports+=$_.Groups[1].Value;$exports+=('pg_finfo_'+$_.Groups[1].Value)}}
 }
 $def=Join-Path $work 'mysql_fdw.def'
 @('LIBRARY mysql_fdw','EXPORTS')+@($exports|Sort-Object -Unique|ForEach-Object {"  $_"}) | Set-Content -LiteralPath $def -Encoding ascii
 $dll=Join-Path $BuildOutputDir 'mysql_fdw.dll'
 N link.exe (@('/nologo','/DLL','/MACHINE:X64',"/DEF:$def","/OUT:$dll")+$objects+@((Join-Path $PgRoot 'lib/postgres.lib'),'ws2_32.lib','advapi32.lib','secur32.lib','crypt32.lib'))
 foreach ($file in @($dll,$client[0].FullName)) {
   $deps=(& dumpbin.exe /nologo /dependents $file | Out-String)
   if ($LASTEXITCODE -ne 0 -or $deps -match '(?i)libssl[^ \r\n]*\.dll|libcrypto[^ \r\n]*\.dll|libmysql[^ \r\n]*\.dll|zstd[^ \r\n]*\.dll|zlib[^ \r\n]*\.dll') {throw 'Unexpected dependency'}
   if ($file -ceq $client[0].FullName -and $deps -notmatch '(?i)secur32\.dll') {throw 'Schannel dependency absent'}
   if ($file -ceq $dll -and $deps -match '(?i)libmariadb\.dll') {throw 'Expected runtime loading, not import linkage'}
 }
 Copy-Item -LiteralPath $client[0].FullName -Destination (Join-Path $BuildOutputDir 'libmariadb.dll')
 $symbols=(& dumpbin.exe /nologo /exports $dll | Out-String)
 if ($LASTEXITCODE -ne 0 -or $symbols -notmatch '\bPg_magic_func\b' -or $symbols -notmatch '\b_PG_init\b') {throw 'Native exports missing'}
 $lic=Join-Path $BuildOutputDir 'licenses'
 New-Item -ItemType Directory -Path $lic | Out-Null
 foreach ($pin in $c.licenses | Where-Object {$_.source -ceq 'mariadb'}) {
   Copy-Item -LiteralPath (Join-Path $ma $pin.path) -Destination (Join-Path $lic $pin.name)
 }
 N python @('-B',(Join-Path $PSScriptRoot 'make-notice.py'),'--upstream',$up,'--mariadb',$ma,'--output',(Join-Path $lic 'THIRD-PARTY-NOTICES.txt'))
 [ordered]@{schannelDynamic=$true;runtimeLoadedMariaDb=$true;zstdFound=$false;bundledZlib='1.3.1';mysqlFdW=(Get-FileHash -LiteralPath $dll -Algorithm SHA256).Hash.ToLowerInvariant();mariaDb=(Get-FileHash -LiteralPath (Join-Path $BuildOutputDir 'libmariadb.dll') -Algorithm SHA256).Hash.ToLowerInvariant()} |
   ConvertTo-Json | Set-Content -LiteralPath (Join-Path $BuildOutputDir 'mysql-build.json') -Encoding utf8NoBOM
} finally {
 Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction Stop
}
