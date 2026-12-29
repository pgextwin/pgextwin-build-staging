[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PgRoot,

    [Parameter(Mandatory = $true)]
    [int]$PgPort,

    [Parameter(Mandatory = $true)]
    [ValidateSet(15, 16, 17, 18)]
    [int]$PostgreSqlMajor,

    [string]$FixtureSourcePath = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$bin = Join-Path $PgRoot "bin"
$version = (& (Join-Path $bin "pg_config.exe") --version).Trim()
if ($LASTEXITCODE -ne 0 -or $version -notmatch ("^PostgreSQL " + $PostgreSqlMajor + "\.")) {
    throw "Wrong PostgreSQL major: $version"
}

$expectedCases = @(
    "auth0-handler-validator",
    "bootstrap-columns",
    "bootstrap-primary-key",
    "bootstrap-types",
    "extension-version",
    "http-401-fdw-error",
    "https-to-http-rejected",
    "invalid-url-fdw-error",
    "malformed-json-fdw-error",
    "query-after-error",
    "second-page-filter",
    "stats-create-times",
    "two-pages-51-rows",
    "upstream-filter-none",
    "upstream-filter-one",
    "upstream-full-row-21-columns",
    "upstream-projection",
    "validator-both-key-options",
    "validator-missing-object",
    "validator-missing-url",
    "validator-neither-key"
)

$sql = Join-Path $PSScriptRoot "smoke.sql"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..")).Path
$fixtureLauncher = Join-Path $repoRoot "candidate\wrappers-win32\fixture_server.py"
$expectedFixtureBlob = "3280ee672fa64bd2b9b76970b6a9bfda86ebd327"

$tempRoot = [IO.Directory]::CreateTempSubdirectory("pgextwin-wrappers-central-").FullName
$dataDir = Join-Path $tempRoot "data"
$logFile = Join-Path $tempRoot "postgres.log"
$fixtureProcess = $null
$serverStarted = $false

try {
    if (-not $FixtureSourcePath -or -not (Test-Path -LiteralPath $FixtureSourcePath -PathType Leaf)) {
        throw "Pinned upstream Auth0 fixture source (wrappers/dockerfiles/auth0/server.py) must be supplied via -FixtureSourcePath."
    }
    $actualBlob = (& git hash-object --no-filters -- $FixtureSourcePath).Trim()
    if ($LASTEXITCODE -ne 0 -or $actualBlob -cne $expectedFixtureBlob) {
        throw "Pinned Auth0 fixture blob mismatch: expected $expectedFixtureBlob, got $actualBlob"
    }
    if (-not (Test-Path -LiteralPath $fixtureLauncher -PathType Leaf)) {
        throw "Auth0 loopback fixture launcher not found at $fixtureLauncher (stack #1876 before central execution)."
    }

    $python = (Get-Command python.exe -ErrorAction Stop).Source
    $fixtureProcess = Start-Process -FilePath $python `
        -ArgumentList @("-u", ('"' + $fixtureLauncher + '"'), ('"' + $FixtureSourcePath + '"')) `
        -PassThru -NoNewWindow `
        -RedirectStandardOutput (Join-Path $tempRoot "fixture.stdout") `
        -RedirectStandardError (Join-Path $tempRoot "fixture.stderr")

    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        if ($fixtureProcess.HasExited) { throw "Local Auth0 fixture exited before ready." }
        try {
            $resp = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:3796/" -NoProxy -TimeoutSec 2
            if ($resp.StatusCode -eq 200) { $ready = $true; break }
        } catch {
            Start-Sleep -Seconds 1
        }
    }
    if (-not $ready) { throw "Local Auth0 fixture did not become ready on 127.0.0.1:3796." }

    $env:NO_PROXY = "127.0.0.1,localhost"
    & (Join-Path $bin "initdb.exe") -D $dataDir -U postgres -A trust --encoding=UTF8 --no-locale | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "initdb failed." }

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
    if ($LASTEXITCODE -ne 0) { throw "wrappers central smoke.sql failed." }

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
    if ($null -ne $fixtureProcess) {
        try {
            if (-not $fixtureProcess.HasExited) {
                $fixtureProcess.Kill()
                $fixtureProcess.WaitForExit(10000) | Out-Null
            }
        } finally {
            $fixtureProcess.Dispose()
        }
    }
    if ($serverStarted -and (Test-Path -LiteralPath (Join-Path $dataDir "postmaster.pid"))) {
        & (Join-Path $bin "pg_ctl.exe") -D $dataDir -m fast -w stop | Out-Host
    }
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
