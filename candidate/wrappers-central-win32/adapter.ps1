[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][string]$UpstreamDir,
 [Parameter(Mandatory=$true)][string]$BuildOutputDir,
 [Parameter(Mandatory=$true)][ValidateSet(15,16,17,18)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$c=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'adapter-input.json') | ConvertFrom-Json
$k=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'k4-auth0-pg18-input.json') | ConvertFrom-Json
if ($c.probeFeature -cne 'auth0_fdw' -or $c.commit -cne $k.source.commit) { throw 'wrong fixed candidate source/scope' }
$src=(Resolve-Path -LiteralPath $UpstreamDir).Path
$pgConfig=Join-Path $PgRoot 'bin/pg_config.exe'
$pgVersion=(& $pgConfig --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVersion -notmatch ('^PostgreSQL '+$PostgreSqlMajor+'\.' )) { throw 'PG major differs' }
$features="pg$PostgreSqlMajor,auth0_fdw"
$ProbeFeature='auth0_fdw'
if (Test-Path -LiteralPath (Join-Path $BuildOutputDir 'Release')) { throw 'owned Release output already exists' }
$release=Join-Path $BuildOutputDir 'Release'
$fixtureDir=Join-Path $BuildOutputDir 'fixture'
New-Item -ItemType Directory -Path $release,$fixtureDir | Out-Null
$root=[IO.Directory]::CreateTempSubdirectory('wrappers-central-adapter-').FullName
$r=[ordered]@{candidateOnly=$true;sourceCommit=$c.commit;pgMajor=$PostgreSqlMajor;pgVersion=$pgVersion;feature=$ProbeFeature;aggregateNoticeOriginalSupplied=$false;centralRuntimeReady=$false;success=$false}
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
function Get-ProbeSha256($p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Blob($p,$expected) { if ((git hash-object --no-filters -- $p).Trim() -cne $expected) { throw "source blob mismatch: $p" } }
function Apply-ExactProbeCasts([string]$Rel,[string]$ExpectedBlob,[object[]]$Edits) {
 Blob $Rel $ExpectedBlob
 $full=Join-Path $src $Rel
 $before=[IO.File]::ReadAllText($full)
 $after=$before
 foreach ($edit in $Edits) {
  if ([regex]::Matches($after,[regex]::Escape($edit.before)).Count -ne 1) { throw 'logged source preimage mismatch' }
  $after=$after.Replace($edit.before,$edit.after)
 }
 $inverse=$after
 for ($i=$Edits.Count-1;$i -ge 0;$i--) {
  if ([regex]::Matches($inverse,[regex]::Escape($Edits[$i].after)).Count -ne 1) { throw 'source edit postimage mismatch' }
  $inverse=$inverse.Replace($Edits[$i].after,$Edits[$i].before)
 }
 if ($inverse -cne $before) { throw 'source edit inverse mismatch' }
 [IO.File]::WriteAllText($full,$after,[Text.UTF8Encoding]::new($false))
 return @{path=$Rel;sourceBlob=$ExpectedBlob;edits=$Edits.Count;postSha256=(Get-ProbeSha256 $full)}
}

function Ensure-Tool([string[]]$ToolArgs,[string]$Package,[string]$Version,[string[]]$Extra=@()) {
 $output=(& cargo @ToolArgs 2>&1 | Out-String)
 if ($LASTEXITCODE -ne 0 -or $output -notmatch ('\b'+[regex]::Escape($Version)+'\b')) {
  N cargo (@('install','--locked',$Package,'--version',$Version,'--force')+$Extra)
 }
 $output=(& cargo @ToolArgs 2>&1 | Out-String)
 if ($LASTEXITCODE -ne 0 -or $output -notmatch ('\b'+[regex]::Escape($Version)+'\b')) { throw "Pinned tool unavailable: $Package $Version" }
}
$oldLocation=$false
try {
 if (-not $env:CARGO_HOME -or -not $env:RUSTUP_HOME -or -not $env:LIBCLANG_PATH -or $env:RUSTUP_TOOLCHAIN -cne $c.tools.rust) { throw 'fixed central toolchain not supplied' }
 $env:Path="$(Join-Path $env:CARGO_HOME 'bin');$(Join-Path $PgRoot 'bin');$env:Path"
 $vswhere=Join-Path ([Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) 'Microsoft Visual Studio\Installer\vswhere.exe'
 $vs=(& $vswhere -latest -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
 if (-not $vs) { throw 'MSVC unavailable' }
 Import-Module (Join-Path $vs 'Common7\Tools\Microsoft.VisualStudio.DevShell.dll')
 Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64' | Out-Host
 if (-not (Test-Path -LiteralPath (Join-Path $env:LIBCLANG_PATH 'libclang.dll'))) { throw 'libclang missing' }
 $r.rust=(& rustc --version).Trim()
 if ($LASTEXITCODE -ne 0 -or $r.rust -notmatch ('^rustc '+[regex]::Escape($c.tools.rust)+'\b')) { throw 'Rust version mismatch' }
 Ensure-Tool @('pgrx','--version') 'cargo-pgrx' $c.pgrxVersion
 Ensure-Tool @('about','--version') 'cargo-about' $c.tools.cargoAbout @('--features','cli')
 Ensure-Tool @('deny','--version') 'cargo-deny' $c.tools.cargoDeny
 $env:PGRX_HOME=Join-Path $root 'pgrx'
 $env:CARGO_TARGET_DIR=Join-Path $root 'target'
 New-Item -ItemType Directory -Path $env:PGRX_HOME | Out-Null
 Push-Location -LiteralPath $src
 $oldLocation=$true
 if ((git rev-parse HEAD).Trim() -cne $c.commit) { throw 'source commit mismatch' }
 Blob 'Cargo.toml' $c.rootManifestGitBlob
 Blob $c.manifestPath $c.manifestGitBlob
 Blob $c.licensePath $c.licenseGitBlob
 Blob $c.controlPath $c.controlGitBlob
 Blob $c.fixture.sourcePath $c.fixture.sourceGitBlob
 Blob $c.fixture.upstreamTestPath $c.fixture.upstreamTestBlob
 Blob 'wrappers/sql/bootstrap.sql' 'c4a929ea64ecc1c9a95afd4beff038c3ec2227cc'
 Blob 'wrappers/sql/finalize.sql' 'a305bbcb64bea6bb84078f4785269e3b0e435c69'
 Blob 'wrappers/src/fdw/auth0_fdw/auth0_fdw.rs' 'b954968bb25e25f11c47ab69e01fb0a159371aac'
 Blob 'wrappers/src/fdw/auth0_fdw/auth0_client/mod.rs' 'f78b7db9e858088a2bac7a6767cb84884923acb9'
 Blob 'wrappers/src/fdw/auth0_fdw/auth0_client/row.rs' 'b94192149442b61914fae9b3983a71b826d8d5c5'
 Blob 'wrappers/src/fdw/auth0_fdw/auth0_client/rows_iterator.rs' '4481111cb03ab08508293ab4b6f4c1d0c8caee0a'
 $r.functionalSource=@{bootstrapBlob='c4a929ea64ecc1c9a95afd4beff038c3ec2227cc';finalizeBlob='a305bbcb64bea6bb84078f4785269e3b0e435c69'}
 foreach ($entry in $c.localManifests) { Blob $entry.path $entry.gitBlob }
 Blob 'Cargo.lock' $c.lockGitBlob
 # Run 52362891302: Windows bindgen signedness, four source expressions / five compiler diagnostics.
 # PG18.7 C headers define import enum values 0,1,2 and COMPARE_GT / BTGreaterStrategyNumber = 5.
 # Keep repr(u32), callback mapping, ordering semantics, other PG branches, and Cargo.lock unchanged.
 $r.windowsTypeCasts=@{sourceRun=52362891302;sourceFiles=@(
 (Apply-ExactProbeCasts 'supabase-wrappers/src/import_foreign_schema.rs' 'a3f7b31a538b11c8d9d12ffe06a6fb39a012596b' @(
  @{before='    FdwImportSchemaAll = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_ALL,';after='    FdwImportSchemaAll = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_ALL as u32,'},
  @{before='    FdwImportSchemaLimitTo = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_LIMIT_TO,';after='    FdwImportSchemaLimitTo = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_LIMIT_TO as u32,'},
  @{before='    FdwImportSchemaExcept = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_EXCEPT,';after='    FdwImportSchemaExcept = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_EXCEPT as u32,'}
 ))
 (Apply-ExactProbeCasts 'supabase-wrappers/src/sort.rs' '6d008ddb0b93cacb0d9ddea4a5a7c3a32a6f0bf2' @(
  @{before='                reversed: (*pathkey).pk_cmptype == pg_sys::BTGreaterStrategyNumber,';after='                reversed: (*pathkey).pk_cmptype == pg_sys::BTGreaterStrategyNumber as i32,'}
 ))
 )}

 $lock=Get-ProbeSha256 (Join-Path $src 'Cargo.lock')
 $count=@(Select-String -LiteralPath Cargo.lock -Pattern '^\[\[package\]\]$').Count
 if ($lock -cne $k.source.lockSha256 -or $count -ne $k.source.lockPackages) { throw 'fixed lock differs' }
 $r.lock=@{sha256=$lock;packages=$count;mode='upstream-lock'}
 N cargo @('pgrx','init',"--pg$PostgreSqlMajor",$pgConfig,'--no-run')
 N cargo @('fetch','--locked')
 $env:CARGO_NET_OFFLINE='true'
 $out=Join-Path $root 'packages'
 New-Item -ItemType Directory -Path $out | Out-Null
 $timer=[Diagnostics.Stopwatch]::StartNew()
 N cargo @('pgrx','package','--manifest-path',$c.manifestPath,'--package',$c.extension,'--pg-config',$pgConfig,'--out-dir',$out,'--target',$c.target,'--no-default-features','--features',$features)
 $timer.Stop()
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'lock changed' }
 $dlls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter 'wrappers-0.6.4.dll')
 $ctls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter 'wrappers.control')
 $sqls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter 'wrappers--*.sql')
 if ($dlls.Count -ne 1 -or $ctls.Count -ne 1 -or $sqls.Count -ne 1 -or $sqls[0].Name -cne 'wrappers--0.6.4.sql') { throw 'unexpected native output roster' }
 $image=(& dumpbin /headers $dlls[0].FullName | Out-String)
 if ($LASTEXITCODE -ne 0 -or $image -notmatch '8664 machine [(]x64[)]') { throw 'DLL not x64' }
 foreach ($f in @($dlls)+@($ctls)+@($sqls)) { Copy-Item -LiteralPath $f.FullName -Destination $release }
 $r.buildMeasurement=@{elapsedMs=$timer.ElapsedMilliseconds;dllBytes=$dlls[0].Length;dllSha256=(Get-ProbeSha256 $dlls[0].FullName);dllName=$dlls[0].Name}
 # Default 3-argument central smoke receives the source through this actual
 # BuildOutputDir (normal central entry: <extension>/build); no extra env.
 $fixture=Join-Path $fixtureDir 'auth0-source.py'
 Copy-Item -LiteralPath (Join-Path $src $c.fixture.sourcePath) -Destination $fixture
 if ((git hash-object --no-filters -- $fixture).Trim() -cne $c.fixture.sourceGitBlob) { throw 'fixture handoff bytes differ' }
 $r.fixtureGitBlob=$c.fixture.sourceGitBlob
 # The pinned root license applies to this workspace. The private-to-publish wrappers crate
 # does not declare a license field; give the license tools its existing root Apache-2.0
 # text/metadata in scratch, without changing source code or the dependency lock.
 Blob $c.manifestPath $c.manifestGitBlob
 $manifestText=[IO.File]::ReadAllText((Join-Path $src $c.manifestPath))
 $manifestPattern='(?m)^\[package\](\r?\n)'
 if ([regex]::Matches($manifestText,$manifestPattern).Count -ne 1 -or $manifestText -match '(?m)^license\s*=') { throw 'local manifest license metadata preimage mismatch' }
 $metaPatched=[regex]::Replace($manifestText,$manifestPattern,'[package]$1license = "Apache-2.0"$1')
 if ([regex]::Replace($metaPatched,'(?m)^license = "Apache-2.0"\r?\n','') -cne $manifestText) { throw 'local manifest license metadata inverse mismatch' }
 [IO.File]::WriteAllText((Join-Path $src $c.manifestPath),$metaPatched,[Text.UTF8Encoding]::new($false))
 $rootLicenseSha=Get-ProbeSha256 (Join-Path $src $c.licensePath)
 $crateLicense=Join-Path $src 'wrappers/LICENSE'
 if (Test-Path -LiteralPath $crateLicense) { throw 'unexpected existing wrapper crate license' }
 Copy-Item -LiteralPath $c.licensePath -Destination $crateLicense
 if ((Get-ProbeSha256 $crateLicense) -cne $rootLicenseSha) { throw 'local Apache license byte mismatch' }
 $r.localLicenseBinding=@{rootGitBlob=$c.licenseGitBlob;sha256=$rootLicenseSha;metadataOnly=$true}
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'local license metadata changed Cargo.lock' }
 
 
 $accept=@('MIT','Apache-2.0','BSD-2-Clause','BSD-3-Clause','ISC','Zlib','Unicode-3.0','Unicode-DFS-2016','BSL-1.0','CC0-1.0','Unlicense','0BSD','MPL-2.0','PostgreSQL','OpenSSL','NCSA')
 $quoted=($accept | ForEach-Object { '"'+$_+'"' }) -join ', '
 $aboutCfg=Join-Path $root 'about.toml'
 ('accepted = ['+$quoted+"]") | Set-Content -LiteralPath $aboutCfg -Encoding utf8
 $denyCfg=Join-Path $root 'deny.toml'
 ("[licenses]"+[Environment]::NewLine+'allow = ['+$quoted+"]") | Set-Content -LiteralPath $denyCfg -Encoding utf8
 $aboutJson=Join-Path $root 'about.json'
 N cargo @('about','generate','--locked','--offline','--fail','--manifest-path',$c.manifestPath,'--config',$aboutCfg,'--target',$c.target,'--no-default-features','--features',$features,'--format','json','--output-file',$aboutJson)
 N cargo @('deny','--manifest-path',$c.manifestPath,'--target',$c.target,'--no-default-features','--features',$features,'--exclude-dev','--locked','--offline','--config',$denyCfg,'check','licenses')
 $about=Get-Content -Raw -LiteralPath $aboutJson | ConvertFrom-Json
 if (@($about.licenses).Count -lt 1) { throw 'license text missing' }
 $notice=Join-Path $release 'THIRD_PARTY_NOTICES.txt'
 foreach ($lic in $about.licenses) {
  if (-not $lic.text) { throw 'empty dependency license text' }
  ($lic.id+" "+($lic.used_by | ConvertTo-Json -Depth 10 -Compress)+[Environment]::NewLine+$lic.text+[Environment]::NewLine) | Add-Content -LiteralPath $notice -Encoding utf8
 }
 $r.notices=@{originalSupplied=$false;licenseTexts=@($about.licenses).Count;licenseJsonSha256=(Get-ProbeSha256 $aboutJson);noticeSha256=(Get-ProbeSha256 $notice);candidatePolicyOnly=$true}
 $metaText=(& cargo metadata --locked --offline --format-version 1 --manifest-path $c.manifestPath --no-default-features --features $features --filter-platform $c.target | Out-String)
 if ($LASTEXITCODE -ne 0) { throw 'cargo metadata failed' }
 $meta=$metaText | ConvertFrom-Json
 # The selected nonvirtual manifest is the graph root; avoid unrelated wasm/optional workspace members.
 if (-not $meta.resolve.root) { throw 'selected wrapper dependency root missing' }
 $pending=[System.Collections.Generic.Queue[string]]::new()
 $seen=[System.Collections.Generic.HashSet[string]]::new()
 $pending.Enqueue([string]$meta.resolve.root)
 $byId=@{};foreach ($node in $meta.resolve.nodes) { $byId[$node.id]=$node }
 while ($pending.Count -gt 0) {
  $id=$pending.Dequeue()
  if (-not $seen.Add($id)) { continue }
  if (-not $byId.ContainsKey($id)) { throw 'resolved dependency node missing' }
  foreach ($dep in $byId[$id].deps) {
   if (@($dep.dep_kinds | Where-Object { $_.kind -ne 'dev' }).Count -gt 0) { $pending.Enqueue([string]$dep.pkg) }
  }
 }
 $ids=@($seen)
 $r.dependencyGraph=@{root=$c.extension;nonDevClosureCount=$ids.Count}
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'lock changed after license inspection' }

 $r.notices.matchesPriorObservation=($r.notices.noticeSha256 -ceq $k.noticeObservation.sha256)
 $r.success=$true
} finally {
 if ($oldLocation) { Pop-Location }
 $r | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath (Join-Path $BuildOutputDir 'adapter-observation.json') -Encoding utf8
 if (Test-Path -LiteralPath $root) { Remove-Item -LiteralPath $root -Recurse -Force }
}
