param([Parameter(Mandatory=$true)][string]$ConfigPath,[Parameter(Mandatory=$true)][string]$ProbeFeature)
if ($ProbeFeature -cnotmatch '^(stage[123])-pg(1[5-8])$') { throw 'probe feature must be stageN-pgMM' }
$Stage=$Matches[1];$PgMajor=[int]$Matches[2]
$ErrorActionPreference='Stop'
$c=Get-Content -Raw -LiteralPath $ConfigPath | ConvertFrom-Json
$r=[ordered]@{candidateOnly=$true;extension=$c.extension;pgMajor=$PgMajor;measurementStage=$Stage;arch='x64';sourceCommit=$c.commit;stage='initialize';success=$false;formalInclusion=$false;signature=$false;zip=$null}
$receipt=Join-Path $env:RUNNER_TEMP 'candidate-probe-receipt.json'
$root=Join-Path $env:RUNNER_TEMP ('bounded-probe-'+$c.extension)
$running=$false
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
function Download($u,$p,$sha) {
 Invoke-WebRequest -UseBasicParsing -Uri $u -OutFile $p
 if ((Get-ProbeSha256 $p) -cne $sha) { throw 'download digest mismatch' }
}
try {
 if ($c.architecture -ne 'x64' -or -not $c.candidateOnly) { throw 'wrong frame' }
 $stageDef=$c.stages.$Stage
 if ($null -eq $stageDef) { throw 'unknown stage' }
 $pgDef=$c.postgresql.([string]$PgMajor)
 if ($null -eq $pgDef) { throw 'unknown pg major' }
 $fdws=@($stageDef.fdws)
 $features=('pg'+$PgMajor)+','+($fdws -join ',')
 $r.features=@(('pg'+$PgMajor))+$fdws;$r.fdws=$fdws;$r.fdwCount=$fdws.Count;$r.featureScope='candidate experiment only';$r.formalFeatureScopeSelected=$false
 New-Item -ItemType Directory -Path $root | Out-Null
 $r.stage='postgresql'
 $pgZip=Join-Path $root 'postgresql.zip';$pgExtract=Join-Path $root 'pg'
 Download $pgDef.url $pgZip $pgDef.sha256
 Expand-Archive -LiteralPath $pgZip -DestinationPath $pgExtract
 $pgConfigs=@(Get-ChildItem -LiteralPath $pgExtract -Recurse -File -Filter pg_config.exe)
 if ($pgConfigs.Count -ne 1) { throw 'pg_config not unique' }
 $pgBin=$pgConfigs[0].DirectoryName;$pgHome=Split-Path -Parent $pgBin;$pgConfig=$pgConfigs[0].FullName
 $r.pgVersion=(& $pgConfig --version).Trim()
 if ($LASTEXITCODE -ne 0 -or $r.pgVersion -notmatch ('^PostgreSQL '+$PgMajor+'[.]')) { throw 'PG version mismatch' }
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
 foreach ($entry in $c.localManifests) { Blob $entry.path $entry.gitBlob }
 if ($c.lockMode -eq 'upstream-lock') { Blob 'Cargo.lock' $c.lockGitBlob }
 elseif (Test-Path Cargo.lock) { throw 'unexpected upstream lock' }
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
 N cargo @('pgrx','init',('--pg'+$PgMajor),$pgConfig,'--no-run')
 $r.stage='dependency-resolution'
 if ($c.lockMode -eq 'generate-and-freeze-in-run') { N cargo @('generate-lockfile') }
 $lock=Get-ProbeSha256 (Join-Path $src 'Cargo.lock');$count=@(Select-String -LiteralPath Cargo.lock -Pattern '^\[\[package\]\]$').Count
 if ($null -ne $c.expectedLockPackages -and $count -ne $c.expectedLockPackages) { throw 'lock package count mismatch' }
 $r.lock=@{sha256=$lock;packages=$count;mode=$c.lockMode}
 N cargo @('fetch','--locked')
 $env:CARGO_NET_OFFLINE='true'
 $r.stage='build';$out=Join-Path $root 'packages'
 New-Item -ItemType Directory -Path $out | Out-Null
 N cargo @('pgrx','package','--manifest-path',$c.manifestPath,'--package',$c.extension,'--pg-config',$pgConfig,'--out-dir',$out,'--target',$c.target,'--no-default-features','--features',$features)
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
 Copy-Item -LiteralPath $c.licensePath -Destination (Join-Path $payload 'licenses\UPSTREAM-LICENSE')
 foreach ($f in @(Get-ChildItem -LiteralPath $src -File | Where-Object Name -Match '^(NOTICE|COPYRIGHT)([.]|$)')) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $payload 'licenses') }
 $accept=@('MIT','Apache-2.0','Apache-2.0 WITH LLVM-exception','CDLA-Permissive-2.0','BSD-2-Clause','BSD-3-Clause','ISC','Zlib','Unicode-3.0','Unicode-DFS-2016','BSL-1.0','CC0-1.0','Unlicense','0BSD','MPL-2.0','PostgreSQL','OpenSSL','NCSA')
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
 # The bundled DuckDB engine's vendor originals are not Cargo crate license files.
 # Keep original bytes in runner scratch and include their texts in the existing NOTICE.
 $nativeLicenseMembers=@()
 if ($fdws -ccontains 'duckdb_fdw') {
  $native=$c.duckdbNativeLicenses
  if ($null -eq $native -or $native.repository -cne 'duckdb/duckdb' -or
      $native.commit -cnotmatch '^[0-9a-f]{40}$' -or $native.engineVersion -cnotmatch '^[0-9]+\.[0-9]+\.[0-9]+$' -or
      $native.bundledArchive -cne 'duckdb.tar.gz' -or @($native.originals).Count -lt 1) { throw 'DuckDB native license input absent or malformed' }
  $nativePkgs=@($meta.packages | Where-Object { ($_.id -in $ids) -and $_.name -ceq $native.crateName -and $_.version -ceq $native.crateVersion })
  if ($nativePkgs.Count -ne 1) { throw 'DuckDB bundled crate not uniquely resolved' }
  $nativeArchive=Join-Path (Split-Path -Parent $nativePkgs[0].manifest_path) $native.bundledArchive
  if ((Get-Item -LiteralPath $nativeArchive).Length -ne $native.bundledArchiveBytes -or
      (Get-ProbeSha256 $nativeArchive) -cne $native.bundledArchiveSha256) { throw 'DuckDB bundled source archive mismatch' }
  $nativeRootName='licenses/duckdb-v'+$native.engineVersion+'-native'
  $nativeRoot=Join-Path $payload $nativeRootName
  $nativeRows=@()
  $nativePaths=[System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
  foreach ($entry in $native.originals) {
   $rel=[string]$entry.path
   if ($rel -cnotmatch '^(LICENSE|third_party/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*/(?:LICENSE|NOTICES))$' -or -not $nativePaths.Add($rel)) { throw 'DuckDB native license path malformed or duplicate' }
   $dest=Join-Path $nativeRoot $rel
   New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
   $url='https://raw.githubusercontent.com/'+$native.repository+'/'+$native.commit+'/'+$rel
   Download $url $dest $entry.sha256
   if ((Get-Item -LiteralPath $dest).Length -ne $entry.bytes) { throw 'DuckDB native license byte count mismatch' }
   $nativeLicenseMembers+=($nativeRootName+'/'+$rel)
   $nativeRows+=[ordered]@{path=$rel;bytes=$entry.bytes;sha256=$entry.sha256}
   ('duckdb-native '+$native.commit+' '+$rel+' SHA256='+$entry.sha256+[Environment]::NewLine+[IO.File]::ReadAllText($dest)+[Environment]::NewLine) | Add-Content -LiteralPath $notice -Encoding utf8
  }
  $r.duckdbNativeLicenses=[ordered]@{repository=$native.repository;commit=$native.commit;engineVersion=$native.engineVersion;crateVersion=$native.crateVersion;bundledArchiveSha256=$native.bundledArchiveSha256;originalsCount=$nativeRows.Count;originals=$nativeRows}
  $r.notices.noticeSha256=Get-ProbeSha256 $notice
 }
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'lock changed after license inspection' }
 $r.stage='installation'
 foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $payload 'lib') -File)) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pgHome 'lib') }
 foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $payload 'share\extension') -File)) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pgHome 'share\extension') }
 $r.stage='smoke';$data=Join-Path $root 'data';$pgLog=Join-Path $root 'pg.log'
 $env:NO_PROXY='127.0.0.1,localhost'
 N (Join-Path $pgBin 'initdb.exe') @('-D',$data,'-U','postgres','-A','trust','--no-locale')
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
 $lines=@('CREATE EXTENSION wrappers;')
 $handlerName=@{bigquery_fdw='big_query_fdw';clickhouse_fdw='click_house_fdw';dynamodb_fdw='dynamo_db_fdw';s3vectors_fdw='s3_vectors_fdw'}
 foreach ($fdw in $fdws) {
  $h=$fdw; if ($handlerName.ContainsKey($fdw)) { $h=$handlerName[$fdw] }
  $lines += ('CREATE FOREIGN DATA WRAPPER '+$fdw+'_wrapper HANDLER '+$h+'_handler VALIDATOR '+$h+'_validator;')
 }
 $lines += ('DO $$ DECLARE n integer; BEGIN SELECT count(*) INTO n FROM pg_foreign_data_wrapper WHERE fdwname LIKE ''%_fdw_wrapper''; IF n <> '+$fdws.Count+' THEN RAISE EXCEPTION ''fdw count mismatch %'', n; END IF; END $$;')
 $lines += "SELECT 'PROBE_OK';"
 $smoke=Join-Path $root 'smoke.sql'
 $lines | Set-Content -LiteralPath $smoke -Encoding utf8
 N (Join-Path $pgBin 'psql.exe') @('-X','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p','55439','-U','postgres','-d','postgres','-f',$smoke)
 $r.representativeSqlPassed=$true;$r.fdwObjectsCreated=$fdws.Count
 N (Join-Path $pgBin 'pg_ctl.exe') @('-D',$data,'-m','fast','-w','stop')
 $running=$false;
