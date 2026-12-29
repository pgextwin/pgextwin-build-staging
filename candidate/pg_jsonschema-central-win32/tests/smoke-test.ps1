[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PgRoot,

    [Parameter(Mandatory = $true)]
    [int]$PgPort,

    [Parameter(Mandatory = $true)]
    [ValidateSet(15, 16, 17, 18)]
    [int]$PostgreSqlMajor
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$bin = Join-Path $PgRoot "bin"
$version = (& (Join-Path $bin "pg_config.exe") --version).Trim()
if ($LASTEXITCODE -ne 0 -or $version -notmatch ("^PostgreSQL " + $PostgreSqlMajor + "\.")) {
    throw "Wrong PostgreSQL major: $version"
}

$expectedCases = @(
    "check-json-constraint",
    "check-jsonb-constraint",
    "draft04-accept",
    "draft04-reject",
    "draft07-accept",
    "draft07-reject",
    "draft202012-accept",
    "draft202012-reject",
    "errors-empty",
    "errors-invalid-schema",
    "errors-multiple",
    "errors-one",
    "extversion",
    "json-max-length-accept",
    "json-max-length-reject",
    "json-object-accept",
    "json-object-reject",
    "jsonb-max-length-accept",
    "jsonb-max-length-reject",
    "jsonb-object-accept",
    "jsonb-object-reject",
    "large-jsonb-accept",
    "large-jsonb-reject",
    "precision-0-1",
    "precision-0-2",
    "precision-0-3",
    "schema-invalid-draft",
    "schema-invalid-type",
    "schema-valid",
    "strict-null"
)

$sql = Join-Path $PSScriptRoot "smoke.sql"
$tempRoot = [IO.Directory]::CreateTempSubdirectory("pgextwin-pg-jsonschema-central-").FullName
$dataDir = Join-Path $tempRoot "data"
$logFile = Join-Path $tempRoot "postgres.log"
$serverStarted = $false

try {
    & (Join-Path $bin "initdb.exe") -D $dataDir -U postgres -A trust --encoding=UTF8 --no-locale | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "initdb failed." }

    # Non-PIPE file-backed pg_ctl wait pattern (avoids inherited stdout/stderr pipe hang).
    $startOut = Join-Path $tempRoot "pgctl-start.stdout"
    $startErr = Join-Path $tempRoot "pgctl-start.stderr"
    $startArgs = @("-D", ('"' + $dataDir + '"'), "-l", ('"' + $logFile + '"'), "-o", ('"-h 127.0.0.1 -p ' + $PgPort + '"'), "-t", "60", "-w", "start")
    $serverStarted = $true
    $proc = Start-Process -FilePath (Join-Path $bin "pg_ctl.exe") -ArgumentList $startArgs -PassThru -NoNewWindow -RedirectStandardOutput $startOut -RedirectStandardError $startErr
    try {
        if (-not $proc.WaitForExit(90000)) { throw "pg_ctl start timed out after 90s." }
        if ($proc.ExitCode -ne 0) { throw "pg_ctl start failed with exit code $($proc.ExitCode)." }
    } finally {
        $proc.Dispose()
    }

    $rows = @(& (Join-Path $bin "psql.exe") -X -w -qAt -v ON_ERROR_STOP=1 -h 127.0.0.1 -p $PgPort -U postgres -d postgres -f $sql)
    if ($LASTEXITCODE -ne 0) { throw "pg_jsonschema central smoke.sql failed." }

    $matched = @($rows | Where-Object { $_ -cmatch "^FUNCTIONAL_OK:" })
    if ($matched.Count -ne $expectedCases.Count) {
        throw "Functional case count mismatch: $($matched.Count)/$($expectedCases.Count)"
    }
    foreach ($id in $expectedCases) {
        if (@($matched | Where-Object { $_ -ceq ("FUNCTIONAL_OK:" + $id) }).Count -ne 1) {
            throw "Missing or duplicate functional case marker: $id"
        }
    }
    $rows | Where-Object { $_ } | Out-Host
} finally {
    if ($serverStarted -and (Test-Path -LiteralPath (Join-Path $dataDir "postmaster.pid"))) {
        & (Join-Path $bin "pg_ctl.exe") -D $dataDir -m fast -w stop | Out-Host
    }
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
