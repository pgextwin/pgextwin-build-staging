[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PgRoot,[Parameter(Mandatory=$true)][int]$PgPort,[Parameter(Mandatory=$true)][int]$PostgreSqlMajor)
$ErrorActionPreference='Stop'
if($PostgreSqlMajor -ne 18 -or $PgPort -ne 55435){throw 'Fixed PG18 smoke slot required'}
$pg=$PgRoot
$psql = "$pg\bin\psql.exe"
$base = @('-h','127.0.0.1','-p',[string]$PgPort,'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-At')
& $psql @base -c 'CREATE EXTENSION plv8;' | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'CREATE EXTENSION plv8 failed' }
Write-Host 'CREATE_EXTENSION_OK'
$ver = & $psql @base -c 'SELECT plv8_version();'
Write-Host "PLV8_VERSION_RESULT $ver"
if ($ver -notmatch '3\.2\.5') { throw "unexpected plv8_version: $ver" }
& $psql @base -c 'CREATE FUNCTION add_js(a int, b int) RETURNS int LANGUAGE plv8 AS $$ return a + b; $$;' | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'CREATE FUNCTION add_js failed' }
$sum = & $psql @base -c 'SELECT add_js(20, 22);'
Write-Host "ADD_JS_RESULT $sum"
if ($sum -notmatch '^42$') { throw "unexpected add_js result: $sum" }
$info = & $psql @base -c 'SELECT plv8_info();'
Write-Host "PLV8_INFO $info"
Write-Host 'PROBE_OK'

Write-Output 'PLV8_CENTRAL_SMOKE_PASS'
