[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][int]$PgPort,
 [Parameter(Mandatory=$true)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
# Execute the byte-pinned existing Test Contract entry with exactly its three central arguments.
# Only serialization differs; no fixture, SQL, case list or acceptance condition is replaced.
$result=& (Join-Path $PSScriptRoot 'smoke-test.ps1') -PgRoot $PgRoot -PgPort $PgPort -PostgreSqlMajor $PostgreSqlMajor
Write-Output ('PGEXTWIN_CENTRAL_RESULT='+($result | ConvertTo-Json -Depth 8 -Compress))
