[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PgRoot,

    [Parameter(Mandatory = $true)]
    [string]$SampleParquetPath,

    [Parameter(Mandatory = $false)]
    [int]$Port = 55432,

    [Parameter(Mandatory = $false)]
    [string]$Database = "postgres"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$psql = Join-Path $PgRoot "bin\psql.exe"
if (-not (Test-Path -LiteralPath $psql)) {
    throw "psql.exe not found under $PgRoot"
}
if (-not (Test-Path -LiteralPath $SampleParquetPath -PathType Leaf)) {
    throw "Local Parquet fixture not found: $SampleParquetPath"
}

$smokeSql = Join-Path $PSScriptRoot "smoke.sql"
$resolvedSample = (Resolve-Path -LiteralPath $SampleParquetPath).Path
$output = & $psql -h 127.0.0.1 -p $Port -d $Database -v ON_ERROR_STOP=1 -v "parquet_file=$resolvedSample" -At -f $smokeSql
if ($LASTEXITCODE -ne 0) {
    throw "parquet_fdw smoke.sql failed with exit code $LASTEXITCODE"
}

$requiredTokens = @(
    "extversion=0.2",
    "local_parquet_read_ok=t",
    "type_conversion_ok=t",
    "predicate_pushdown_ok=t",
    "multifile_read_ok=t",
    "dropped_clean=t"
)

$joined = ($output -join "`n")
foreach ($token in $requiredTokens) {
    if ($joined -notmatch [regex]::Escape($token)) {
        throw "parquet_fdw functional guarantee assertion missing: $token"
    }
}

Write-Host "[parquet_fdw] All $($requiredTokens.Count) functional guarantee assertions passed."
