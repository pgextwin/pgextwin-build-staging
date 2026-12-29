#Requires -Version 7.0
[CmdletBinding()]
param(
 [Parameter(Mandatory)][string]$PgRoot,
 [Parameter(Mandatory)][int]$PgPort,
 [Parameter(Mandatory)][int]$PostgreSqlMajor
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ($PostgreSqlMajor -ne 18) {throw 'PG18 candidate only'}
$bindir=Join-Path $PgRoot 'bin'
$v=(& (Join-Path $bindir 'pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $v -cne 'PostgreSQL 18.7') {throw 'Wrong PG18 host'}
$c=Get-Content -LiteralPath (Join-Path $PSScriptRoot '../input.json') -Raw | ConvertFrom-Json
$work=[IO.Directory]::CreateTempSubdirectory('pgauditlogtofile-central-smoke-').FullName
$lockData=Join-Path $work 'pgauditlogtofile-lock-measure/data'
function Assert-LastExit([string]$What) {
 if ($LASTEXITCODE -ne 0) {throw "$What failed with exit code $LASTEXITCODE"}
}
try {
# Existing #1761 disposable cluster/SQL/compression smoke body, unchanged
# assertions; only the runner-owned scratch and supplied PG port differ.
$dataDir = Join-Path $work 'data'
$logFile = Join-Path $work 'postgres.log'
$port = $PgPort
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
Assert-LastExit 'initdb'

function Start-SmokeCluster([string]$LogFilename, [string]$Compression) {
    $opts = "-p $port -c listen_addresses=127.0.0.1 " +
            "-c shared_preload_libraries=pgauditlogtofile " +
            "-c pgaudit.log_directory=auditlog " +
            "-c pgaudit.log_filename=$LogFilename " +
            "-c pgaudit.log_compression=$Compression"
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o $opts -w -t 45 start
    Assert-LastExit "pg_ctl start ($Compression)"
}
function Stop-SmokeCluster {
    & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w -t 45 stop
    Assert-LastExit 'pg_ctl stop'
}
function Invoke-SmokeSql([string]$SqlFile) {
    $output = @(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres `
        -v ON_ERROR_STOP=1 -At -f $SqlFile 2>&1)
    $exit = $LASTEXITCODE
    $output | ForEach-Object { Write-Host $_ }
    if ($exit -ne 0) { throw "psql smoke failed with exit code $exit ($SqlFile)" }
    return $output
}

$smokeOutput = @()
try {
    Start-SmokeCluster 'audit-smoke.log' 'off'
    try {
        $smokeOutput = Invoke-SmokeSql (Join-Path $PSScriptRoot 'smoke.sql')
    } finally {
        Stop-SmokeCluster
    }

    # One restart per compression mode; check the audit file magic.
    $raiseSql = Join-Path $work 'raise-audit.sql'
    [IO.File]::WriteAllText($raiseSql,
        "DO `$`$ BEGIN RAISE LOG 'AUDIT: SESSION,1,1,READ,SELECT,,,SELECT 1,<not logged>'; END `$`$;`n",
        [Text.UTF8Encoding]::new($false))
    $compressionChecks = @(
        @{ Mode = 'gzip'; Ext = 'gz';  Magic = @(0x1F, 0x8B) },
        @{ Mode = 'lz4';  Ext = 'lz4'; Magic = @(0x04, 0x22, 0x4D, 0x18) },
        @{ Mode = 'zstd'; Ext = 'zst'; Magic = @(0x28, 0xB5, 0x2F, 0xFD) }
    )
    foreach ($check in $compressionChecks) {
        Start-SmokeCluster "audit-smoke-$($check.Mode).log" $check.Mode
        try {
            [void](Invoke-SmokeSql $raiseSql)
        } finally {
            Stop-SmokeCluster
        }
        $auditFile = Join-Path $dataDir "auditlog\audit-smoke-$($check.Mode).log.$($check.Ext)"
        if (-not (Test-Path -LiteralPath $auditFile)) {
            throw "Compressed audit file not created: $auditFile"
        }
        $bytes = [IO.File]::ReadAllBytes($auditFile)
        if ($bytes.Length -le $check.Magic.Count) {
            throw "Compressed audit file too small: $auditFile ($($bytes.Length) bytes)"
        }
        for ($i = 0; $i -lt $check.Magic.Count; $i++) {
            if ($bytes[$i] -ne $check.Magic[$i]) {
                throw "Compressed audit file magic mismatch for $($check.Mode): $auditFile"
            }
        }
        Write-Host "Compression smoke $($check.Mode): $($bytes.Length) bytes, magic verified"
        $smokeOutput += "compression_$($check.Mode)=true"
    }
} finally {
    if (Test-Path -LiteralPath $logFile) {
        Write-Host '--- postgres.log (tail) ---'
        Get-Content -LiteralPath $logFile -Tail 30 | ForEach-Object { Write-Host $_ }
    }
}
$smokeText = $smokeOutput -join "`n"
$smokeChecks = @('extversion=1.8', 'guc_log_directory=auditlog',
                 'guc_log_filename=audit-smoke.log', 'guc_log_format=csv',
                 'guc_log_compression=off', 'audit_file_exists=true',
                 'audit_file_has_session=true', 'audit_file_has_select=true',
                 'compression_gzip=true', 'compression_lz4=true',
                 'compression_zstd=true')
foreach ($check in $smokeChecks) {
    if ($smokeText -notmatch [regex]::Escape($check)) { throw "Smoke check missing/false: $check" }
}
Write-Host "Smoke: all $($smokeChecks.Count) checks true"


$checks=@()
foreach ($marker in $c.smokeMarkers) {
 if (@($smokeOutput | Where-Object {$_ -ceq $marker}).Count -ne 1) {throw "Existing smoke marker missing/false: $marker"}
 $checks+=($marker.Split('=')[0].Replace('_','-'))
}
if ($checks.Count -ne 11 -or (Compare-Object $checks @($c.functionalAssertions) -CaseSensitive)) {throw 'Existing smoke assertion roster differs'}
$workerStartObserved=Test-Path -LiteralPath $logFile
if ($workerStartObserved) { $workerStartObserved=[bool](Select-String -LiteralPath $logFile -SimpleMatch 'pgauditlogtofile worker started' -Quiet) }
# Existing observational lock/ACL probe; its boolean results are measured,
# not converted into new conditions. Do not publish local account/path strings.
$oldTemp=$env:RUNNER_TEMP
try {
 $env:RUNNER_TEMP=$work
 & (Join-Path $PSScriptRoot 'measure-lock.ps1') -PgRoot $PgRoot -DistDir $work
} finally { $env:RUNNER_TEMP=$oldTemp }
$lockLines=@(Get-Content -LiteralPath (Join-Path $work 'lock-measure.txt'))
$lockObserved=[ordered]@{ownerPresent=[bool](@($lockLines | Where-Object {$_ -match '^owner=.+$'}).Count);aclEntries=@($lockLines | Where-Object {$_ -match '^ace='}).Count}
foreach ($label in @('external_read_shared','external_write_exclusive','external_rename','external_delete','server_write_after_probes','after_stop_readable','after_stop_has_audit')) {
 $matching=@($lockLines | Where-Object {$_ -match ('^'+$label+'=(?:true|false)(?: |$)')})
 $lockObserved[$label]=if ($matching.Count -eq 1) {([regex]::Match($matching[0],'=([^ ]+)').Groups[1].Value -ieq 'true')} else {$null}
}
$lockObserved.realPgAuditCombined=$false
if (!(Test-Path -LiteralPath (Join-Path $lockData 'postmaster.pid'))) {
 Remove-Item -LiteralPath (Split-Path -Parent $lockData) -Recurse -Force
}
$lockScratchRemoved=!(Test-Path -LiteralPath (Split-Path -Parent $lockData))
} finally {
 foreach ($owned in @((Join-Path $work 'data'),$lockData)) {
  if (Test-Path -LiteralPath (Join-Path $owned 'postmaster.pid')) {
   & (Join-Path $bindir 'pg_ctl.exe') -D $owned -m fast -w -t 45 stop | Out-Host
   Assert-LastExit 'owned scratch pg_ctl stop'
  }
 }
 if (!(Test-Path -LiteralPath (Join-Path $work 'data/postmaster.pid')) -and !(Test-Path -LiteralPath (Join-Path $lockData 'postmaster.pid'))) {
  Remove-Item -LiteralPath $work -Recurse -Force
 }
}
[ordered]@{status='pass';pgMajor=18;functionalAssertions=$checks;pgScratchRemoved=(!(Test-Path -LiteralPath $work));serverStopped=(!(Test-Path -LiteralPath (Join-Path $work 'data/postmaster.pid')));loopbackOnly=$true;compressionModes=@('gzip','lz4','zstd');workerStartObserved=$workerStartObserved;realPgAuditCombined=$false;lockScratchRemoved=$lockScratchRemoved;lockObserved=$lockObserved} |
 ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $PSScriptRoot '../build/pgauditlogtofile-functional.json') -Encoding utf8NoBOM
