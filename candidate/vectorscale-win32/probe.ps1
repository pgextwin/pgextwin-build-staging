param([Parameter(Mandatory=$true)][string]$ConfigPath,[switch]$SupplyNotice)
$ErrorActionPreference='Stop'
$c=Get-Content -Raw -LiteralPath $ConfigPath | ConvertFrom-Json
$r=[ordered]@{candidateOnly=$true;candidateCommit=$env:GITHUB_SHA;extension=$c.extension;pgMajor=18;arch='x64';sourceCommit=$c.commit;stage='initialize';success=$false;formalInclusion=$false;signature=$false;zip=$null}
$receipt=Join-Path $env:RUNNER_TEMP 'candidate-probe-receipt.json'
$root=Join-Path $env:RUNNER_TEMP ('bounded-probe-'+$c.extension)
$running=$false
$owned=$false
$src=$null
$pgBin=$null
$data=$null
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
 $owned=$true
 $r.stage='postgresql'
 $pgZip=Join-Path $root 'postgresql.zip';$pgExtract=Join-Path $root 'pg'
 Download $c.postgresql.url $pgZip $c.postgresql.sha256
 Expand-Archive -LiteralPath $pgZip -DestinationPath $pgExtract
 $pgConfigs=@(Get-ChildItem -LiteralPath $pgExtract -Recurse -File -Filter pg_config.exe)
 if ($pgConfigs.Count -ne 1) { throw 'pg_config not unique' }
 $pgBin=$pgConfigs[0].DirectoryName;$pgHome=Split-Path -Parent $pgBin;$pgConfig=$pgConfigs[0].FullName
 $r.pgVersion=(& $pgConfig --version).Trim()
 if ($LASTEXITCODE -ne 0 -or $r.pgVersion -notmatch '^PostgreSQL 18[.]7\b') { throw 'PG version mismatch' }
 $r.stage='source'
 $src=Join-Path $root 'source'
 New-Item -ItemType Directory -Path $src | Out-Null
 Push-Location $src
 N git @('init')
 N git @('config','core.autocrlf','false')
 N git @('fetch','--depth','1',("https://github.com/"+$c.upstreamRepo+".git"),("refs/tags/"+$c.tag))
 N git @('checkout','--detach','FETCH_HEAD')
 if ((git rev-parse HEAD).Trim() -cne $c.commit) { throw 'source commit mismatch' }
 Pop-Location
 $r.stage='central-adapter'
 $central=Join-Path $PSScriptRoot '../vectorscale-central-win32'
 N python.exe @('-B',(Join-Path $central 'test-central-input.py'),'--upstream',$src)
 $buildOutput=Join-Path $root 'central-build'
 New-Item -ItemType Directory -Path $buildOutput | Out-Null
 $driver=Join-Path $central 'run_central_boundary_candidate.py'
 $rustupHome=if ($env:RUSTUP_HOME) { $env:RUSTUP_HOME } else { Join-Path $env:USERPROFILE '.rustup' }
 # The existing central toolchain initialization installs Rust in the runner's
 # installed Rustup context, before the adapter changes to an empty CARGO_HOME.
 N rustup @('toolchain','install',$c.tools.rust,'--profile','minimal','--target',$c.target)
 $adapterJson=Join-Path $root 'central-adapter-result.json'
 N python.exe @('-X','utf8','-B',$driver,'--phase','adapter','--owned-root',$root,'--pg-root',$pgHome,'--upstream',$src,'--build-output',$buildOutput,'--rustup-home',$rustupHome,'--result-json',$adapterJson)
 $adapterResult=Get-Content -LiteralPath $adapterJson -Raw | ConvertFrom-Json -AsHashtable
 $r.isolatedCentralAdapter=$true
 foreach ($key in @('rust','lock','simdHost','windowsReloptionPatch','localCrateLicenseBinding','upgrade','upgradeAliases','notices','toolchain')) {
  $r[$key]=$adapterResult[$key]
 }
 $payload=Join-Path $buildOutput 'Release'
 $dllName=$adapterResult.dllName
 $r.stage='installation'
 if ($null -ne $c.vectorDependency) {
  $vZip=Join-Path $root 'vector.zip';$vd=Join-Path $root 'vector'
  Download $c.vectorDependency.url $vZip $c.vectorDependency.sha256
  if ((Get-Item -LiteralPath $vZip).Length -ne $c.vectorDependency.bytes) { throw 'vector bytes mismatch' }
  Expand-Archive -LiteralPath $vZip -DestinationPath $vd
  $vDll=@(Get-ChildItem -LiteralPath $vd -Recurse -File -Filter vector.dll)
  $vCtl=@(Get-ChildItem -LiteralPath $vd -Recurse -File -Filter vector.control)
  $vSql=@(Get-ChildItem -LiteralPath $vd -Recurse -File -Filter 'vector--*.sql')
  if ($vDll.Count -ne 1 -or $vCtl.Count -ne 1 -or $vSql.Count -lt 1) { throw 'vector prerequisite incomplete' }
  Copy-Item -LiteralPath $vDll[0].FullName -Destination (Join-Path $pgHome 'lib')
  Copy-Item -LiteralPath $vCtl[0].FullName -Destination (Join-Path $pgHome 'share\extension')
  foreach ($f in $vSql) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pgHome 'share\extension') }
  $r.vectorDependencySha256=(Get-ProbeSha256 $vZip)
 }
 # Actual central map/stage output is used to install into the owned PG SDK before the existing SQL.
 $r.stage='central-package'
 $r.centralContract=& (Join-Path $central 'central-package.ps1') -PgRoot $pgHome -UpstreamDir $src -BuildOutputDir $buildOutput -OwnedRoot $root -PgVersion $r.pgVersion
 # Exercise the normal central three-argument smoke signature from its own
 # extension root, with the exact pgvector prerequisite already staged above.
 $r.stage='functional-guarantee'
 $smokeJson=Join-Path $root 'central-smoke-result.json'
 N python.exe @('-X','utf8','-B',$driver,'--phase','smoke','--owned-root',$root,'--pg-root',$pgHome,'--pg-port','55439','--result-json',$smokeJson)
 $r.functional=Get-Content -LiteralPath $smokeJson -Raw | ConvertFrom-Json -AsHashtable
 $r.isolatedCentralSmoke=$true
 if (-not $r.functional.serverStopped -or $r.functional.usedExistingProbeServer -or -not $r.functional.txRolledBack) { throw 'Standalone central smoke cleanup or fixture scope differs' }
 $r.stage='smoke';$data=Join-Path $root 'data';$pgLog=Join-Path $root 'pg.log'
 N (Join-Path $pgBin 'initdb.exe') @('-D',$data,'-U','postgres','-A','trust','--no-locale')
 # Run 52322637119 printed "server started" then the native PowerShell pipeline never returned.
 # File-backed redirection avoids inherited pipe handles; wait on pg_ctl parent only (not the server tree).
 $pgCtl=Join-Path $pgBin 'pg_ctl.exe'
 $startOut=Join-Path $root 'pgctl-start.stdout'
 $startErr=Join-Path $root 'pgctl-start.stderr'
 $startArgs=@('-D',('"'+$data+'"'),'-l',('"'+$pgLog+'"'),'-o','"-h 127.0.0.1 -p 55439"','-t','60','-w','start')
 $running=$true
 $startProcess=Start-Process -FilePath $pgCtl -ArgumentList $startArgs -PassThru -NoNewWindow -RedirectStandardOutput $startOut -RedirectStandardError $startErr
 try {
  if (-not $startProcess.WaitForExit(90000)) { throw 'pg_ctl parent did not exit after its existing startup deadline' }
  if (Test-Path -LiteralPath $startOut) { Get-Content -LiteralPath $startOut | Out-Host }
  if (Test-Path -LiteralPath $startErr) { Get-Content -LiteralPath $startErr | Out-Host }
  if ($startProcess.ExitCode -ne 0) { throw "pg_ctl start exit $($startProcess.ExitCode)" }
 } finally { $startProcess.Dispose() }
 # Prior representative SQL runs unchanged in this second owned cluster.
 Write-Host 'pg_ctl parent exited; executing representative SQL'
 $smoke=Join-Path $root 'smoke.sql'
 $c.smokeSql | Set-Content -LiteralPath $smoke -Encoding utf8
 N (Join-Path $pgBin 'psql.exe') @('-X','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p','55439','-U','postgres','-d','postgres','-f',$smoke)
 N (Join-Path $pgBin 'pg_ctl.exe') @('-D',$data,'-m','fast','-w','stop')
 if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) { throw 'probe server still running' }
 $running=$false;$r.stage='zip';$zip=Join-Path $root 'candidate.zip'
 Compress-Archive -Path (Join-Path $payload '*') -DestinationPath $zip
 $z=[System.IO.Compression.ZipFile]::OpenRead($zip)
 try {
  $entries=@($z.Entries | Where-Object { $_.Length -gt 0 } | ForEach-Object { $_.FullName.Replace('\','/') })
  foreach ($expected in @( ('lib/'+$dllName), ('share/extension/'+$c.extension+'.control'), 'licenses/UPSTREAM-LICENSE', 'licenses/THIRD_PARTY_NOTICES.txt' )) { if ($expected -notin $entries) { throw "ZIP member missing: $expected" } }
  if (@($entries | Where-Object { $_ -like ('share/extension/'+$c.extension+'--*.sql') }).Count -lt 1) { throw 'ZIP SQL missing' }
  if ('lib/vector.dll' -in $entries) { throw 'prerequisite bundled' }
 } finally { $z.Dispose() }
 $r.zip=@{bytes=(Get-Item -LiteralPath $zip).Length;sha256=(Get-ProbeSha256 $zip);members=$entries.Count;uploaded=$false}
 $r.stage='complete';$r.success=$true
 if ($SupplyNotice) {
  $noticeResult=Join-Path $root 'notice-export-result.json'
  $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $noticeResult -Encoding utf8NoBOM
  $noticeOut=Join-Path $env:RUNNER_TEMP 'vectorscale-notice-supply'
  $noticeBinding=@(& python.exe -B (Join-Path $central 'notice-supply.py') export --owned-root $root --export-dir $noticeOut --result-json $noticeResult --head $env:GITHUB_SHA --run-id $env:GITHUB_RUN_ID)
  if ($LASTEXITCODE -ne 0 -or $noticeBinding.Count -ne 1) { throw 'NOTICE supply export failed' }
  $r.noticeSupply=@{generatedBodyExported=$true;binding=($noticeBinding[0] | ConvertFrom-Json -AsHashtable);persistentAggregateSupplied=$false;formalRedistribution=$false}
 }
} catch { $r.success=$false;$r.failure=$_.Exception.Message;throw }
finally {
 if ($running -and $pgBin -and $data) {
  & (Join-Path $pgBin 'pg_ctl.exe') -D $data -m immediate -w stop | Out-Host
 }
 if ($src -and (Get-Location).Path -eq $src) { Pop-Location }
 $stopped=(-not $data -or -not (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')))
 $r.cleanup=$false
 if ($owned -and $stopped) {
  try { Remove-Item -LiteralPath $root -Recurse -Force; $r.cleanup=-not (Test-Path -LiteralPath $root) }
  catch { $r.cleanup=$false }
 }
 if (-not $r.cleanup) { $r.success=$false }
 $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $receipt -Encoding utf8
 if (-not $r.cleanup) { throw 'Candidate scratch cleanup not confirmed' }
}
