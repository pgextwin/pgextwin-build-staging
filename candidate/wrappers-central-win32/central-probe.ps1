[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$ProbeFeature)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$receiptPath=Join-Path $env:RUNNER_TEMP 'wrappers-central-receipt.json'
$r=[ordered]@{extension='wrappers';candidateOnly=$true;pgMajor=18;arch='x64';feature=$ProbeFeature;adapterConnectionPassed=$false;completeCentralPackageVerified=$false;aggregateNoticeOriginalSupplied=$false;formalInclusion=$false;zipUploaded=$false;signature=$false;cleanup=$false;stage='initialize'}
$root=$null
$buildOutput=$null
$ownBuildOutput=$false
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
function Sha([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Fetch-Exact([string]$Dir,[string]$Repo,[string]$Object,[string]$ExpectedSha) {
 New-Item -ItemType Directory -Path $Dir | Out-Null
 N git @('-C',$Dir,'init')
 N git @('-C',$Dir,'config','core.autocrlf','false')
 N git @('-C',$Dir,'fetch','--depth','1',("https://github.com/"+$Repo+".git"),$Object)
 N git @('-C',$Dir,'checkout','--detach','FETCH_HEAD')
 if ((& git -C $Dir rev-parse HEAD).Trim() -cne $ExpectedSha) { throw "Pinned source HEAD differs: $Repo" }
}
try {
 if ($ProbeFeature -cne 'auth0_fdw') { throw 'explicit Auth0-only fixture selection required' }
 $c=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'adapter-input.json') | ConvertFrom-Json
 $k=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'k4-auth0-pg18-input.json') | ConvertFrom-Json
 $ext=(Resolve-Path -LiteralPath $PSScriptRoot).Path
 $repo=(Resolve-Path (Join-Path $ext '../..')).Path
 $extRel='candidate/wrappers-central-win32'
 $r.checkoutHead=(& git -C $repo rev-parse HEAD).Trim()
 $r.sourceCommit=$c.commit
 $root=[IO.Directory]::CreateTempSubdirectory('wrappers-central-probe-').FullName
 $r.stage='fixed-inputs'
 $infra=Join-Path $root 'build-infra'
 $upstream=Join-Path $root 'upstream'
 Fetch-Exact $infra 'pgextwin/build' $k.existingK4.buildBase $k.existingK4.buildBase
 Fetch-Exact $upstream $c.upstreamRepo ('refs/tags/'+$c.tag) $c.commit
 $infraPins=[ordered]@{
  'scripts/central-package.py'='6c85c00d5ae879c0b7b33841d3126a5dd0839c31'
  'scripts/pgrx-build.ps1'='53f041982d61b289f373c4adc612f03ff9b0a1c4'
  'scripts/resolve-matrix.ps1'=$k.existingK4.resolverBlob
  'scripts/windows-package.ps1'=$k.existingK4.packageResolverBlob
  'scripts/verify-license-bytes.py'=$k.existingK4.verifierBlob
  'metadata/postgresql.json'='062ef4d2fea0e0641e89a36cfaa8ef438b66242d'
 }
 foreach ($key in $infraPins.Keys) {
  $blob=(& git -C $infra rev-parse "HEAD:$key").Trim()
  if ($LASTEXITCODE -ne 0 -or $blob -cne $infraPins[$key]) { throw 'Build interface blob differs' }
 }
 $r.buildHead=$k.existingK4.buildBase
 $r.buildInterfacePins=$infraPins.Count
 $r.stage='sdk'
 $sdk=Join-Path $root 'postgresql.zip'
 Invoke-WebRequest -UseBasicParsing -Uri $c.postgresql.url -OutFile $sdk
 if ((Sha $sdk) -cne $c.postgresql.sha256) { throw 'PG18 SDK digest differs' }
 $r.sdkSha256=Sha $sdk
 $pgDir=Join-Path $root 'pg'
 Expand-Archive -LiteralPath $sdk -DestinationPath $pgDir
 $pgConfigs=@(Get-ChildItem -LiteralPath $pgDir -Recurse -File -Filter pg_config.exe)
 if ($pgConfigs.Count -ne 1) { throw 'pg_config not unique' }
 $pgHome=Split-Path -Parent $pgConfigs[0].DirectoryName
 $r.pgVersion=(& $pgConfigs[0].FullName --version).Trim()
 if ($LASTEXITCODE -ne 0 -or $r.pgVersion -notmatch '^PostgreSQL 18[.]7\b') { throw 'PG version differs' }
 $manifestPath=Join-Path $ext 'extension.template.json'
 $decl=Get-Content -Raw -LiteralPath $manifestPath | ConvertFrom-Json -AsHashtable
 if (-not $decl.candidateOnly -or $decl.aggregateNoticeOriginalSupplied -or $decl.centralRuntimeReady) { throw 'diagnostic scope mismatch' }
 # Actual existing resolver, no generated or substitute license rows.
 $r.stage='resolver'
 $resolverOut=Join-Path $root 'resolver.out'
 $oldOutput=$env:GITHUB_OUTPUT
 try {
  $env:GITHUB_OUTPUT=$resolverOut
  & (Join-Path $infra 'scripts/resolve-matrix.ps1') -ExtensionConfigPath $manifestPath -PostgreSqlConfigPath (Join-Path $infra 'metadata/postgresql.json') -PgMajors '18' | Out-Host
 } finally { $env:GITHUB_OUTPUT=$oldOutput }
 $matrixLine=@(Get-Content -LiteralPath $resolverOut | Where-Object { $_.StartsWith('matrix=') })
 if ($matrixLine.Count -ne 1) { throw 'matrix output differs' }
 $matrix=($matrixLine[0].Substring(7) | ConvertFrom-Json)
 if (@($matrix.include).Count -ne 1 -or $matrix.include[0].major -ne 18 -or $matrix.include[0].upstreamCommit -cne $c.commit) { throw 'resolver PG18 frame differs' }
 $row=$matrix.include[0]
 $r.resolvedPgMajor=$row.major
 # Reuse exact K4 source materializer, then actual committed-blob authority.
 $r.stage='K4-source-verify'
 $materialized=Join-Path $root 'source-license-fragments'
 N python @((Join-Path $ext 'materialize-k4.py'),'--upstream',$upstream,'--output',$materialized)
 $sourceEntries=@(Get-Content -Raw -LiteralPath (Join-Path $materialized 'source-license-files.json') | ConvertFrom-Json)
 if ($sourceEntries.Count -ne @($row.licenseFiles).Count) { throw 'materializer and resolver license row count differs' }
 for ($i=0;$i -lt $sourceEntries.Count;$i++) {
  if ($sourceEntries[$i].repositoryPath -cne $row.licenseFiles[$i].repositoryPath -or $sourceEntries[$i].upstreamPath -cne $row.licenseFiles[$i].upstreamPath) { throw 'materializer and resolver license rows differ' }
 }
 . (Join-Path $infra 'scripts/windows-package.ps1')
 $tokens=Get-PackageTokens 'wrappers' $c.upstreamRepo $row $upstream
 foreach ($entry in $row.licenseFiles) { $entry.repositoryPath="$extRel/$($entry.repositoryPath)" }
 $licenses=Invoke-PackageLicenseVerification $row $repo $upstream $root
 foreach ($entry in $licenses.verified.licenses) { $entry.repositoryPath=$entry.repositoryPath.Substring($extRel.Length+1) }
 if (@($licenses.verified.licenses).Count -ne 3) { throw 'expected three exact source license rows' }
 $r.k4SourceLicenses=@($licenses.verified.licenses).Count
 # Same existing central pgrx provisioning; install the two measured
 # candidate license tools before the bounded isolated adapter.
 $r.stage='toolchain'
 . (Join-Path $infra 'scripts/pgrx-build.ps1')
 $env:RUSTUP_TOOLCHAIN=$c.tools.rust
 # Initialize-PgrxToolchain also emits native tool stdout. Run52431690297
 # serialized that stream as a JSON list; the existing boundary expects a
 # name->string map. Retain diagnostics, pass only the one returned map.
 $toolchainOutput=@(Initialize-PgrxToolchain -PgrxVersion $c.pgrxVersion -RustToolchain $c.tools.rust)
 $toolchainMaps=@($toolchainOutput | Where-Object { $_ -is [System.Collections.IDictionary] })
 foreach ($item in $toolchainOutput) {
  if ($item -isnot [System.Collections.IDictionary]) { $item | Out-Host }
 }
 if ($toolchainMaps.Count -ne 1) { throw 'Expected exactly one provisioned pgrx environment map' }
 $toolchainMap=$toolchainMaps[0]
 $expectedKeys=@('CARGO_HOME','RUSTUP_HOME','LIBCLANG_PATH','RUSTUP_TOOLCHAIN')
 if ($toolchainMap.Count -ne $expectedKeys.Count -or @($toolchainMap.Keys | Where-Object { $_ -cnotin $expectedKeys }).Count -ne 0) { throw 'Provisioned pgrx environment fields differ' }
 $extra=[ordered]@{}
 foreach ($key in $expectedKeys) {
  if ($toolchainMap[$key] -isnot [string] -or [string]::IsNullOrWhiteSpace($toolchainMap[$key])) { throw 'Provisioned pgrx environment value missing' }
  $extra[$key]=$toolchainMap[$key]
 }
 if ($extra['RUSTUP_TOOLCHAIN'] -cne $c.tools.rust) { throw 'Provisioned Rust version differs' }
 N cargo @('install','--locked','cargo-about','--version',$c.tools.cargoAbout,'--features','cli','--force')
 N cargo @('install','--locked','cargo-deny','--version',$c.tools.cargoDeny,'--force')
 $extraPath=Join-Path $root 'adapter-extra-env.json'
 ConvertTo-Json -InputObject $extra -Depth 4 | Set-Content -LiteralPath $extraPath -Encoding utf8NoBOM
 $buildOutput=Join-Path $ext 'build'
 if (Test-Path -LiteralPath $buildOutput) { throw 'owned extension build output already exists' }
 New-Item -ItemType Directory -Path $buildOutput | Out-Null
 $ownBuildOutput=$true
 $runner=Join-Path $ext 'invoke-boundary.py'
 $r.stage='central-adapter'
 # Both existing boundary calls must decode cargo/MSVC UTF-8 diagnostic pipes
 # as UTF-8 instead of Windows cp1252 (Run52433925898 stderr byte 0x81).
 N python @('-X','utf8',$runner,$infra,$extraPath,(Join-Path $ext 'adapter.ps1'),$ext,'-PgRoot',$pgHome,'-UpstreamDir',$upstream,'-BuildOutputDir',$buildOutput,'-PostgreSqlMajor','18')
 $obs=Get-Content -Raw -LiteralPath (Join-Path $buildOutput 'adapter-observation.json') | ConvertFrom-Json
 if (-not $obs.success -or $obs.aggregateNoticeOriginalSupplied -or $obs.centralRuntimeReady) { throw 'adapter scope observation differs' }
 $r.adapter=$obs
 $r.stage='central-install-map'
 # Diagnostic source-only plan; never finalize a ZIP, publish, or treat the
 # scratch notice as a verified committed K4 original. Actual central
 # Resolve-WindowsPackage validates all three install and three source rows.
 $mapPath=Join-Path $root 'package-map.json'
 $decl.packaging.schemaVersion=1
 $decl.packaging.distribution=$decl.build.distribution
 $decl.packaging | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $mapPath -Encoding utf8NoBOM
 $verifiedRoot=Join-Path $licenses.stage $extRel
 $plan=Resolve-WindowsPackage $mapPath $ext $upstream $buildOutput $verifiedRoot $licenses.verified $tokens -LicenseSourceStage $licenses.sourceStage
 $install=@($plan.files | Where-Object { 'install' -cin $_.targets })
 if ($install.Count -ne 3) { throw 'three install files expected' }
 Copy-PackageFiles $plan $pgHome install
 foreach ($entry in $install) { if ((Sha $entry.source) -cne (Sha (Join-Path $pgHome $entry.destination))) { throw 'central install byte copy mismatch' } }
 $r.installFiles=$install.Count
 $r.stage='central-smoke'
 # Precisely the normal central three-argument signature and no extras.
 # The adapter materializes the pinned source under <extension>/build/fixture.
 $smokeOut=@(& python -X utf8 $runner $infra '-' (Join-Path $ext 'tests/smoke-test.ps1') $ext -PgRoot $pgHome -PgPort $row.testPort -PostgreSqlMajor 18)
 if ($LASTEXITCODE -ne 0) { throw 'central smoke script failed' }
 $markers=@($smokeOut | Where-Object { $_ -cmatch '^WRAPPERS_SMOKE_RECEIPT:' })
 if ($markers.Count -ne 1) { throw 'smoke receipt missing/ambiguous' }
 $r.functional=$markers[0].Substring('WRAPPERS_SMOKE_RECEIPT:'.Length) | ConvertFrom-Json
 if ($r.functional.count -ne 21 -or $r.functional.passed -ne 21 -or -not $r.functional.serverStopped -or -not $r.functional.txRolledBack) { throw 'central functional receipt differs' }
 $r.adapterConnectionPassed=$true
 $r.stage='central-partial-candidate-zip'
 $r.candidateZip=& (Join-Path $ext 'central-candidate-zip.ps1') -BuildInfraDir $infra -UpstreamDir $upstream -BuildOutputDir $buildOutput -OwnedRoot $root -MaterializedSourceDir $materialized -Tokens $tokens -AdapterObservation $obs
 $r.stage='complete'
} catch {
 $r.failure=$_.Exception.Message
 throw
} finally {
 try {
  foreach ($owned in @($(if ($ownBuildOutput) { $buildOutput }),$root)) {
   if ($owned -and (Test-Path -LiteralPath $owned)) { Remove-Item -LiteralPath $owned -Recurse -Force }
  }
  $r.cleanup=$true
 } finally {
  $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $receiptPath -Encoding utf8
 }
}
