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

$vectorControl = Join-Path $PgRoot "share\extension\vector.control"
if (-not (Test-Path -LiteralPath $vectorControl -PathType Leaf)) {
    throw "Prerequisite pgvector (vector.control) not installed under $PgRoot before vectorscale smoke test."
}

$expectedCases = @(
    "cascade-vector-version",
    "cosine-delete-nearest",
    "cosine-index-plan",
    "cosine-nearest",
    "cosine-top3-bounds",
    "cosine-update-nearest",
    "cosine-update-null",
    "cosine-visible-row-count",
    "diskann-opclasses",
    "ip-index-plan",
    "ip-nearest",
    "l2-256-nearest",
    "l2-index-plan",
    "l2-update-nearest",
    "labels-index-plan",
    "labels-nearest",
    "upgrade-path-090-to-091",
    "vector-prerequisite-reject",
    "vectorscale-version"
)

$sql = Join-Path $PSScriptRoot "smoke.sql"
$tempRoot = [IO.Directory]::CreateTempSubdirectory("pgextwin-vectorscale-central-").FullName
$dataDir = Join-Path $tempRoot "data"
$logFile = Join-Path $tempRoot "postgres.log"
$serverStarted = $false

try {
    & (Join-Path $bin "initdb.exe") -D $dataDir -U postgres -A trust --encoding=UTF8 --no-locale | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "initdb failed." }

    # Non-PIPE file-backed pg_ctl wait pattern.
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
    if ($LASTEXITCODE -ne 0) { throw "vectorscale central smoke.sql failed." }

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
