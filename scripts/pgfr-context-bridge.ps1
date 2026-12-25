# Typed noncredential bridge for Private pgfr smoke only. Do not change the common allowlist.
function Get-PgfrContextSelectors {
    [ordered]@{
        RUNNER_OS =          @{ Value = 'Windows'; Alias = 'PGFR_CTX_OS'; Safe = '^(Windows|Linux|macOS)$' }
        GITHUB_REPOSITORY =  @{ Value = 'pgextwin/pgextwin-build-staging'; Alias = 'PGFR_CTX_REPO'; Safe = '^[A-Za-z0-9_.-]{1,50}/[A-Za-z0-9_.-]{1,100}$' }
        GITHUB_REF =         @{ Value = 'refs/heads/rehearsal/pgfr-locked-v1'; Alias = 'PGFR_CTX_REF'; Safe = '^refs/(heads|tags|pull)/[A-Za-z0-9_./-]{1,120}$' }
        GITHUB_RUN_ATTEMPT = @{ Value = '1'; Alias = 'PGFR_CTX_ATTEMPT'; Safe = '^[0-9]{1,6}$' }
        GITHUB_EVENT_NAME =  @{ Value = 'workflow_dispatch'; Alias = 'PGFR_CTX_EVENT'; Safe = '^(workflow_dispatch|workflow_call|push|pull_request|pull_request_target|issue_comment|schedule|workflow_run|repository_dispatch)$' }
    }
}
function Assert-PgfrSmokeContext {
    [CmdletBinding()]
    param([ValidateSet('workflow','isolated-smoke')][string]$Layer)
    $selectors = Get-PgfrContextSelectors
    $bad = [Collections.Generic.List[string]]::new()
    foreach ($name in $selectors.Keys) {
        $rule = $selectors[$name]
        $readName = if ($Layer -ceq 'workflow') { $name } else { $rule.Alias }
        $actual = [Environment]::GetEnvironmentVariable($readName, 'Process')
        $actualDisplay = if ([string]::IsNullOrEmpty($actual)) { '<unset>' }
            elseif ($actual -match $rule.Safe -and $actual -cnotmatch '(?i)(ghp_|github_pat_|gho_|ghu_|ghs_|ghr_)') { $actual }
            else { '<unexpected value withheld>' }
        $ok = [string]::Equals($actual, $rule.Value, [StringComparison]::Ordinal)
        Write-Host ("PGFR_SMOKE_CONTEXT layer={0} name={1} expected={2} actual={3} match={4}" -f $Layer,$name,$rule.Value,$actualDisplay,$ok)
        if (-not $ok) { $bad.Add($name) }
    }
    if ($bad.Count -ne 0) { throw "Unexpected Private smoke context ($Layer): $($bad -join ', ')" }
}
function New-PgfrIsolatedSmokeInputs {
    [CmdletBinding()]
    param([string]$ExtensionName,[int]$PostgreSqlMajor,[string]$BuildMode,[string]$ReusableWorkflow,[string]$PackagingRepository)
    if ($ExtensionName -cnotin @('pgfr_record','pgfr_analyze') -or $PostgreSqlMajor -notin @(15,16,17,18) -or
        $BuildMode -cne 'normal' -or $ReusableWorkflow -cne '.github/workflows/fleet-rehearsal.yml' -or
        $PackagingRepository -cne 'pgextwin/pgextwin-build-staging') {
        throw 'Private pgfr context bridge requested outside fixed rehearsal lane'
    }
    Assert-PgfrSmokeContext -Layer workflow
    $rt = [Environment]::GetEnvironmentVariable('RUNNER_TEMP','Process')
    if ([string]::IsNullOrEmpty($rt) -or -not [IO.Path]::IsPathFullyQualified($rt)) { throw 'Private pgfr workflow stage root missing' }
    $stage = Get-Item -LiteralPath (Join-Path $rt 'pgfr-cron-lane')
    $meta = Get-Item -LiteralPath (Join-Path $stage.FullName 'PGCRON-DEPENDENCY.json')
    if (-not $stage.PSIsContainer -or $meta.PSIsContainer -or
        ($stage.Attributes -band [IO.FileAttributes]::ReparsePoint) -or ($meta.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Private pgfr stage must be the literal verified stage and metadata file'
    }
    $out = [ordered]@{}
    $selectors = Get-PgfrContextSelectors
    foreach ($name in $selectors.Keys) {
        $out[$selectors[$name].Alias] = [Environment]::GetEnvironmentVariable($name,'Process')
    }
    # Pass a single verified lane path, not a general RUNNER_TEMP allowance.
    $out['PGFR_CRON_STAGE'] = $stage.FullName
    return $out
}