$r.stage='zip';$zip=Join-Path $root 'candidate.zip'
 Compress-Archive -Path (Join-Path $payload '*') -DestinationPath $zip
 $z=[System.IO.Compression.ZipFile]::OpenRead($zip)
 try {
  $entries=@($z.Entries | Where-Object { $_.Length -gt 0 } | ForEach-Object { $_.FullName.Replace('\','/') })
  foreach ($expected in (@( ('lib/'+$dllName), ('share/extension/'+$c.extension+'.control'), 'licenses/UPSTREAM-LICENSE', 'licenses/THIRD_PARTY_NOTICES.txt' ) + $nativeLicenseMembers)) { if ($expected -notin $entries) { throw "ZIP member missing: $expected" } }
  if (@($entries | Where-Object { $_ -like ('share/extension/'+$c.extension+'--*.sql') }).Count -lt 1) { throw 'ZIP SQL missing' }
 } finally { $z.Dispose() }
 $r.zip=@{bytes=(Get-Item -LiteralPath $zip).Length;sha256=(Get-ProbeSha256 $zip);members=$entries.Count;uploaded=$false}
 $r.stage='complete';$r.success=$true
} catch { $r.failure=$_.Exception.Message;throw }
finally {
 try { if ($running) { & (Join-Path $pgBin 'pg_ctl.exe') -D $data -m immediate -w stop | Out-Host } }
 finally {
  $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $receipt -Encoding utf8
  if ($src -and (Get-Location).Path -eq $src) { Pop-Location }
 }
}
