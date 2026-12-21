# Typed noncredential bridge for only the Private timeseries F07 rehearsal.
function Get-F07Contexts {
    [ordered]@{
        RUNNER_OS = 'Windows'
        GITHUB_REPOSITORY = 'pgextwin/pgextwin-build-staging'
        GITHUB_REF = 'refs/heads/rehearsal/f07-timeseries-v1'
        GITHUB_RUN_ATTEMPT = '1'
        GITHUB_EVENT_NAME = 'workflow_dispatch'
    }
}
function Assert-F07IsolatedContext {
    $values = Get-F07Contexts
    foreach ($key in $values.Keys) {
        if ([Environment]::GetEnvironmentVariable("F07_CTX_$key",'Process') -cne $values[$key]) {
            throw "Wrong isolated F07 context selector: $key"
        }
    }
}
function New-F07TimeseriesInputs {
    param([string]$ExtensionName,[int]$PostgreSqlMajor,[string]$BuildMode,[string]$ReusableWorkflow,[string]$PackagingRepository)
    if ($ExtensionName -cne 'timeseries' -or $PostgreSqlMajor -notin @(15,16,17,18) -or $BuildMode -cne 'normal' -or
        $ReusableWorkflow -cne '.github/workflows/fleet-rehearsal.yml' -or $PackagingRepository -cne 'pgextwin/pgextwin-build-staging') {
        throw 'F07 stage bridge is restricted to its explicit Private timeseries lane'
    }
    $values = Get-F07Contexts
    $out = [ordered]@{}
    foreach ($key in $values.Keys) {
        if ([Environment]::GetEnvironmentVariable($key,'Process') -cne $values[$key]) { throw "Wrong F07 outer context selector: $key" }
        $out["F07_CTX_$key"] = $values[$key]
    }
    if ($env:F07_LOCK_SHA -cnotmatch '^[a-f0-9]{64}$' -or -not [IO.Path]::IsPathFullyQualified($env:RUNNER_TEMP)) {
        throw 'F07 requires verified stage and dependency lock'
    }
    $stage = Get-Item -LiteralPath (Join-Path $env:RUNNER_TEMP 'f07-timeseries-lane')
    $manifest = Get-Item -LiteralPath (Join-Path $stage.FullName 'F07-DEPENDENCIES.json')
    if (-not $stage.PSIsContainer -or $manifest.PSIsContainer -or
        ($stage.Attributes -band [IO.FileAttributes]::ReparsePoint) -or ($manifest.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'F07 requires its literal stage and evidence file, without links'
    }
    $out.F07_VERIFIED_STAGE = $stage.FullName
    $out.F07_VERIFIED_LOCK = $env:F07_LOCK_SHA
    return $out
}
