param([Parameter(Mandatory=$true)][string]$ConfigPath,[switch]$SupplyNotice)
$ErrorActionPreference='Stop'
$c=Get-Content -Raw -LiteralPath $ConfigPath | ConvertFrom-Json
$central=(Resolve-Path (Join-Path $PSScriptRoot '../pg_graphql-central-win32')).Path
$centralCfg=Get-Content -Raw -LiteralPath (Join-Path $central 'central-input.json') | ConvertFrom-Json
$r=[ordered]@{candidateOnly=$true;candidateCommit=$env:GITHUB_SHA;extension=$c.extension;pgMajor=18;arch='x64';sourceCommit=$c.commit;stage='initialize';success=$false;formalInclusion=$false;signature=$false;zip=$null}
$receipt=Join-Path $env:RUNNER_TEMP 'candidate-probe-receipt.json'
$root=Join-Path $env:RUNNER_TEMP ('bounded-probe-'+$c.extension)
$ownedRoot=$false
$ownedBuild=$false
$payload=$null
$src=$null
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
function Get-ProbeSha256($p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Blob($p,$expected) { if ((git hash-object -- $p).Trim() -cne $expected) { throw "source blob mismatch: $p" } }
function Download($u,$p,$sha) {
 Invoke-WebRequest -UseBasicParsing -Uri $u -OutFile $p
 if ((Get-ProbeSha256 $p) -cne $sha) { throw 'download digest mismatch' }
}
try {
 if ($c.pgMajor -ne 18 -or $c.architecture -ne 'x64' -or -not $c.candidateOnly) { throw 'wrong frame' }
 New-Item -ItemType Directory -Path $root | Out-Null
 $ownedRoot=$true
 $r.stage='postgresql'
 $pgZip=Join-Path $root 'postgresql.zip';$pgExtract=Join-Path $root 'pg'
 Download $c.postgresql.url $pgZip $c.postgresql.sha256
 Expand-Archive -LiteralPath $pgZip -DestinationPath $pgExtract
 $pgConfigs=@(Get-ChildItem -LiteralPath $pgExtract -Recurse -File -Filter pg_config.exe)
 if ($pgConfigs.Count -ne 1) { throw 'pg_config not unique' }
 $pgBin=$pgConfigs[0].DirectoryName;$pgHome=Split-Path -Parent $pgBin;$pgConfig=$pgConfigs[0].FullName
 $r.pgVersion=(& $pgConfig --version).Trim()
 if ($LASTEXITCODE -ne 0 -or $r.pgVersion -notmatch '^PostgreSQL 18[.]7\b') { throw 'PG version mismatch' }
 $vswhere=Join-Path ([Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) 'Microsoft Visual Studio\Installer\vswhere.exe'
 $vs=(& $vswhere -latest -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
 if (-not $vs) { throw 'MSVC unavailable' }
 Import-Module (Join-Path $vs 'Common7\Tools\Microsoft.VisualStudio.DevShell.dll')
 Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
 $env:LIBCLANG_PATH=Join-Path $env:ProgramFiles 'LLVM\bin'
 if (-not (Test-Path (Join-Path $env:LIBCLANG_PATH 'libclang.dll'))) { throw 'libclang missing' }
 $env:Path="$pgBin;$env:Path"
 $r.stage='source'
 $src=Join-Path $root 'source'
 New-Item -ItemType Directory -Path $src | Out-Null
 Push-Location $src
 N git @('init')
 N git @('config','core.autocrlf','false')
 N git @('fetch','--depth','1',("https://github.com/"+$c.upstreamRepo+".git"),("refs/tags/"+$c.tag))
 N git @('checkout','--detach','FETCH_HEAD')
 if ((git rev-parse HEAD).Trim() -cne $c.commit) { throw 'source commit mismatch' }
 Blob 'Cargo.toml' $c.rootManifestGitBlob
 Blob $c.manifestPath $c.manifestGitBlob
 Blob $c.licensePath $c.licenseGitBlob
 Blob $c.controlPath $c.controlGitBlob
 if ($c.lockMode -eq 'upstream-lock') { Blob 'Cargo.lock' $c.lockGitBlob }
 elseif (Test-Path Cargo.lock) { throw 'unexpected upstream lock' }
 $r.stage='toolchain'
 $env:CARGO_HOME=Join-Path $root 'cargo';$env:PGRX_HOME=Join-Path $root 'pgrx'
 New-Item -ItemType Directory -Path $env:CARGO_HOME,$env:PGRX_HOME | Out-Null
 $env:Path="$(Join-Path $env:CARGO_HOME 'bin');$env:Path"
 N rustup @('toolchain','install',$c.tools.rust,'--profile','minimal','--target',$c.target)
 $env:RUSTUP_TOOLCHAIN=$c.tools.rust
 $r.rust=(& rustc --version).Trim()
 N cargo @('install','--locked','cargo-pgrx','--version',$c.pgrxVersion)
 N cargo @('install','--locked','cargo-about','--version',$c.tools.cargoAbout,'--features','cli')
 N cargo @('install','--locked','cargo-deny','--version',$c.tools.cargoDeny)
 N python.exe @('-B',(Join-Path $central 'test_central_input.py'),'--source',$src)
 $r.stage='actual-central-entry'
 $entryCfg=Get-Content -Raw -LiteralPath (Join-Path $central 'central-entry-input.json') | ConvertFrom-Json
 $infra=Join-Path $root 'actual-build-infra'
 New-Item -ItemType Directory -Path $infra | Out-Null
 N git @('-C',$infra,'init','-q')
 N git @('-C',$infra,'config','core.autocrlf','false')
 N git @('-C',$infra,'fetch','--depth','1','https://github.com/pgextwin/build.git',$entryCfg.actualBuildHead)
 N git @('-C',$infra,'checkout','--detach','FETCH_HEAD')
 N python.exe @('-B',(Join-Path $central 'test-central-entry.py'),'--source',$src,'--build',$infra)
 . (Join-Path $central 'central-entry.ps1')
 $entry=Start-GraphqlCentralEntry -BuildInfraDir $infra -UpstreamDir $src -OwnedRoot $root
 # Same tool versions just provisioned by this historical probe; pass only the
 # explicit common driver toolchain values across the credential-free boundary.
 $rustupHome=if ($env:RUSTUP_HOME) { $env:RUSTUP_HOME } else { Join-Path $env:USERPROFILE '.rustup' }
 $extra=[ordered]@{CARGO_HOME=$env:CARGO_HOME;RUSTUP_HOME=$rustupHome;LIBCLANG_PATH=$env:LIBCLANG_PATH;RUSTUP_TOOLCHAIN=$env:RUSTUP_TOOLCHAIN}
 $extraPath=Join-Path $root 'adapter-extra-env.json'
 $extra | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $extraPath -Encoding utf8NoBOM
 $runner=Join-Path $central 'invoke-boundary.py'
 $r.stage='central-adapter'
 $payload=Join-Path $central 'build'
 if (Test-Path -LiteralPath $payload) { throw 'Owned candidate build output already exists' }
 New-Item -ItemType Directory -Path $payload | Out-Null
 $ownedBuild=$true
 N python.exe @('-X','utf8','-B',$runner,$entry.infraScripts,$extraPath,(Join-Path $central 'adapter.ps1'),$central,
    '-PgRoot',$pgHome,'-UpstreamDir',$src,'-BuildOutputDir',$payload,'-PostgreSqlMajor','18')
 $lock=Get-ProbeSha256 (Join-Path $src 'Cargo.lock')
 $count=@(Select-String -LiteralPath Cargo.lock -Pattern '^\[\[package\]\]$').Count
 if ($lock -cne $centralCfg.lockSha256 -or $count -ne $centralCfg.lockPackages) { throw 'Fixed Cargo.lock mismatch after central adapter' }
 $r.lock=@{sha256=$lock;packages=$count;mode=$c.lockMode}
 $aboutJson=Join-Path $payload 'notice-observation/about.json'
 $notice=Join-Path $payload 'licenses/THIRD_PARTY_NOTICES.txt'
 $r.notices=Get-Content -Raw -LiteralPath (Join-Path $payload 'notice-observation/receipt.json') | ConvertFrom-Json
 $r.centralEntry=Test-GraphqlCentralEntryPlacement $entry $src $payload
 $r.centralEntry['adapterBoundaryUsed']=$true
 $r.centralEntry['buildOutputPrecreated']=$true
 $r.centralEntry['sdkScope']='fixed EDB PG18.7 candidate, not measured Chocolatey production SDK'
 $r.centralEntry['productionSdkMeasured']=$false
 $r.stage='central-k4-placement'
 if ($null -ne $c.vectorDependency) { throw 'pg_graphql central candidate has no vector prerequisite' }
 $mapped=& (Join-Path $central 'central-placement.ps1') -Payload $payload -UpstreamDir $src -PgRoot $pgHome -PgMajor 18 -OwnedRoot $root -AboutJson $aboutJson
 $r.centralContract=$mapped.observations
 # Same-run supply only: use the just-generated, K4-verified original aggregate.
 # Materialize and compare inside runner-owned scratch. The opt-in
 # license-only export runs only after the existing smoke and ZIP checks.
 $r.stage='static-license-supply'
 $staticRoot=Join-Path $root 'static-reference-supply'
 try {
  N python.exe @('-B',(Join-Path $central 'materialize_static_license_inputs.py'),'--upstream-dir',$src,'--output',$staticRoot,'--aggregate-file',$notice)
  $staticStatus=Get-Content -LiteralPath (Join-Path $staticRoot 'static-input-status.json') -Raw | ConvertFrom-Json
  if ($staticStatus.referenceBytesAvailable -ne 14 -or -not $staticStatus.completeStaticLicenseInputs -or
      $staticStatus.formalPackageReady -or $staticStatus.formalLicenseSelection -or @($staticStatus.missing).Count -ne 0) {
   throw 'Same-run candidate static reference materialization mismatch'
  }
  $staticFiles=@(Get-ChildItem -LiteralPath (Join-Path $staticRoot 'licenses') -File)
  $payloadFiles=@(Get-ChildItem -LiteralPath (Join-Path $payload 'licenses') -File)
  if ($staticFiles.Count -ne 14 -or $payloadFiles.Count -ne 14) { throw 'Candidate static reference roster mismatch' }
  foreach ($file in $staticFiles) {
   $original=Join-Path (Join-Path $payload 'licenses') $file.Name
   if (-not (Test-Path -LiteralPath $original -PathType Leaf) -or (Get-ProbeSha256 $original) -cne (Get-ProbeSha256 $file.FullName)) {
    throw "Same-run reference byte mismatch: $($file.Name)"
   }
  }
  $r.staticLicenseSupply=[ordered]@{
   sameRunnerReferences=14; exactPayloadReferences=14; aggregateSha256=(Get-ProbeSha256 $notice);
   sourceTextExported=$false; persistentAggregateSupplied=$false; formalPackageReady=$false; scratchRemoved=$false
  }
 } finally {
  if (Test-Path -LiteralPath $staticRoot) { Remove-Item -LiteralPath $staticRoot -Recurse -Force }
  if ($r.Contains('staticLicenseSupply')) { $r.staticLicenseSupply.scratchRemoved=-not (Test-Path -LiteralPath $staticRoot) }
 }
 $r.stage='central-smoke'
 N python.exe @('-X','utf8','-B',$runner,$entry.infraScripts,'-',(Join-Path $central 'tests/smoke-test.ps1'),$central,'-PgRoot',$pgHome,'-PgPort',[string]$entry.testPort,'-PostgreSqlMajor','18')
 $r.centralEntry['smokeBoundaryUsed']=$true
 $r.centralContract['functionalScenarios']=3
 $r.centralContract['smokePassed']=$true
 $r.stage='zip';$zip=Join-Path $root 'candidate.zip'
 Compress-Archive -Path (Join-Path $mapped.zipStage '*') -DestinationPath $zip
 $z=[System.IO.Compression.ZipFile]::OpenRead($zip)
 try {
  $entries=@($z.Entries | Where-Object { $_.Length -gt 0 } | ForEach-Object { $_.FullName.Replace('\','/') })
  foreach ($expected in @( ('lib/'+$c.extension+'.dll'), ('share/extension/'+$c.extension+'.control'), 'licenses/UPSTREAM-LICENSE', 'licenses/THIRD_PARTY_NOTICES.txt' )) { if ($expected -notin $entries) { throw "ZIP member missing: $expected" } }
  if (@($entries | Where-Object { $_ -like ('share/extension/'+$c.extension+'--*.sql') }).Count -lt 1) { throw 'ZIP SQL missing' }
  if ('lib/vector.dll' -in $entries) { throw 'prerequisite bundled' }
 } finally { $z.Dispose() }
 if ($entries.Count -ne $centralCfg.priorCandidateZipMembers) { throw 'Historical candidate ZIP member count differs' }
 $r.zip=@{bytes=(Get-Item -LiteralPath $zip).Length;sha256=(Get-ProbeSha256 $zip);members=$entries.Count;uploaded=$false}
 $r.stage='complete';$r.success=$true
 if ($SupplyNotice) {
  $supply=Join-Path $env:RUNNER_TEMP 'pg-graphql-notice-supply'
  $exportInput=Join-Path $root 'notice-export-input.json'
  $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $exportInput -Encoding utf8NoBOM
  N python.exe @('-B',(Join-Path $central 'notice-supply.py'),'export','--owned-root',$root,'--payload',$payload,'--export-dir',$supply,'--result-json',$exportInput,'--head',$env:GITHUB_SHA,'--run-id',$env:GITHUB_RUN_ID)
  $r.noticeSupply=[ordered]@{generatedBodyExported=$true;binding=(Get-Content -LiteralPath (Join-Path $supply 'notice-binding.json') -Raw | ConvertFrom-Json);persistentAggregateSupplied=$false}
 }
} catch { $r.success=$false; $r.failure=$_.Exception.Message;throw }
finally {
 if ($src -and (Get-Location).Path -eq $src) { Pop-Location }
 $r.cleanup=$false
 try {
  if ($ownedBuild -and (Test-Path -LiteralPath $payload)) { Remove-Item -LiteralPath $payload -Recurse -Force }
  if ($ownedRoot -and (Test-Path -LiteralPath $root)) { Remove-Item -LiteralPath $root -Recurse -Force }
  $r.cleanup=$ownedRoot -and -not (Test-Path -LiteralPath $root) -and (-not $ownedBuild -or -not (Test-Path -LiteralPath $payload))
 } catch { $r.cleanup=$false }
 if (-not $r.cleanup) { $r.success=$false }
 $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $receipt -Encoding utf8
 if (-not $r.cleanup) { throw 'Owned candidate scratch cleanup failed' }
}
