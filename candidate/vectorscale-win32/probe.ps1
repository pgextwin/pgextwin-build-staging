param([Parameter(Mandatory=$true)][string]$ConfigPath)
$ErrorActionPreference='Stop'
$c=Get-Content -Raw -LiteralPath $ConfigPath | ConvertFrom-Json
$r=[ordered]@{candidateOnly=$true;extension=$c.extension;pgMajor=18;arch='x64';sourceCommit=$c.commit;stage='initialize';success=$false;formalInclusion=$false;signature=$false;zip=$null}
$receipt=Join-Path $env:RUNNER_TEMP 'candidate-probe-receipt.json'
$root=Join-Path $env:RUNNER_TEMP ('bounded-probe-'+$c.extension)
$running=$false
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
 $r.stage='postgresql'
 $pgZip=Join-Path $root 'postgresql.zip';$pgExtract=Join-Path $root 'pg'
 Download $c.postgresql.url $pgZip $c.postgresql.sha256
 Expand-Archive -LiteralPath $pgZip -DestinationPath $pgExtract
 $pgConfigs=@(Get-ChildItem -LiteralPath $pgExtract -Recurse -File -Filter pg_config.exe)
 if ($pgConfigs.Count -ne 1) { throw 'pg_config not unique' }
 $pgBin=$pgConfigs[0].DirectoryName;$pgHome=Split-Path -Parent $pgBin;$pgConfig=$pgConfigs[0].FullName
 $r.pgVersion=(& $pgConfig --version).Trim()
 if ($LASTEXITCODE -ne 0 -or $r.pgVersion -notmatch '^PostgreSQL 18[.]7\b') { throw 'PG version mismatch' }
 # Upstream distance/mod.rs and distance_x86.rs explicitly require AVX2 and FMA.
 $r.simdHost=@{processArchitecture=[System.Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture.ToString();avx2=[System.Runtime.Intrinsics.X86.Avx2]::IsSupported;fma=[System.Runtime.Intrinsics.X86.Fma]::IsSupported;unsupportedHostExecuted=$false}
 if ($r.simdHost.processArchitecture -cne 'X64' -or -not $r.simdHost.avx2 -or -not $r.simdHost.fma) { throw 'upstream-required x64 AVX2/FMA unavailable in candidate runner' }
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
 Blob '.cargo/config.toml' '335fd839b36396b934f9d4d29073f2f6032efcbd'
 Blob 'pgvectorscale/src/access_method/distance/mod.rs' 'e4fb41054c4a649cc4eea874d72d67afc12b65ed'
 Blob 'pgvectorscale/src/access_method/distance/distance_x86.rs' '00a0dbd7f9127fdd9cdbd660877c0bd0b4cf39b9'
 # Windows PG17 pgrx bindgen relopt_kind::Type (i32) differs from bits32 (u32).
 # Only the six add_*_reloption kinds arguments observed in Run 52311425142 need conversion.
 $optionsRel='pgvectorscale/src/access_method/options.rs'
 Blob $optionsRel '9a23c392bb70b177393b80ef559aa3f12a154223'
 $optionsPath=Join-Path $src $optionsRel
 $options=[System.IO.File]::ReadAllText($optionsPath)
 $pattern='(pg_sys::add_(?:string|int|real)_reloption\(\r?\n[ \t]*)RELOPT_KIND_TSV,'
 if ([regex]::Matches($options,$pattern).Count -ne 6) { throw 'fixed reloption preimage mismatch' }
 $patchedOptions=[regex]::Replace($options,$pattern,'$1RELOPT_KIND_TSV as pg_sys::bits32,')
 if ($patchedOptions.Replace('RELOPT_KIND_TSV as pg_sys::bits32,','RELOPT_KIND_TSV,') -cne $options) { throw 'reloption patch inverse mismatch' }
 [System.IO.File]::WriteAllText($optionsPath,$patchedOptions,[System.Text.UTF8Encoding]::new($false))
 $r.windowsReloptionPatch=@{sourceBlob='9a23c392bb70b177393b80ef559aa3f12a154223';arguments=6;sha256=(Get-ProbeSha256 $optionsPath);sourceRun=52311425142}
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
 N cargo @('pgrx','init','--pg18',$pgConfig,'--no-run')
 $r.stage='dependency-resolution'
 if ($c.lockMode -eq 'generate-and-freeze-in-run') { N cargo @('generate-lockfile') }
 $lock=Get-ProbeSha256 (Join-Path $src 'Cargo.lock');$count=@(Select-String -LiteralPath Cargo.lock -Pattern '^\[\[package\]\]$').Count
 if ($null -ne $c.expectedLockPackages -and $count -ne $c.expectedLockPackages) { throw 'lock package count mismatch' }
 if ($lock -cne $c.expectedGeneratedLockSha256 -or (Get-Item -LiteralPath (Join-Path $src 'Cargo.lock')).Length -ne $c.expectedGeneratedLockBytes) { throw 'generated lock differs from exact historical #1859 inventory' }
 $r.lock=@{sha256=$lock;packages=$count;bytes=(Get-Item -LiteralPath (Join-Path $src 'Cargo.lock')).Length;mode=$c.lockMode;inventoryPr=1859;historicalMatch=$true}
 N cargo @('fetch','--locked')
 $env:CARGO_NET_OFFLINE='true'
 $r.stage='build';$out=Join-Path $root 'packages'
 New-Item -ItemType Directory -Path $out | Out-Null
 N cargo @('pgrx','package','--manifest-path',$c.manifestPath,'--package',$c.extension,'--pg-config',$pgConfig,'--out-dir',$out,'--target',$c.target,'--no-default-features','--features','pg18')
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
 # PG18 upstream upgrade test supports 0.9.0 only as the preceding version.
 # Confirm the exact packaged update SQL; do not claim an old binary upgrade.
 $upgradeRel='pgvectorscale/sql/vectorscale--0.9.0--0.9.1.sql'
 Blob $upgradeRel '7afc9520c46c4684284eccc90ce4ee4c78ad6ec8'
 $upgradePackaged=Join-Path $payload 'share\extension\vectorscale--0.9.0--0.9.1.sql'
 if (-not (Test-Path -LiteralPath $upgradePackaged -PathType Leaf) -or (Get-ProbeSha256 $upgradePackaged) -cne 'f6319685f750aa81d0b94a3c33d285054a11ff53340b8c71f11a8902ad719de5' -or (Get-Item -LiteralPath $upgradePackaged).Length -ne 9080) { throw 'packaged PG18 update SQL absent or differs from pinned original' }
 $r.upgrade=@{source='0.9.0';target='0.9.1';scriptBytes=9080;scriptSha256=(Get-ProbeSha256 $upgradePackaged);actualOldBinaryUpgrade=$false}
 $r.stage='licenses'
 # Both local crates inherit the fixed upstream root PostgreSQL LICENSE.
 # Make that exact file discoverable to cargo-about/deny without changing the text or manifests.
 Blob 'pgvectorscale/Cargo.toml' '214454530edf863a60a9d68734765895bd982799'
 Blob 'pgvectorscale/pgvectorscale_derive/Cargo.toml' '7887db3e7236e6626ae30863bec194aa8ba3d799'
 Blob 'LICENSE' '96649f79774026ea468940e6957955db7ab97c82'
 $rootLicenseSha=Get-ProbeSha256 (Join-Path $src 'LICENSE')
 foreach ($crateLicense in @('pgvectorscale/LICENSE','pgvectorscale/pgvectorscale_derive/LICENSE')) {
  $targetLicense=Join-Path $src $crateLicense
  if (Test-Path -LiteralPath $targetLicense) { throw 'unexpected existing crate license' }
  Copy-Item -LiteralPath (Join-Path $src 'LICENSE') -Destination $targetLicense
  if ((Get-ProbeSha256 $targetLicense) -cne $rootLicenseSha) { throw 'crate license byte mismatch' }
 }
 $r.localCrateLicenseBinding=@{sourceGitBlob='96649f79774026ea468940e6957955db7ab97c82';sha256=$rootLicenseSha;copies=2;sourceRun=52317457628}
 # The fixed root terms and #1763 classify these two local crates as PostgreSQL.
 # cargo-about's text-only matcher incorrectly returned Cornell-Lossless-JPEG (Run 52320315867).
 # Connect authoritative SPDX metadata without changing dependency sections or the frozen lock.
 foreach ($manifestRel in @('pgvectorscale/Cargo.toml','pgvectorscale/pgvectorscale_derive/Cargo.toml')) {
  $manifestPath=Join-Path $src $manifestRel
  $manifestText=[System.IO.File]::ReadAllText($manifestPath)
  $manifestPattern='(?m)^\[package\](\r?\n)'
  if ([regex]::Matches($manifestText,$manifestPattern).Count -ne 1 -or $manifestText -match '(?m)^license\s*=') { throw 'local manifest metadata preimage mismatch' }
  $metaPatched=[regex]::Replace($manifestText,$manifestPattern,'[package]$1license = "PostgreSQL"$1')
  if ([regex]::Replace($metaPatched,'(?m)^license = "PostgreSQL"\r?\n','') -cne $manifestText) { throw 'manifest metadata inverse mismatch' }
  [System.IO.File]::WriteAllText($manifestPath,$metaPatched,[System.Text.UTF8Encoding]::new($false))
 }
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'local license metadata changed the lock' }
 $r.localCrateLicenseBinding.clarificationSourceRun=52320315867
 Copy-Item -LiteralPath $c.licensePath -Destination (Join-Path $payload 'licenses\UPSTREAM-LICENSE')
 foreach ($f in @(Get-ChildItem -LiteralPath $src -File | Where-Object Name -Match '^(NOTICE|COPYRIGHT)([.]|$)')) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $payload 'licenses') }
 $accept=@('MIT','Apache-2.0','BSD-2-Clause','BSD-3-Clause','ISC','Zlib','Unicode-3.0','Unicode-DFS-2016','BSL-1.0','CC0-1.0','Unlicense','0BSD','MPL-2.0','PostgreSQL','OpenSSL','NCSA')
 $quoted=($accept | ForEach-Object { '"'+$_+'"' }) -join ', '
 $aboutCfg=Join-Path $root 'about.toml'
 ('accepted = ['+$quoted+"]") | Set-Content -LiteralPath $aboutCfg -Encoding utf8
 # cargo-about clarification is limited to exact copied license bytes and the two pinned local crates.
 foreach ($crate in @('vectorscale','pgvectorscale_derive')) {
  @("[$crate.clarify]",'license = "PostgreSQL"',('[['+$crate+'.clarify.files]]'),'path = "LICENSE"',('checksum = "'+$rootLicenseSha+'"')) | Add-Content -LiteralPath $aboutCfg -Encoding utf8
 }
 $denyCfg=Join-Path $root 'deny.toml'
 ("[licenses]"+[Environment]::NewLine+'allow = ['+$quoted+"]") | Set-Content -LiteralPath $denyCfg -Encoding utf8
 $aboutJson=Join-Path $root 'about.json'
 N cargo @('about','generate','--locked','--offline','--fail','--manifest-path',$c.manifestPath,'--config',$aboutCfg,'--target',$c.target,'--no-default-features','--features','pg18','--format','json','--output-file',$aboutJson)
 N cargo @('deny','--manifest-path',$c.manifestPath,'--target',$c.target,'--no-default-features','--features','pg18','--exclude-dev','--locked','--offline','--config',$denyCfg,'check','licenses')
 $about=Get-Content -Raw -LiteralPath $aboutJson | ConvertFrom-Json
 if (@($about.licenses).Count -lt 1) { throw 'license text missing' }
 $notice=Join-Path $payload 'licenses\THIRD_PARTY_NOTICES.txt'
 foreach ($lic in $about.licenses) {
  if (-not $lic.text) { throw 'empty dependency license text' }
  ($lic.id+" "+($lic.used_by | ConvertTo-Json -Depth 10 -Compress)+[Environment]::NewLine+$lic.text+[Environment]::NewLine) | Add-Content -LiteralPath $notice -Encoding utf8
 }
 $r.notices=@{licenseTexts=@($about.licenses).Count;licenseJsonSha256=(Get-ProbeSha256 $aboutJson);noticeSha256=(Get-ProbeSha256 $notice);candidatePolicyOnly=$true}
 $metaText=(& cargo metadata --locked --offline --format-version 1 --manifest-path $c.manifestPath --no-default-features --features pg18 --filter-platform $c.target | Out-String)
 if ($LASTEXITCODE -ne 0) { throw 'cargo metadata failed' }
 $meta=$metaText | ConvertFrom-Json
 $ids=@($meta.resolve.nodes | ForEach-Object id)
 foreach ($pkg in @($meta.packages | Where-Object { $_.id -in $ids })) {
  $dir=Split-Path -Parent $pkg.manifest_path
  foreach ($f in @(Get-ChildItem -LiteralPath $dir -File | Where-Object Name -Match '^(NOTICE|COPYRIGHT)([.]|$)')) {
   Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $payload ('licenses\'+$pkg.name+'-'+$pkg.version+'-'+$f.Name))
  }
 }
 if ((Get-ProbeSha256 (Join-Path $src 'Cargo.lock')) -cne $lock) { throw 'lock changed after license inspection' }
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
 foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $payload 'lib') -File)) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pgHome 'lib') }
 foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $payload 'share\extension') -File)) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pgHome 'share\extension') }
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
 # Fresh-cluster functional run rolls back its own schema/extensions before the
 # exact successful prior representative smoke SQL runs unchanged.
 $r.stage='functional-guarantee'
 $r.functional = & (Join-Path $PSScriptRoot 'tests/smoke-test.ps1') -PgRoot $pgHome -PgPort 55439 -PostgreSqlMajor 18 -ExistingProbeServer -ExistingProbeDataDir $data
 $r.stage='smoke'
 Write-Host 'pg_ctl parent exited; executing representative SQL'
 $smoke=Join-Path $root 'smoke.sql'
 $c.smokeSql | Set-Content -LiteralPath $smoke -Encoding utf8
 N (Join-Path $pgBin 'psql.exe') @('-X','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p','55439','-U','postgres','-d','postgres','-f',$smoke)
 N (Join-Path $pgBin 'pg_ctl.exe') @('-D',$data,'-m','fast','-w','stop')
 if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) { throw 'probe server still running' }
 $r.functional.serverStopped=$true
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
} catch { $r.failure=$_.Exception.Message;throw }
finally {
 if ($running) { & (Join-Path $pgBin 'pg_ctl.exe') -D $data -m immediate -w stop | Out-Host }
 $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $receipt -Encoding utf8
 if ($src -and (Get-Location).Path -eq $src) { Pop-Location }
}
