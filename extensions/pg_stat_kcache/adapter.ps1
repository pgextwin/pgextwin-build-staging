#Requires -Version 7.0
[CmdletBinding()]
param(
 [Parameter(Mandatory)][string]$PgRoot,
 [Parameter(Mandatory)][string]$UpstreamDir,
 [Parameter(Mandatory)][string]$BuildOutputDir,
 [Parameter(Mandatory)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../../scripts/msvc-direct-build.ps1')
$spec=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'build-inputs.json') | ConvertFrom-Json
if ($PostgreSqlMajor -notin @(15,19)) { throw 'Only PG15 and PG19 are allowed' }
$pc=Join-Path $PgRoot 'bin/pg_config.exe'
$v = & $pc --version
$expectedVersion = if ($PostgreSqlMajor -eq 15) {'PostgreSQL 15.20'} else {'PostgreSQL 19.0'}
if ($LASTEXITCODE -or $v -cne $expectedVersion) { throw "Unexpected PostgreSQL version: $v" }
if ((& git -C $UpstreamDir rev-parse HEAD) -cne '1e39814453ab747a3817cfdf4f6f6bd5c0fb9507' -or $LASTEXITCODE) { throw 'Wrong official source checkout' }


$officialControl = Join-Path $PgRoot 'share/extension/pg_stat_statements.control'
$officialDll = Join-Path $PgRoot 'lib/pg_stat_statements.dll'
if (-not (Test-Path -LiteralPath $officialControl -PathType Leaf) -or -not (Test-Path -LiteralPath $officialDll -PathType Leaf)) {
    throw 'Stock PostgreSQL pg_stat_statements is required; no external replacement allowed'
}
$requiredPgHeader = if ($PostgreSqlMajor -eq 15) {'include/server/rusagestub.h'} else {'include/server/utils/pg_rusage.h'}
if (-not (Test-Path -LiteralPath (Join-Path $PgRoot $requiredPgHeader) -PathType Leaf)) {
    throw "Official PostgreSQL Windows resource header missing: $requiredPgHeader"
}
New-Item -ItemType Directory -Path $BuildOutputDir -Force | Out-Null
[void](Initialize-MsvcEnvironment -RequiredTools @('cl.exe','link.exe','dumpbin.exe'))
$dirs=@('include/server/port/win32_msvc','include/server/port/win32','include/server','include')
$incs = @($dirs | ForEach-Object {'/I'+(Join-Path $PgRoot $_)}) + @($spec.localIncludeDirs | ForEach-Object {'/I'+(Join-Path $UpstreamDir $_)})
$objs=@(
 foreach ($path in $spec.translationUnits) {
   $c=Join-Path $UpstreamDir $path
   $obj=Join-Path $BuildOutputDir ([IO.Path]::GetFileNameWithoutExtension($path)+'.obj')
   & cl.exe /nologo /O2 /MD /TC /std:c17 /DWIN32 /DWIN32_NO_STATUS /D__WINDOWS__ /D_CRT_SECURE_NO_WARNINGS @incs /c $c "/Fo$obj" | ForEach-Object {Write-Host $_}
   if ($LASTEXITCODE -or -not (Test-Path -LiteralPath $obj -PathType Leaf)) { throw "MSVC compilation failed: $path" }
   $obj
 }
)
$def=Join-Path $BuildOutputDir ($spec.name+'.def')
$dll=Join-Path $BuildOutputDir ($spec.name+'.dll')
@(('LIBRARY '+$spec.name),'EXPORTS')+@($spec.exports|ForEach-Object {'  '+$_}) | Set-Content -LiteralPath $def -Encoding ascii
$libs=@($spec.targetLibraries | ForEach-Object {
 $p=Join-Path $PgRoot ("lib/"+$_)
 if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { throw "Missing standard installed import library: $_" }
 $p
})
& link.exe /nologo /DLL /MACHINE:X64 "/DEF:$def" "/OUT:$dll" @objs @libs
if ($LASTEXITCODE -or -not (Test-Path -LiteralPath $dll -PathType Leaf)) { throw 'MSVC linking failed' }
$got=(& dumpbin.exe /nologo /exports $dll) -join [Environment]::NewLine
if ($LASTEXITCODE) { throw 'Could not read back MSVC exports' }
foreach ($n in $spec.exports) {
 if ($got -cnotmatch ('(?m)\s'+[regex]::Escape($n)+'\s*$')) { throw "Missing export: $n" }
}
Write-Host "ADMISSION_NATIVE_EXPORTS_OK extension=$($spec.name) pg=$PostgreSqlMajor exports=$($spec.exports.Count)"
