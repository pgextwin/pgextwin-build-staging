# Candidate-only direct central entry readback. The full release driver is never invoked.
Set-StrictMode -Version Latest

function Start-GraphqlCentralEntry {
    param([string]$BuildInfraDir,[string]$UpstreamDir,[string]$OwnedRoot)
    $ErrorActionPreference='Stop'
    $central=$PSScriptRoot
    $repo=(Resolve-Path (Join-Path $central '../..')).Path
    $relative=[IO.Path]::GetRelativePath($repo,$central).Replace('\','/')
    $cfg=Get-Content -Raw -LiteralPath (Join-Path $central 'central-entry-input.json') | ConvertFrom-Json
    if (-not $cfg.candidateOnly -or $cfg.formalPackageReady -or $cfg.persistentAggregateSupplied) { throw 'Candidate-only central input required' }
    $infra=(Resolve-Path -LiteralPath $BuildInfraDir).Path
    if ((& git -C $infra rev-parse HEAD).Trim() -cne $cfg.actualBuildHead -or $LASTEXITCODE -ne 0) { throw 'Fixed actual Build HEAD differs' }
    foreach ($p in $cfg.buildInterfaceBlobs.PSObject.Properties) {
        if ((& git -C $infra rev-parse ('HEAD:'+$p.Name)).Trim() -cne $p.Value -or $LASTEXITCODE -ne 0) { throw "Build interface blob differs: $($p.Name)" }
    }
    $scripts=Join-Path $infra 'scripts'
    . (Join-Path $scripts 'windows-package.ps1')
    $work=Join-Path $OwnedRoot 'actual-central-entry'
    New-Item -ItemType Directory -Path $work | Out-Null
    $declaration=Join-Path $work 'partial-extension.json'
    & python.exe -B (Join-Path $central 'prepare_central_entry.py') --upstream $UpstreamDir --output $declaration | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Exact committed-reference projection failed' }
    $matrixOut=Join-Path $work 'resolver-output.txt'
    $oldOutput=$env:GITHUB_OUTPUT
    try {
        $env:GITHUB_OUTPUT=$matrixOut
        & (Join-Path $scripts 'resolve-matrix.ps1') -ExtensionConfigPath $declaration -PostgreSqlConfigPath (Join-Path $infra 'metadata/postgresql.json') -PgMajors '18' | Out-Host
    } finally { $env:GITHUB_OUTPUT=$oldOutput }
    $matrixLine=@(Get-Content -LiteralPath $matrixOut | Where-Object { $_.StartsWith('matrix=') })
    if ($matrixLine.Count -ne 1) { throw 'Actual resolver matrix output differs' }
    $matrix=$matrixLine[0].Substring(7) | ConvertFrom-Json
    if (@($matrix.include).Count -ne 1 -or $matrix.include[0].major -ne 18 -or
        $matrix.include[0].minor -cne '18.7' -or $matrix.include[0].upstreamCommit -cne 'b0f17eb181ada671a6902a429796a7cee5c49d1d') { throw 'Actual resolver candidate frame differs' }
    $row=$matrix.include[0]
    $tokens=Get-PackageTokens 'pg_graphql' 'supabase/pg_graphql' $row $UpstreamDir
    if (@($row.licenseFiles).Count -ne $cfg.persistentReferences) { throw 'Actual resolver persistent reference count differs' }
    # Same repository-relative prefix / extension-relative readback as invoke-central-build.ps1.
    foreach ($license in $row.licenseFiles) { $license.repositoryPath="$relative/$($license.repositoryPath)" }
    $licenses=Invoke-PackageLicenseVerification $row $repo $UpstreamDir $work
    foreach ($license in $licenses.verified.licenses) { $license.repositoryPath=$license.repositoryPath.Substring($relative.Length+1) }
    if (@($licenses.verified.licenses).Count -ne $cfg.persistentReferences) { throw 'Actual committed K4 references differ' }
    return [ordered]@{infraScripts=$scripts;central=$central;declaration=$declaration;work=$work;
        tokens=$tokens;verified=$licenses.verified;sourceStage=$licenses.sourceStage;stage=(Join-Path $licenses.stage $relative);
        buildHead=$cfg.actualBuildHead;interfacePins=@($cfg.buildInterfaceBlobs.PSObject.Properties).Count;
        resolvedMajor=$row.major;pgMinor=$row.minor;testPort=$row.testPort;resolvedPackageVersion=$row.chocolateyVersion;
        persistentK4References=@($licenses.verified.licenses).Count}
}

function Test-GraphqlCentralEntryPlacement {
    param($Entry,[string]$UpstreamDir,[string]$BuildOutputDir)
    $ErrorActionPreference='Stop'
    . (Join-Path $Entry.infraScripts 'windows-package.ps1')
    $decl=Get-Content -Raw -LiteralPath $Entry.declaration | ConvertFrom-Json -AsHashtable
    $decl.packaging['schemaVersion']=1
    $decl.packaging['distribution']=$decl.build.distribution
    $map=Join-Path $Entry.work 'partial-package-map.json'
    $decl.packaging | ConvertTo-Json -Depth 18 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
    $plan=Resolve-WindowsPackage $map $Entry.central $UpstreamDir $BuildOutputDir $Entry.stage $Entry.verified $Entry.tokens -LicenseSourceStage $Entry.sourceStage
    $installed=@($plan.files | Where-Object { 'install' -cin $_.targets })
    $zip=@($plan.files | Where-Object { 'zip' -cin $_.targets })
    if ($installed.Count -ne 3 -or $zip.Count -ne (3+$Entry.persistentK4References)) { throw 'Actual persistent-only map differs' }
    return [ordered]@{buildHead=$Entry.buildHead;buildInterfacePins=$Entry.interfacePins;resolvedPgMajor=$Entry.resolvedMajor;
        resolvedPgMinor=$Entry.pgMinor;resolvedChocolateyVersion=$Entry.resolvedPackageVersion;testPort=$Entry.testPort;
        persistentK4References=$Entry.persistentK4References;partialMapInstallMembers=$installed.Count;partialMapZipMembers=$zip.Count;
        generatedReferenceBytesMatched=$Entry.persistentK4References-1;persistentAggregateSupplied=$false;
        formalPackageReady=$false;fullCentralDriverExecuted=$false;productionApplied=$false}
}
