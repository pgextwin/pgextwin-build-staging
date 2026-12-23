#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$ExtensionName,
    [Parameter(Mandatory = $true)][ValidateSet(15,16,17,18,19)][int]$PostgreSqlMajor,
    [switch]$Execute,
    [string]$PrivateRunReceipt,
    [string]$OwnedWorkRoot
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = Split-Path $PSScriptRoot -Parent
$argsList = @('-I', '-B', (Join-Path $PSScriptRoot 'run-upstream-regress.py'), '--root', $root,
               '--extension', $ExtensionName, '--pg-major', [string]$PostgreSqlMajor)
if ($Execute) {
    if (-not ($PrivateRunReceipt -and $OwnedWorkRoot)) { throw 'Private run receipt and owned work root required.' }
    $argsList += @('--execute', '--receipt', $PrivateRunReceipt, '--work', $OwnedWorkRoot)
}
& python @argsList
exit $LASTEXITCODE
