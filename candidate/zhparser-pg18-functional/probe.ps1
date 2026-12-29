[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet(18)][int]$PgMajor,
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)

function Assert-Exit([string]$What) {
    if ($LASTEXITCODE -ne 0) { throw "$What exited $LASTEXITCODE" }
}
function Sha([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$fixedContract = '841a928bec8c6b9e29b6ba10d09eb9283d6910cf'
$fixedBuilderBlob = 'b763df7ab765974c5bf56cef138746dd9709fd15'
$source = Join-Path $repo 'contract-source'
$srcCandidate = Join-Path $source 'candidate\zhparser-central-win32'
$baseCandidate = Join-Path $repo 'candidate\zhparser-central-win32'
$baselineWork = Join-Path $env:RUNNER_TEMP 'zhparser-candidate-work'
$scratch = Join-Path $env:RUNNER_TEMP 'zhparser-pg18-functional'
$receiptPath = Join-Path $env:RUNNER_TEMP 'zhparser-pg18-functional-receipt.json'
$receipt = [ordered]@{
    status='HOLD'; phase='preflight'; candidateOnly=$true; head=$ExpectedCommit; pgMajor=$PgMajor
    baseline='2c026c66df22a2687802425042375a70486238a9'; contractCommit=$fixedContract
    inputBlobsMatched=0; builderBlob=$fixedBuilderBlob; contractValidated=$false
    scenarios=@(); baselineSmokeChecks=0; functionalSmokePassed=$false
    sdkSha256=$null; sdkBytes=$null; postgresql=$null
    upstreamCommit=$null; scwsCommit=$null; scwsLinkage=$null
    dictSha256=$null; rulesSha256=$null; dllSha256=$null; zipSha256=$null; zipBytes=$null
    zipEntries=0; placedFiles=0; cleanup=$false; originalUpload=$false; formalRedistribution=$false
}
$createdDirs = @()
$problem = ''
try {
    $head = (& git -C $repo rev-parse HEAD).Trim()
    Assert-Exit 'candidate HEAD'
    if ($head -cne $ExpectedCommit -or
        $env:GITHUB_SHA -cne $ExpectedCommit -or
        $env:GITHUB_REPOSITORY -cne 'pgextwin/pgextwin-build-staging') { throw 'Candidate HEAD mismatch' }
    $builder = Join-Path $repo 'extensions\zhparser\build-candidate.ps1'
    $builderBlob = (& git -C $repo rev-parse 'HEAD:extensions/zhparser/build-candidate.ps1').Trim()
    Assert-Exit 'builder blob'
    if ($builderBlob -cne $fixedBuilderBlob) { throw 'PG18 successful builder changed' }

    $contractHead = (& git -C $source rev-parse HEAD).Trim()
    Assert-Exit 'contract HEAD'
    if ($contractHead -cne $fixedContract) { throw 'Contract source HEAD mismatch' }
    $pins = [ordered]@{
        'candidate/zhparser-central-win32/adapter.ps1'='58372561210f4eb14ff092974531b3a2364887da'
        'candidate/zhparser-central-win32/extension.template.json'='54008e851ec6fba33f3907a69877d34cfbd2acbc'
        'candidate/zhparser-central-win32/tests/smoke-test.ps1'='707cfef8539807b8aec93cd061d0c527b267c97e'
        'candidate/zhparser-central-win32/tests/smoke.sql'='797f9536a9918107b6b90e816f9ae90090d7f382'
        'candidate/zhparser-central-win32/tests/test-contract.json'='24962fbe93ece5e4d444737f350fa244fccece02'
        'scripts/validate-test-contract.py'='9ec17b66993a6cc581b46669ef5b7ade8a2072dc'
        'schema/test-contract.schema.json'='dcd60a4a9e94978ca0714314b38b603e4a1d8da1'
    }
    foreach ($rel in $pins.Keys) {
        $blob = (& git -C $source hash-object --no-filters -- $rel).Trim()
        Assert-Exit "contract input $rel"
        if ($blob -cne $pins[$rel]) { throw "Contract input blob mismatch: $rel" }
        $receipt.inputBlobsMatched++
    }
    # Adapter resolves the existing PG18 builder relative to its two-level path.
    foreach ($dir in @($baseCandidate,$scratch,$baselineWork)) {
        if (Test-Path -LiteralPath $dir) { throw "Unexpected existing scratch path: $dir" }
    }
    $createdDirs += $baseCandidate
    Copy-Item -LiteralPath $srcCandidate -Destination $baseCandidate -Recurse
    # #1877 expects a loose DLL in dist; #1782 emits a ZIP only (Run 52416181841).
    # Apply only this output-path correction to the already blob-verified scratch adapter.
    $adapterPath = Join-Path $baseCandidate 'adapter.ps1'
    $adapterText = [IO.File]::ReadAllText($adapterPath)
    $oldAdapterOutput = @'
$builtDll = Get-ChildItem -LiteralPath $scratchDist -Filter "zhparser.dll" -Recurse | Select-Object -First 1
if ($null -eq $builtDll) {
    throw "Expected zhparser.dll not produced under $scratchDist"
}
Copy-Item -LiteralPath $builtDll.FullName -Destination (Join-Path $releaseDir "zhparser.dll") -Force
'@
    $newAdapterOutput = @'
$buildInfo = Get-Content -LiteralPath (Join-Path $scratchDist 'build-info.json') -Raw | ConvertFrom-Json
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::OpenRead((Join-Path $scratchDist $buildInfo.zip))
try {
    $members = @($archive.Entries | Where-Object { $_.FullName.Replace('\','/') -ceq 'lib/zhparser.dll' })
    if ($members.Count -ne 1) { throw 'Expected one lib/zhparser.dll in candidate ZIP' }
    $member = $members[0]
    [IO.Compression.ZipFileExtensions]::ExtractToFile($member, (Join-Path $releaseDir 'zhparser.dll'), $true)
} finally { $archive.Dispose() }
'@
    # The first checkout may use CRLF; the later fixed adapter checkout is byte-exact LF.
    $oldAdapterOutput = $oldAdapterOutput.Replace("`r`n", "`n")
    $newAdapterOutput = $newAdapterOutput.Replace("`r`n", "`n")
    $start = $adapterText.IndexOf($oldAdapterOutput, [StringComparison]::Ordinal)
    if ($start -lt 0 -or $start -ne $adapterText.LastIndexOf($oldAdapterOutput, [StringComparison]::Ordinal)) {
        throw 'Unexpected fixed adapter output preimage'
    }
    [IO.File]::WriteAllText($adapterPath, $adapterText.Replace($oldAdapterOutput, $newAdapterOutput), [Text.UTF8Encoding]::new($false))
    $createdDirs += $scratch
    New-Item -Path $scratch -ItemType Directory | Out-Null

    $receipt.phase = 'test-contract'
    $templatePath = Join-Path $baseCandidate 'extension.template.json'
    $contractPath = Join-Path $baseCandidate 'tests\test-contract.json'
    $template = Get-Content -LiteralPath $templatePath -Raw | ConvertFrom-Json
    $contract = Get-Content -LiteralPath $contractPath -Raw | ConvertFrom-Json
    & python -m pip install --disable-pip-version-check 'jsonschema==4.25.1'
    Assert-Exit 'Test Contract validator dependency'
    & python (Join-Path $source 'scripts\validate-test-contract.py') `
        --schema (Join-Path $source 'schema\test-contract.schema.json') `
        --contract $contractPath --extension-config $templatePath --repository-root $baseCandidate
    Assert-Exit 'Test Contract v2'
    $receipt.contractValidated = $true

    $receipt.phase = 'sdk'
    # Same measured EDB PG18.7 binary pin as the prior native PG18 success (#1811).
    $file = 'postgresql-18.7-4-windows-x64-binaries.zip'
    $archive = Join-Path $scratch $file
    Invoke-WebRequest -Uri ("https://get.enterprisedb.com/postgresql/" + $file) -OutFile $archive -TimeoutSec 300
    $receipt.sdkSha256 = Sha $archive
    $receipt.sdkBytes = (Get-Item -LiteralPath $archive).Length
    if ($receipt.sdkSha256 -cne 'c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347') { throw 'SDK SHA mismatch' }
    $edb = Join-Path $scratch 'edb'
    Expand-Archive -LiteralPath $archive -DestinationPath $edb
    $pg = Join-Path $edb 'pgsql'
    $receipt.postgresql = (& (Join-Path $pg 'bin\pg_config.exe') --version).Trim()
    Assert-Exit 'SDK version'
    if ($receipt.postgresql -cne 'PostgreSQL 18.7') { throw 'SDK version mismatch' }

    $receipt.phase = 'adapter'
    $out = Join-Path $scratch 'output'
    New-Item -Path $out -ItemType Directory | Out-Null
    $env:ZHPARSER_SCWS_DIR = Join-Path $repo 'upstream-scws'
    $createdDirs += $baselineWork
    & (Join-Path $baseCandidate 'adapter.ps1') -PgRoot $pg -UpstreamDir (Join-Path $repo 'upstream') -BuildOutputDir $out -PostgreSqlMajor $PgMajor
    $dist = Join-Path $out 'candidate-dist'
    $b = Get-Content -LiteralPath (Join-Path $dist 'build-info.json') -Raw | ConvertFrom-Json
    $zip = Get-Item -LiteralPath (Join-Path $dist $b.zip)
    $receipt.zipSha256 = Sha $zip.FullName
    $receipt.zipBytes = $zip.Length
    if ($receipt.zipSha256 -cne $b.zipSha256 -or $zip.Length -le 0 -or
        $b.postgresqlMajor -ne $PgMajor -or $b.smokeChecksTrue -ne 8 -or $b.scwsLinkage -cne 'static' -or
        (Sha (Join-Path $out 'Release\zhparser.dll')) -cne $b.dllSha256) { throw 'Existing adapter/build readback mismatch' }
    $receipt.baselineSmokeChecks = $b.smokeChecksTrue
    $receipt.upstreamCommit = $b.upstreamCommit
    $receipt.scwsCommit = $b.scwsCommit
    $receipt.scwsLinkage = $b.scwsLinkage
    $receipt.dictSha256 = $b.dictXdbSha256
    $receipt.rulesSha256 = $b.rulesIniSha256
    $receipt.dllSha256 = $b.dllSha256
    $receipt.zipEntries = @($b.zipEntries).Count

    $receipt.phase = 'placement'
    $package = Join-Path $scratch 'package'
    Expand-Archive -LiteralPath $zip.FullName -DestinationPath $package
    # Use the existing template destinations for both zip presence and installation.
    foreach ($item in $template.packaging.files) {
        $dest = $item.destination
        if ($dest.Contains('{fileName}')) {
            $filter = Split-Path -Leaf $item.path
            $folder = Join-Path $package (Split-Path -Parent $dest)
            $matches = @(Get-ChildItem -LiteralPath $folder -Filter $filter -File)
        } else {
            $matches = @(Get-Item -LiteralPath (Join-Path $package $dest))
        }
        if ($matches.Count -eq 0) { throw "Template destination missing: $dest" }
        foreach ($member in $matches) {
            $relative = $dest.Replace('{fileName}', $member.Name)
            if ($relative -cnotin $b.zipEntries) { throw "Package readback missing: $relative" }
            if ('install' -in $item.targets) {
                if ($item.source -ceq 'buildOutput') {
                    $origin = Join-Path $out $item.path
                } elseif ($item.source -ceq 'upstream') {
                    $upstreamPath = if ($item.path.Contains('*')) { $member.Name } else { $item.path }
                    $origin = Join-Path (Join-Path $repo 'upstream') $upstreamPath
                } else { throw "Unexpected install source: $($item.source)" }
                $hash = Sha $origin
                if ((Sha $member.FullName) -cne $hash) { throw "Package source mismatch: $relative" }
                $target = Join-Path $pg $relative
                New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
                Copy-Item -LiteralPath $member.FullName -Destination $target -Force
                if ((Sha $target) -cne $hash) { throw "Placement mismatch: $relative" }
                $receipt.placedFiles++
            }
        }
    }

    $receipt.phase = 'functional-runtime'
    $data = Join-Path $scratch 'functional-data'
    $log = Join-Path $scratch 'functional-postgres.log'
    $bin = Join-Path $pg 'bin'
    $port = 15589
    & (Join-Path $bin 'initdb.exe') -D $data -U postgres --auth=trust -E UTF8 --no-instructions
    Assert-Exit 'functional initdb'
    $previousUser = $env:PGUSER
    $previousEncoding = $env:PGCLIENTENCODING
    $env:PGUSER = 'postgres'
    $env:PGCLIENTENCODING = 'UTF8'
    try {
        & (Join-Path $bin 'pg_ctl.exe') -D $data -l $log -o "-p $port -c listen_addresses=127.0.0.1" -w start
        Assert-Exit 'functional pg_ctl start'
        # Run the exact #1877 contract driver and SQL, separately from baseline smoke.
        & (Join-Path $baseCandidate $contract.smokeTest.script) -PgRoot $pg -Port $port -Database 'postgres'
        $receipt.functionalSmokePassed = $true
        $receipt.scenarios = @($contract.functionalScenarios | ForEach-Object { $_.id })
    } finally {
        $env:PGUSER = $previousUser
        $env:PGCLIENTENCODING = $previousEncoding
        if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) {
            & (Join-Path $bin 'pg_ctl.exe') -D $data -m fast -w stop
            Assert-Exit 'functional pg_ctl stop'
        }
    }
    $receipt.phase='complete'
    $receipt.status='PASS'
} catch {
    $problem = $_.Exception.Message
    $receipt.reason = $problem
    Write-Warning "$($receipt.phase): $problem"
} finally {
    try {
        foreach ($dir in $createdDirs) {
            if (Test-Path -LiteralPath $dir) { Remove-Item -LiteralPath $dir -Recurse -Force }
        }
        $receipt.cleanup = (@($createdDirs | Where-Object { Test-Path -LiteralPath $_ }).Count -eq 0)
    } catch {
        $receipt.cleanup = $false
        $receipt.status = 'HOLD'
        $receipt.reason = $_.Exception.Message
    }
    $receipt | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $receiptPath -Encoding utf8NoBOM
}
if ($receipt.status -cne 'PASS' -or -not $receipt.cleanup) { throw 'zhparser functional contract candidate failed' }
