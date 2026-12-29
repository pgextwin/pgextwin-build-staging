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
$baseCandidate = Join-Path $repo 'candidate\zhparser-central-win32'
$scratch = Join-Path $env:RUNNER_TEMP 'zhparser-pg18-functional'
$baselineWork = Join-Path $scratch 'zhparser-candidate-work'
$receiptPath = Join-Path $env:RUNNER_TEMP 'zhparser-pg18-functional-receipt.json'
$receipt = [ordered]@{
    status='HOLD'; phase='preflight'; candidateOnly=$true; head=$ExpectedCommit; pgMajor=$PgMajor
    baseline='2c026c66df22a2687802425042375a70486238a9'; contractCommit=$fixedContract
    inputBlobsMatched=0; staticBlobsMatched=0; builderBlob=$fixedBuilderBlob; contractValidated=$false
    k4VerifiedLicenses=0; k4PackagedLicenses=0; k4Licenses=@()
    centralResolverUsed=$false; centralRejectedCases=@(); centralPackage=$null; centralProductionApplied=$false
    commonBoundaryBlob='6c85c00d5ae879c0b7b33841d3126a5dd0839c31'; commonAdapterExecuted=$false; commonSmokeExecuted=$false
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
        'scripts/verify-license-bytes.py'='3673db972d2f7b3bac68846b700371e34de62303'
    }
    foreach ($rel in $pins.Keys) {
        $blob = (& git -C $source hash-object --no-filters -- $rel).Trim()
        Assert-Exit "contract input $rel"
        if ($blob -cne $pins[$rel]) { throw "Contract input blob mismatch: $rel" }
        $receipt.inputBlobsMatched++
    }
    # Static candidate is the successful adapter correction, not a runtime source rewrite.
    $staticPins = [ordered]@{
        'candidate/zhparser-central-win32/adapter.ps1'='2f763c1f99b202bb7b96f4578d09a965dca8b092'
        'candidate/zhparser-central-win32/extension.template.json'='b6447ad36d5d12a410a523720c06d37d51417a72'
        'candidate/zhparser-central-win32/license-inputs.json'='645e306a6845f0778e54b2c24efd9d7165337c79'
        'candidate/zhparser-central-win32/tests/smoke-test.ps1'='c4e2239238346503e5c5850635a9f021749a90d0'
        'candidate/zhparser-central-win32/tests/smoke.sql'='797f9536a9918107b6b90e816f9ae90090d7f382'
        'candidate/zhparser-central-win32/tests/test-contract.json'='24962fbe93ece5e4d444737f350fa244fccece02'
        'candidate/zhparser-central-win32/licenses/LICENSE'='047740bda63daaa3dd99a4a8e984516bb9cd244d'
        'candidate/zhparser-central-win32/licenses/scws-COPYING'='cca9b78e8fe847ce212879872bd244b345666292'
        'candidate/zhparser-central-win32/licenses/THIRD-PARTY-NOTICES.md'='c46826d9db390daff1c0ba5beb791046085fb3a3'
    }
    foreach ($rel in $staticPins.Keys) {
        $blob = (& git -C $repo rev-parse "HEAD:$rel").Trim()
        Assert-Exit "static input $rel"
        if ($blob -cne $staticPins[$rel]) { throw "Static input blob mismatch: $rel" }
        $receipt.staticBlobsMatched++
    }
    foreach ($dir in @($scratch,$baselineWork)) {
        if (Test-Path -LiteralPath $dir) { throw "Unexpected existing scratch path: $dir" }
    }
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

    $receipt.phase = 'k4-license'
    $licenseEvidence = Get-Content -LiteralPath (Join-Path $baseCandidate 'license-inputs.json') -Raw | ConvertFrom-Json
    # K4 supports one upstream checkout. The SCWS source is independently
    # byte-verified against its fixed public checkout, then a packaging pin.
    foreach ($licenseInput in $licenseEvidence.inputs) {
        $repoPath = 'candidate/zhparser-central-win32/' + $licenseInput.repositoryPath
        $blob = (& git -C $repo rev-parse "HEAD:$repoPath").Trim()
        Assert-Exit "packaging license blob $repoPath"
        if ($blob -cne $licenseInput.sourceGitBlob) { throw "License source blob mismatch: $repoPath" }
        if ($licenseInput.sourceRepository -ceq 'hightman/scws' -or $licenseInput.sourceRepository -ceq 'amutu/zhparser') {
            $upstreamRoot = if ($licenseInput.sourceRepository -ceq 'hightman/scws') {
                Join-Path $repo 'upstream-scws'
            } else { Join-Path $repo 'upstream' }
            $sourceHead = (& git -C $upstreamRoot rev-parse HEAD).Trim()
            Assert-Exit 'license upstream HEAD'
            $upstreamBlob = (& git -C $upstreamRoot hash-object --no-filters -- $licenseInput.sourcePath).Trim()
            Assert-Exit 'license upstream blob'
            $sourcePath = Join-Path $upstreamRoot $licenseInput.sourcePath
            if ($sourceHead -cne $licenseInput.sourceCommit -or $upstreamBlob -cne $licenseInput.sourceGitBlob -or
                (Sha $sourcePath) -cne $licenseInput.sha256 -or (Get-Item -LiteralPath $sourcePath).Length -ne $licenseInput.bytes) {
                throw "Upstream license source mismatch: $($licenseInput.sourceRepository)"
            }
        }
    }
    $k4Input = Join-Path $scratch 'license-pins.json'
    $k4Stage = Join-Path $scratch 'verified-licenses'
    $k4Output = Join-Path $scratch 'verified-blobs.json'
    $actualLicenseFiles = @((Get-Content -LiteralPath $templatePath -Raw | ConvertFrom-Json -AsHashtable).license.files)
    foreach ($entry in $actualLicenseFiles) {
        $entry.repositoryPath = 'candidate/zhparser-central-win32/' + $entry.repositoryPath
    }
    ConvertTo-Json -InputObject $actualLicenseFiles -Depth 5 | Set-Content -LiteralPath $k4Input -Encoding utf8NoBOM
    & python (Join-Path $source 'scripts\verify-license-bytes.py') `
        --license-files $k4Input --upstream-dir (Join-Path $repo 'upstream') --packaging-dir $repo `
        --stage-dir $k4Stage --verified-list $k4Output
    Assert-Exit 'Existing K4 license verification'
    $k4 = Get-Content -LiteralPath $k4Output -Raw | ConvertFrom-Json
    if ($k4.upstreamCommit -cne $template.upstream.commit -or $k4.packagingCommit -cne $ExpectedCommit -or
        @($k4.licenses).Count -ne @($licenseEvidence.inputs).Count) { throw 'K4 verified-list mismatch' }
    foreach ($licenseInput in $licenseEvidence.inputs) {
        $repoPath = 'candidate/zhparser-central-win32/' + $licenseInput.repositoryPath
        $verified = @($k4.licenses | Where-Object { $_.repositoryPath -ceq $repoPath })
        if ($verified.Count -ne 1 -or $verified[0].sha256 -cne $licenseInput.sha256 -or
            $verified[0].size -ne $licenseInput.bytes -or (Sha (Join-Path $k4Stage $repoPath)) -cne $licenseInput.sha256) {
            throw "K4 staged license mismatch: $repoPath"
        }
        $receipt.k4VerifiedLicenses++
    }
    $receipt.k4Licenses = @($k4.licenses)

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
    $createdDirs += $baselineWork
    $boundaryDriver = Join-Path $baseCandidate 'run_central_boundary_candidate.py'
    & python -B -X utf8 $boundaryDriver --phase adapter --owned-root $scratch --pg-root $pg `
        --upstream (Join-Path $repo 'upstream') --build-output $out
    Assert-Exit 'Common isolated adapter'
    $receipt.commonAdapterExecuted = $true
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

    $receipt.phase = 'central-resolver'
    $package = Join-Path $scratch 'package'
    Expand-Archive -LiteralPath $zip.FullName -DestinationPath $package
    . (Join-Path $repo 'scripts\windows-package.ps1')
    $centralMap = (Get-Content -LiteralPath $templatePath -Raw | ConvertFrom-Json -AsHashtable).packaging
    $centralMap.schemaVersion = 1
    $centralMap.distribution = $template.build.distribution
    $mapPath = Join-Path $scratch 'package-map.json'
    $centralMap | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $mapPath -Encoding utf8NoBOM
    $prefix = 'candidate/zhparser-central-win32/'
    $centralVerified = $k4 | ConvertTo-Json -Depth 8 | ConvertFrom-Json
    foreach ($verified in $centralVerified.licenses) {
        if (!$verified.repositoryPath.StartsWith($prefix, [StringComparison]::Ordinal)) { throw 'K4 path prefix mismatch' }
        $verified.repositoryPath = $verified.repositoryPath.Substring($prefix.Length)
    }
    $upstreamRoot = Join-Path $repo 'upstream'
    $matrix = @{
        upstreamCommit=$template.upstream.commit; upstreamRef=$template.upstream.ref
        upstreamVersion=$template.upstream.version; major=$PgMajor; minor=$receipt.postgresql
        chocolateyPackage=$null; chocolateyVersion=$null
    }
    $tokens = Get-PackageTokens $template.name $template.upstream.repository $matrix $upstreamRoot
    $resolve = @{
        MapPath=$mapPath; PackagingDir=$baseCandidate; UpstreamDir=$upstreamRoot
        BuildOutputDir=$out; LicenseStage=(Join-Path $k4Stage $prefix)
        VerifiedLicenses=$centralVerified; Tokens=$tokens; LicenseSourceStage=''
    }

    # Exercise the existing resolver's install rejection, not a second rule.
    $negative = @(
        @{name='unknown-path'; extension='zhparser'; destination='share/tsearch_data/unapproved.xdb'},
        @{name='nested-path'; extension='zhparser'; destination='share/tsearch_data/sub/dict.utf8.xdb'},
        @{name='case-variant'; extension='zhparser'; destination='share/tsearch_data/DICT.utf8.xdb'},
        @{name='other-extension-path'; extension='zhparser'; destination='share/tsearch_data/jieba.dict.utf8'},
        @{name='other-extension'; extension='pg_jieba'; destination='share/tsearch_data/dict.utf8.xdb'}
    )
    foreach ($case in $negative) {
        $badMap = Get-Content -LiteralPath $mapPath -Raw | ConvertFrom-Json -AsHashtable
        $dictRows = @($badMap.files | Where-Object { $_.destination -ceq 'share/tsearch_data/dict.utf8.xdb' })
        if ($dictRows.Count -ne 1) { throw 'Expected existing dict map row' }
        $dictRows[0].destination = $case.destination
        $badPath = Join-Path $scratch ('reject-' + $case.name + '.json')
        $badMap | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $badPath -Encoding utf8NoBOM
        $badTokens = @{} + $tokens
        $badTokens.extensionName = $case.extension
        $badResolve = @{} + $resolve
        $badResolve.MapPath = $badPath
        $badResolve.Tokens = $badTokens
        try {
            $null = Resolve-WindowsPackage @badResolve
            throw "Unexpected resolver acceptance: $($case.name)"
        } catch {
            if ($_.Exception.Message -cne "Invalid install destination '$($case.destination)'.") { throw }
            $receipt.centralRejectedCases += $case.name
        }
    }

    $plan = Resolve-WindowsPackage @resolve
    $receipt.centralResolverUsed = $true
    Copy-PackageFiles $plan $pg install
    $stage = Join-Path $scratch 'central-stage'
    $licenseList = Join-Path $scratch 'central-selected-licenses.json'
    Write-WindowsPackageStage $plan $stage $licenseList
    foreach ($member in $plan.files) {
        $relative = $member.destination
        # Byte compare the common resolver's source and placements to the existing
        # candidate producer package that already passed its original smoke.
        $hash = Sha $member.source
        if ((Sha (Join-Path $package $relative)) -cne $hash) { throw "Candidate producer/member mismatch: $relative" }
        if ('install' -in $member.targets) {
            if ((Sha (Join-Path $pg $relative)) -cne $hash) { throw "Central install readback mismatch: $relative" }
            $receipt.placedFiles++
        }
        if ('zip' -in $member.targets -and (Sha (Join-Path $stage $relative)) -cne $hash) {
            throw "Central stage readback mismatch: $relative"
        }
    }

    $receipt.phase = 'central-zip'
    $centralZip = Join-Path $scratch 'zhparser-pg18-central-candidate.zip'
    $centralResult = Join-Path $scratch 'central-zip-result.json'
    & python -B (Join-Path $PSScriptRoot 'central-zip-check.py') (Join-Path $repo 'scripts') `
        $stage $licenseList $centralZip $centralResult $template.upstream.commit $ExpectedCommit
    Assert-Exit 'Existing central ZIP writer and K4 readback'
    $receipt.centralPackage = Get-Content -LiteralPath $centralResult -Raw | ConvertFrom-Json
    if ($receipt.centralPackage.sha256 -cne (Sha $centralZip) -or
        $receipt.centralPackage.size -ne (Get-Item -LiteralPath $centralZip).Length) { throw 'Central ZIP identity mismatch' }
    $receipt.k4PackagedLicenses = $receipt.centralPackage.k4PackagedLicenses
    if ($receipt.k4PackagedLicenses -ne $receipt.k4VerifiedLicenses) { throw 'K4 license placement incomplete' }
    $receipt.phase = 'functional-runtime'
    $data = Join-Path $scratch 'functional-data'
    $log = Join-Path $scratch 'functional-postgres.log'
    $bin = Join-Path $pg 'bin'
    $port = 15589
    & (Join-Path $bin 'initdb.exe') -D $data -U postgres --auth=trust -E UTF8 --no-instructions
    Assert-Exit 'functional initdb'
    try {
        & (Join-Path $bin 'pg_ctl.exe') -D $data -l $log -o "-p $port -c listen_addresses=127.0.0.1" -w start
        Assert-Exit 'functional pg_ctl start'
        # Run the exact #1877 contract through the common three-argument test host.
        & python -B -X utf8 $boundaryDriver --phase smoke --owned-root $scratch --pg-root $pg --pg-port $port
        Assert-Exit 'Common isolated functional smoke'
        $receipt.commonSmokeExecuted = $true
        $receipt.functionalSmokePassed = $true
        $receipt.scenarios = @($contract.functionalScenarios | ForEach-Object { $_.id })
    } finally {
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
