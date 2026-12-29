[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][int]$PgPort,
 [Parameter(Mandatory=$true)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
# Preserve the byte-pinned smoke fixture and its exact three central arguments.
# The wrapper only serializes the result for the common child process.
$result=& (Join-Path $PSScriptRoot 'smoke-test.ps1') -PgRoot $PgRoot -PgPort $PgPort -PostgreSqlMajor $PostgreSqlMajor
Write-Output ('PGEXTWIN_CENTRAL_RESULT='+($result | ConvertTo-Json -Depth 20 -Compress))
