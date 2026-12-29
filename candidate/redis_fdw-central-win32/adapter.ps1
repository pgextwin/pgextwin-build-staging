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
if ($LASTEXITCODE -ne 0 -or $pgVersion -cne 'PostgreSQL 18.7') { throw 'PG18.7 expected' }
$up=(Resolve-Path -LiteralPath $UpstreamDir).Path
$hi=(Resolve-Path -LiteralPath (Join-Path $BuildOutputDir 'hiredis-source')).Path
function N([string]$Exe,[string[]]$Arg) {
 & $Exe @Arg | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "Native command failed ($LASTEXITCODE)" }
}
function Head([string]$Repo,[string]$Pin) {
 $actual=(& git -C $Repo rev-parse HEAD).Trim()
 if ($LASTEXITCODE -ne 0 -or $actual -cne $Pin) { throw 'Source HEAD mismatch' }
}
function Blob([string]$Path,[string]$Expected) {
 $actual=(& git hash-object --no-filters -- $Path).Trim()
 if ($LASTEXITCODE -ne 0 -or $actual -cne $Expected) { throw 'Original source blob mismatch' }
}
Head $up '44cb2f1491ca31ad7d331f15516fdde16f5dac04'
Head $hi '644e39907c7722a992a51e54f892f4d416a910bd'
Blob (Join-Path $up 'License') $c.sourceLicense.gitBlob
Blob (Join-Path $hi 'COPYING') $c.hiredisLicense.gitBlob
Blob (Join-Path $up 'redis_fdw.control') $c.controlBlob
foreach ($entry in $c.sql) { Blob (Join-Path $up $entry.name) $entry.blob }
$patch=Join-Path $PSScriptRoot 'win32-port.patch'
Blob $patch 'ff2f83e46a5b26f323df9a847ff2f065595ae3b7'
N git @('-C',$up,'apply','--check',$patch)
N git @('-C',$up,'apply',$patch)
. (Join-Path $PSScriptRoot '../../scripts/msvc-direct-build.ps1')
Initialize-MsvcEnvironment
$work=[IO.Directory]::CreateTempSubdirectory('redis-fdw-central-').FullName
try {
 $hiPrefix=Join-Path $work 'hiredis-install'
 $hiBuild=Join-Path $work 'hiredis-build'
 N cmake @('-S',$hi,'-B',$hiBuild,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release',"-DCMAKE_INSTALL_PREFIX=$hiPrefix",'-DBUILD_SHARED_LIBS=OFF','-DENABLE_SSL=OFF','-DDISABLE_TESTS=ON')
 N cmake @('--build',$hiBuild,'--parallel')
 N cmake @('--install',$hiBuild)
 $libs=@(Get-ChildItem -LiteralPath $hiPrefix -Recurse -File -Filter 'hiredis*.lib')
 if ($libs.Count -ne 1 -or !(Test-Path -LiteralPath (Join-Path $hiPrefix 'include/hiredis/hiredis.h'))) { throw 'Pinned static hiredis output missing or ambiguous' }
 $incs=@('include/server/port/win32_msvc','include/server/port/win32','include/server','include') | ForEach-Object { '/I'+(Join-Path $PgRoot $_) }
 $incs+=('/I'+(Join-Path $hiPrefix 'include'))
 $obj=Join-Path $work 'redis_fdw.obj'
 N cl.exe (@('/nologo','/O2','/MD','/TC','/std:c17','/W1','/utf-8','/DWIN32','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS')+$incs+@('/c',(Join-Path $up 'redis_fdw.c'),"/Fo$obj"))
 $exports=@('Pg_magic_func','_PG_init')
 Select-String -LiteralPath (Join-Path $up 'redis_fdw.c') -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
     ForEach-Object { $_.Matches | ForEach-Object { $exports+=$_.Groups[1].Value; $exports+=('pg_finfo_'+$_.Groups[1].Value) } }
 $exports=$exports | Sort-Object -Unique
 $def=Join-Path $work 'redis_fdw.def'
 @('LIBRARY redis_fdw','EXPORTS')+@($exports | ForEach-Object {"  $_"}) | Set-Content -LiteralPath $def -Encoding ascii
 $dll=Join-Path $BuildOutputDir 'redis_fdw.dll'
 N link.exe @('/nologo','/DLL','/MACHINE:X64',"/DEF:$def","/OUT:$dll",$obj,(Join-Path $PgRoot 'lib/postgres.lib'),$libs[0].FullName,'ws2_32.lib','advapi32.lib')
 $dep=(& dumpbin.exe /nologo /dependents $dll | Out-String)
 if ($LASTEXITCODE -ne 0 -or $dep -match '(?i)libssl|libcrypto|openssl|hiredis') { throw 'Non-TLS static dependency contract differs' }
 $symbols=(& dumpbin.exe /nologo /exports $dll | Out-String)
 if ($LASTEXITCODE -ne 0 -or $symbols -notmatch '\bPg_magic_func\b' -or $symbols -notmatch '\b_PG_init\b') { throw 'Native exports missing' }
 Copy-Item -LiteralPath (Join-Path $up 'redis_fdw.control') -Destination $BuildOutputDir
 foreach ($entry in $c.sql) {
    (Get-Content -LiteralPath (Join-Path $up $entry.name) -Raw) -replace 'MODULE_PATHNAME','$libdir/redis_fdw' |
        Set-Content -LiteralPath (Join-Path $BuildOutputDir $entry.name) -Encoding ascii
 }
 # Two authentic license texts; only the bounded prior-candidate wording is reused.
 $lic=Join-Path $BuildOutputDir 'licenses'
 New-Item -ItemType Directory -Path $lic | Out-Null
 Copy-Item -LiteralPath (Join-Path $hi 'COPYING') -Destination (Join-Path $lic 'hiredis-COPYING')
 N python @('-B',(Join-Path $PSScriptRoot 'make-notice.py'),'--root',(Join-Path $up 'License'),'--hiredis',(Join-Path $hi 'COPYING'),'--output',(Join-Path $lic 'THIRD-PARTY-NOTICES.txt'))
 Write-Host 'REDIS_CENTRAL_BUILD_PASS:7;NON_TLS_STATIC_HIREDIS'
} finally {
 Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction Stop
}
