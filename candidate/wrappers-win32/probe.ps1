param([Parameter(Mandatory=$true)][string]$ConfigPath,[Parameter(Mandatory=$true)][string]$ProbeFeature)
$ErrorActionPreference='Stop'
$c=Get-Content -Raw -LiteralPath $ConfigPath | ConvertFrom-Json
$r=[ordered]@{candidateOnly=$true;extension=$c.extension;pgMajor=19;arch='x64';sourceCommit=$c.commit;stage='initialize';success=$false;formalInclusion=$false;signature=$false;zip=$null}
$receipt=Join-Path $env:RUNNER_TEMP 'candidate-probe-receipt.json'
$root=Join-Path $env:RUNNER_TEMP ('bounded-probe-'+$c.extension)
$running=$false
$fixtureProcess=$null
$cargoOverrideCreated=$false
$cargoScratchConfig=$null
$launcher=Join-Path $PSScriptRoot 'fixture_server.py'
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
function Get-ProbeSha256($p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Blob($p,$expected) { if ((git hash-object -- $p).Trim() -cne $expected) { throw "source blob mismatch: $p" } }
function Apply-ExactProbeCasts([string]$Rel,[string]$ExpectedBlob,[object[]]$Edits) {
 Blob $Rel $ExpectedBlob
 $full=Join-Path $src $Rel
 $before=[IO.File]::ReadAllText($full)
 $after=$before
 foreach ($edit in $Edits) {
  $beforeCount=[regex]::Matches($after,[regex]::Escape($edit.before)).Count
  if ($beforeCount -ne 1) { throw "logged source preimage mismatch: $Rel (matches=$beforeCount)" }
  $after=$after.Replace($edit.before,$edit.after)
 }
 $inverse=$after
 for ($i=$Edits.Count-1;$i -ge 0;$i--) {
  $postCount=[regex]::Matches($inverse,[regex]::Escape($Edits[$i].after)).Count
  if ($postCount -ne 1) { throw "source edit postimage mismatch: $Rel (matches=$postCount)" }
  $inverse=$inverse.Replace($Edits[$i].after,$Edits[$i].before)
 }
 if ($inverse -cne $before) { throw 'source edit inverse mismatch' }
 [IO.File]::WriteAllText($full,$after,[Text.UTF8Encoding]::new($false))
 return @{path=$Rel;sourceBlob=$ExpectedBlob;edits=$Edits.Count;postSha256=(Get-ProbeSha256 $full)}
}
function Download($u,$p,$sha) {
 Invoke-WebRequest -UseBasicParsing -Uri $u -OutFile $p
 if ((Get-ProbeSha256 $p) -cne $sha) { throw 'download digest mismatch' }
}
try {
 if ($c.pgMajor -ne 19 -or $c.architecture -ne 'x64' -or -not $c.candidateOnly) { throw 'wrong frame' }
 if ($ProbeFeature -cne $c.probeFeature) { throw 'explicit candidate feature selection differs from this probe' }
 $features='pg19,'+$ProbeFeature
 $r.features=@('pg19',$ProbeFeature);$r.featureScope='candidate experiment only';$r.formalFeatureScopeSelected=$false
 New-Item -ItemType Directory -Path $root | Out-Null
 $r.stage='postgresql'
 $pgZip=Join-Path $root 'postgresql.zip';$pgExtract=Join-Path $root 'pg'
 Download $c.postgresql.url $pgZip $c.postgresql.sha256
 Expand-Archive -LiteralPath $pgZip -DestinationPath $pgExtract
 $pgConfigs=@(Get-ChildItem -LiteralPath $pgExtract -Recurse -File -Filter pg_config.exe)
 if ($pgConfigs.Count -ne 1) { throw 'pg_config not unique' }
 $pgBin=$pgConfigs[0].DirectoryName;$pgHome=Split-Path -Parent $pgBin;$pgConfig=$pgConfigs[0].FullName
 $r.pgVersion=(& $pgConfig --version).Trim()
 if ($LASTEXITCODE -ne 0 -or $r.pgVersion -notmatch '^PostgreSQL 19[.]0\b') { throw 'PG version mismatch' }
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
 Blob $c.fixture.sourcePath $c.fixture.sourceGitBlob
 Blob $c.fixture.upstreamTestPath $c.fixture.upstreamTestBlob
 foreach ($entry in $c.localManifests) { Blob $entry.path $entry.gitBlob }
 if ($c.lockMode -eq 'upstream-lock') { Blob 'Cargo.lock' $c.lockGitBlob }
 elseif (Test-Path Cargo.lock) { throw 'unexpected upstream lock' }
 # Independent PG19 experiment: upstream v0.6.4 advertises through PG18 only.
 # Fixed pgrx 0.19.2 declares pg19. PG19.0 pathnode/PathKey declarations and assigned FDW callback signatures match the relevant PG18 forms; no dependency bump.
 # Extend only exact feature selectors; keep previously measured import enum casts; sort normalizes its small comparison enum to u32 on PG19.
 # Run 52377508858 failed an exact source preimage check before compilation. Use explicit LF for multi-line edits,
 # independent of the Windows checkout line endings of this probe script; source blob/inverse checks stay strict.
 $r.windowsTypeCasts=@{sourceRun=52362891302;sourceFiles=@(
 (Apply-ExactProbeCasts 'supabase-wrappers/src/import_foreign_schema.rs' 'a3f7b31a538b11c8d9d12ffe06a6fb39a012596b' @(
  @{before='    FdwImportSchemaAll = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_ALL,';after='    FdwImportSchemaAll = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_ALL as u32,'},
  @{before='    FdwImportSchemaLimitTo = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_LIMIT_TO,';after='    FdwImportSchemaLimitTo = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_LIMIT_TO as u32,'},
  @{before='    FdwImportSchemaExcept = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_EXCEPT,';after='    FdwImportSchemaExcept = pgrx::pg_sys::ImportForeignSchemaType::FDW_IMPORT_SCHEMA_EXCEPT as u32,'}
 ))
 )}
 $r.pg19Compatibility=@{upstreamPg19Declared=$false;experimental=$true;sourceFiles=@(
 (Apply-ExactProbeCasts 'wrappers/Cargo.toml' '1416362ae7142ca22b4de586c96d2552f88c0e44' @(
  @{before='pg18 = ["pgrx/pg18", "pgrx-tests/pg18", "supabase-wrappers/pg18"]';after=('pg18 = ["pgrx/pg18", "pgrx-tests/pg18", "supabase-wrappers/pg18"]' + [char]10 + 'pg19 = ["pgrx/pg19", "pgrx-tests/pg19", "supabase-wrappers/pg19"]')}
 ))
 (Apply-ExactProbeCasts 'supabase-wrappers/Cargo.toml' 'f12b11966a2561725b0f125aa964a0261199b310' @(
  @{before='pg18 = ["pgrx/pg18"]';after=('pg18 = ["pgrx/pg18"]' + [char]10 + 'pg19 = ["pgrx/pg19"]')}
 ))
 (Apply-ExactProbeCasts 'supabase-wrappers/src/interface.rs' '13f8ab05684972521199e26cda4624eeba47d296' @(
  @{before=('                feature = "pg18"' + [char]10 + '');after=('                feature = "pg18",' + [char]10 + '                feature = "pg19"' + [char]10 + '')}
 ))
 (Apply-ExactProbeCasts 'supabase-wrappers/src/lib.rs' '0fc483d58d7756ac2ec7cf2037062a6c088b5e7a' @(
  @{before=('    feature = "pg18"' + [char]10 + '');after=('    feature = "pg18",' + [char]10 + '    feature = "pg19"' + [char]10 + '')}
 ))
 (Apply-ExactProbeCasts 'supabase-wrappers/src/scan.rs' '2aacb2457d6759a680f3a7498e2baee645385195' @(
  @{before='#[cfg(feature = "pg18")]';after='#[cfg(any(feature = "pg18", feature = "pg19"))]'},
  @{before='#[cfg(any(feature = "pg17", feature = "pg18"))]';after='#[cfg(any(feature = "pg17", feature = "pg18", feature = "pg19"))]'}
 ))
 (Apply-ExactProbeCasts 'supabase-wrappers/src/upper.rs' '9467d66c3d7572f91c4bea28fb2e838680219e4f' @(
  @{before='#[cfg(feature = "pg18")]';after='#[cfg(any(feature = "pg18", feature = "pg19"))]'},
  @{before='#[cfg(any(feature = "pg17", feature = "pg18"))]';after='#[cfg(any(feature = "pg17", feature = "pg18", feature = "pg19"))]'}
 ))
 (Apply-ExactProbeCasts 'supabase-wrappers/src/sort.rs' '6d008ddb0b93cacb0d9ddea4a5a7c3a32a6f0bf2' @(
  @{before='#[cfg(feature = "pg18")]';after='#[cfg(any(feature = "pg18", feature = "pg19"))]'},
  @{before='#[cfg(not(feature = "pg18"))]';after='#[cfg(not(any(feature = "pg18", feature = "pg19")))]'},
  @{before='                reversed: (*pathkey).pk_cmptype == pg_sys::BTGreaterStrategyNumber,';after='                reversed: (*pathkey).pk_cmptype as u32 == pg_sys::BTGreaterStrategyNumber,'}
 ))
 )}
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
 N cargo @('pgrx','init','--pg19',$pgConfig,'--no-run')
 $r.stage='dependency-resolution'
 if ($c.lockMode -eq 'generate-and-freeze-in-run') { N cargo @('generate-lockfile') }
 $lock=Get-ProbeSha256 (Join-Path $src 'Cargo.lock');$count=@(Select-String -LiteralPath Cargo.lock -Pattern '^\[\[package\]\]$').Count
 if ($null -ne $c.expectedLockPackages -and $count -ne $c.expectedLockPackages) { throw 'lock package count mismatch' }
 $r.lock=@{sha256=$lock;packages=$count;mode=$c.lockMode}
 N cargo @('fetch','--locked')
 # Run 52382344496 passed the C11 shim then hit three E0308 root aliases in pgrx-pg-sys 0.19.2.
 # Backport exactly the three casts from merged pgrx #2524 using the byte-pinned crate already fetched into this run's isolated CARGO_HOME.
 # The official Cargo paths override keeps the dependency manifest and lock unchanged; registry bytes are never edited.
 $aliasFix=$c.windowsPg19PgrxAliasBackport
 $actualLockBlob=(& git hash-object --no-filters (Join-Path $src 'Cargo.lock')).Trim()
 if ($LASTEXITCODE -ne 0 -or $actualLockBlob -cne $aliasFix.crate.lockBlob -or $c.pgrxVersion -cne $aliasFix.crate.version) { throw 'pgrx backport lock or crate version mismatch' }
 $cachedCrates=@(Get-ChildItem -LiteralPath (Join-Path $env:CARGO_HOME 'registry\cache') -Recurse -File -Filter $aliasFix.crate.cacheFile)
 if ($cachedCrates.Count -ne 1) { throw 'locked pgrx-pg-sys cached crate missing or ambiguous' }
 $pgrxCrateHash=Get-ProbeSha256 $cachedCrates[0].FullName
 if ($pgrxCrateHash -cne $aliasFix.crate.sha256) { throw 'locked pgrx-pg-sys cached crate SHA mismatch' }
 N 'tar.exe' @('-xzf',$cachedCrates[0].FullName,'-C',$root)
 $crateRoot=Join-Path $root 'pgrx-pg-sys-0.19.2'
 $includeRs=Join-Path $crateRoot 'src\include.rs'
 $pgrxIncludeBefore=Get-ProbeSha256 $includeRs
 $includeBlob=(& git hash-object --no-filters $includeRs).Trim()
 if ($LASTEXITCODE -ne 0 -or $includeBlob -cne $aliasFix.include.preimageBlob -or $pgrxIncludeBefore -cne $aliasFix.include.preimageSha256) { throw 'pgrx include.rs preimage mismatch' }
 $utf8=[Text.UTF8Encoding]::new($false,$true)
 $includeText=[IO.File]::ReadAllText($includeRs,$utf8)
 $oldAliases=@(
  '        pub const BUFFER_LOCK_UNLOCK: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_UNLOCK;',
  '        pub const BUFFER_LOCK_SHARE: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_SHARE;',
  '        pub const BUFFER_LOCK_EXCLUSIVE: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_EXCLUSIVE;'
 ) -join "`n"
 $newAliases=@(
  '        pub const BUFFER_LOCK_UNLOCK: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_UNLOCK as u32;',
  '        pub const BUFFER_LOCK_SHARE: u32 = crate::pg19::BufferLockMode::BUFFER_LOCK_SHARE as u32;',
  '        pub const BUFFER_LOCK_EXCLUSIVE: u32 =',
  '            crate::pg19::BufferLockMode::BUFFER_LOCK_EXCLUSIVE as u32;'
 ) -join "`n"
 $firstAlias=$includeText.IndexOf($oldAliases,[StringComparison]::Ordinal)
 if ($firstAlias -lt 0 -or $firstAlias -ne $includeText.LastIndexOf($oldAliases,[StringComparison]::Ordinal)) { throw 'pgrx alias preimage not unique' }
 $patchedInclude=$includeText.Replace($oldAliases,$newAliases)
 if ($patchedInclude.Replace($newAliases,$oldAliases) -cne $includeText) { throw 'pgrx alias inverse mismatch' }
 [IO.File]::WriteAllText($includeRs,$patchedInclude,$utf8)
 $pgrxIncludeAfter=Get-ProbeSha256 $includeRs
 $patchedBlob=(& git hash-object --no-filters $includeRs).Trim()
 if ($LASTEXITCODE -ne 0 -or $patchedBlob -cne $aliasFix.include.postimageBlob -or $pgrxIncludeAfter -cne $aliasFix.include.postimageSha256) { throw 'pgrx include.rs postimage mismatch' }
 $cargoScratch=Join-Path $root '.cargo'
 New-Item -ItemType Directory -Path $cargoScratch | Out-Null
 $cargoScratchConfig=Join-Path $cargoScratch 'config.toml'
 [IO.File]::WriteAllText($cargoScratchConfig,'paths = ["pgrx-pg-sys-0.19.2"]' + [char]10,$utf8)
 $cargoOverrideCreated=$true
 $r.pgrxAliasBackport=@{sourceRun=52382344496;officialPr=2524;crateVersion=$aliasFix.crate.version;originalCrateSha256=$pgrxCrateHash;includeBeforeSha256=$pgrxIncludeBefore;includeAfterSha256=$pgrxIncludeAfter;casts=3;mode='scratch Cargo paths';registryMutated=$false;modifiedDependency=$true}
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'pgrx alias backport changed lock' }
 Write-Host 'PG19 pgrx-pg-sys 0.19.2 exact three-cast scratch backport prepared; original lock preserved'
 $env:CARGO_NET_OFFLINE='true'
 $r.stage='build';$out=Join-Path $root 'packages'
 New-Item -ItemType Directory -Path $out | Out-Null
 # Run 52378740427: fixed PG19.0 headers use C11 _Noreturn and alignas; cc-rs invoked cl.exe without a C standard.
 # PostgreSQL REL_19_0 meson.build selects /std:c11 for MSVC. Apply it only to this PG19 child build.
 $cflagsKey='CFLAGS_x86_64-pc-windows-msvc'
 $savedCflags=[Environment]::GetEnvironmentVariable($cflagsKey,'Process')
 $cflagsKeys=@($cflagsKey,'CFLAGS_x86_64_pc_windows_msvc','HOST_CFLAGS','CFLAGS')
 $hadCflags=@($cflagsKeys | Where-Object { $null -ne [Environment]::GetEnvironmentVariable($_,'Process') }).Count -gt 0
 # cc 1.2.43 suppresses default warning flags when CFLAGS exists; preserve observed /W4 if none was set.
 $standardFlags=if ($hadCflags) { '/std:c11' } else { '/W4 /std:c11' }
 $r.cshimCompilerMode=@{sourceRun=52378740427;standard='/std:c11';preservedDefaultW4=(-not $hadCflags);restored=$false}
 try {
  $pg19Cflags=($savedCflags+' '+$standardFlags).Trim()
  [Environment]::SetEnvironmentVariable($cflagsKey,$pg19Cflags,'Process')
  Write-Host 'PG19 MSVC C standard: /std:c11 (isolated cargo pgrx package)'
  N cargo @('pgrx','package','--manifest-path',$c.manifestPath,'--package',$c.extension,'--pg-config',$pgConfig,'--out-dir',$out,'--target',$c.target,'--no-default-features','--features',$features)
 } finally {
  [Environment]::SetEnvironmentVariable($cflagsKey,$savedCflags,'Process')
  $r.cshimCompilerMode.restored=$true
 }
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'lock changed' }
 $dllName=$c.extension+'-'+$c.packageVersion+'.dll'
 $dlls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter $dllName)
 $ctls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter ($c.extension+'.control'))
 $sqls=@(Get-ChildItem -LiteralPath $out -Recurse -File -Filter ($c.extension+'--*.sql'))
 if ($dlls.Count -ne 1 -or $ctls.Count -ne 1 -or $sqls.Count -lt 1) { throw 'payload missing/ambiguous' }
 $image=(& dumpbin /headers $dlls[0].FullName | Out-String)
 if ($LASTEXITCODE -ne 0 -or $image -notmatch '8664 machine [(]x64[)]') { throw 'DLL not x64' }
 $payload=Join-Path $root 'candidate'
 New-Item -ItemType Directory -Path (Join-Path $payload 'lib'),(Join-Path $payload 'share\extension'),(Join-Path $payload 'licenses') | Out-Null
 Copy-Item -LiteralPath $dlls[0].FullName -Destination (Join-Path $payload 'lib')
 Copy-Item -LiteralPath $ctls[0].FullName -Destination (Join-Path $payload 'share\extension')
 foreach ($f in $sqls) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $payload 'share\extension') }
 $r.stage='licenses'
 # The pinned root license applies to this workspace. The wrappers crate lacks a license field;
 # connect the same root license metadata only after checking the PG19 manifest postimage.
 $manifestCompat=@($r.pg19Compatibility.sourceFiles | Where-Object { $_.path -ceq $c.manifestPath })
 if ($manifestCompat.Count -ne 1 -or (Get-ProbeSha256 (Join-Path $src $c.manifestPath)) -cne $manifestCompat[0].postSha256) { throw 'PG19 manifest postimage mismatch before license metadata' }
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
 Copy-Item -LiteralPath $c.licensePath -Destination (Join-Path $payload 'licenses\UPSTREAM-LICENSE')
 foreach ($f in @(Get-ChildItem -LiteralPath $src -File | Where-Object Name -Match '^(NOTICE|COPYRIGHT)([.]|$)')) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $payload 'licenses') }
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
 $notice=Join-Path $payload 'licenses\THIRD_PARTY_NOTICES.txt'
 foreach ($lic in $about.licenses) {
  if (-not $lic.text) { throw 'empty dependency license text' }
  ($lic.id+" "+($lic.used_by | ConvertTo-Json -Depth 10 -Compress)+[Environment]::NewLine+$lic.text+[Environment]::NewLine) | Add-Content -LiteralPath $notice -Encoding utf8
 }
 $r.notices=@{licenseTexts=@($about.licenses).Count;licenseJsonSha256=(Get-ProbeSha256 $aboutJson);noticeSha256=(Get-ProbeSha256 $notice);candidatePolicyOnly=$true}
 $metaText=(& cargo metadata --locked --offline --format-version 1 --manifest-path $c.manifestPath --no-default-features --features $features --filter-platform $c.target | Out-String)
 if ($LASTEXITCODE -ne 0) { throw 'cargo metadata failed' }
 $meta=$metaText | ConvertFrom-Json
 $resolvedPgSys=@($meta.packages | Where-Object { $_.name -ceq 'pgrx-pg-sys' -and $_.version -ceq '0.19.2' })
 $r.pgrxAliasBackport.scratchManifestObservedByMetadata=(@($resolvedPgSys | Where-Object { [IO.Path]::GetFullPath($_.manifest_path) -ieq [IO.Path]::GetFullPath((Join-Path $crateRoot 'Cargo.toml')) }).Count -eq 1)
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
 foreach ($pkg in @($meta.packages | Where-Object { $_.id -in $ids })) {
  $dir=Split-Path -Parent $pkg.manifest_path
  foreach ($f in @(Get-ChildItem -LiteralPath $dir -File | Where-Object Name -Match '^(NOTICE|COPYRIGHT)([.]|$)')) {
   Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $payload ('licenses\'+$pkg.name+'-'+$pkg.version+'-'+$f.Name))
  }
 }
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'lock changed after license inspection' }
 $r.stage='installation'
 foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $payload 'lib') -File)) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pgHome 'lib') }
 foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $payload 'share\extension') -File)) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pgHome 'share\extension') }
 $r.stage='smoke';$data=Join-Path $root 'data';$pgLog=Join-Path $root 'pg.log'
 # Run the fixed upstream Auth0 fixture handler, using a local-only binding.
 $python=(Get-Command python.exe -ErrorAction Stop).Source
 $fixtureScript=Join-Path $src $c.fixture.sourcePath
 $fixtureProcess=Start-Process -FilePath $python -ArgumentList @('-u',('"'+$launcher+'"'),('"'+$fixtureScript+'"')) -PassThru -NoNewWindow -RedirectStandardOutput (Join-Path $root 'fixture.stdout') -RedirectStandardError (Join-Path $root 'fixture.stderr')
 $ready=$false
 for ($i=0;$i -lt 30;$i++) {
  if ($fixtureProcess.HasExited) { throw 'upstream loopback fixture exited before ready' }
  try { $check=Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:3796/' -NoProxy -TimeoutSec 2; if ($check.StatusCode -eq 200) { $ready=$true;break } } catch { Start-Sleep -Seconds 1 }
 }
 if (-not $ready) { throw 'upstream loopback fixture readiness failed' }
 $env:NO_PROXY='127.0.0.1,localhost';$r.fixture=@{sourceGitBlob=$c.fixture.sourceGitBlob;loopbackOnly=$true;feature=$ProbeFeature;liveService=$false}
 N (Join-Path $pgBin 'initdb.exe') @('-D',$data,'-U','postgres','-A','trust','--no-locale')
 # Run 52316201384 printed "server started" then the native PowerShell pipeline never returned.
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
 Write-Host 'pg_ctl parent exited; executing representative SQL'
 $smoke=Join-Path $root 'smoke.sql'
 $c.smokeSql | Set-Content -LiteralPath $smoke -Encoding utf8
 N (Join-Path $pgBin 'psql.exe') @('-X','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p','55439','-U','postgres','-d','postgres','-f',$smoke)
 $r.representativeSqlPassed=$true
 N (Join-Path $pgBin 'pg_ctl.exe') @('-D',$data,'-m','fast','-w','stop')
 $running=$false;$r.stage='zip';$zip=Join-Path $root 'candidate.zip'
 Compress-Archive -Path (Join-Path $payload '*') -DestinationPath $zip
 $z=[System.IO.Compression.ZipFile]::OpenRead($zip)
 try {
  $entries=@($z.Entries | Where-Object { $_.Length -gt 0 } | ForEach-Object { $_.FullName.Replace('\','/') })
  foreach ($expected in @( ('lib/'+$dllName), ('share/extension/'+$c.extension+'.control'), 'licenses/UPSTREAM-LICENSE', 'licenses/THIRD_PARTY_NOTICES.txt' )) { if ($expected -notin $entries) { throw "ZIP member missing: $expected" } }
  if (@($entries | Where-Object { $_ -like ('share/extension/'+$c.extension+'--*.sql') }).Count -lt 1) { throw 'ZIP SQL missing' }
 } finally { $z.Dispose() }
 $r.zip=@{bytes=(Get-Item -LiteralPath $zip).Length;sha256=(Get-ProbeSha256 $zip);members=$entries.Count;uploaded=$false}
 if (-not $fixtureProcess.HasExited) { $fixtureProcess.Kill(); if (-not $fixtureProcess.WaitForExit(10000)) { throw 'local fixture did not exit' } }
 $r.fixture.stopped=$true
 $r.stage='complete';$r.success=$true
} catch { $r.failure=$_.Exception.Message;throw }
finally {
 try {
  if ($fixtureProcess) { try { if (-not $fixtureProcess.HasExited) { $fixtureProcess.Kill(); if (-not $fixtureProcess.WaitForExit(10000)) { throw 'local fixture did not exit' } } } finally { $fixtureProcess.Dispose() } }
 } finally {
  try { if ($running) { & (Join-Path $pgBin 'pg_ctl.exe') -D $data -m immediate -w stop | Out-Host } }
  finally {
   try { if ($cargoOverrideCreated) { Remove-Item -LiteralPath $cargoScratchConfig -Force } }
   finally {
    $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $receipt -Encoding utf8
    if ($src -and (Get-Location).Path -eq $src) { Pop-Location }
   }
  }
 }
}
