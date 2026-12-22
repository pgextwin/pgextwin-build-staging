. "$PSScriptRoot/common.ps1"
$p=Get-Content "$ROOT\inputs.json" -Raw|ConvertFrom-Json
getfile $p.jdk.url "$D\jdk.zip" $p.jdk.sha256
if((Get-Item "$D\jdk.zip").Length -ne $p.jdk.bytes){throw 'JDK wrong length'}
getfile $p.maven.url "$D\mvn.tar.gz" $p.maven.sha512 SHA512
Expand-Archive "$D\jdk.zip" -DestinationPath "$D\jdk"
tar -xzf "$D\mvn.tar.gz" -C $D;chk tar
$env:JAVA_HOME=(Get-ChildItem "$D\jdk" -Directory -Filter 'jdk-21.0.13.1+2*').FullName
$env:PATH="$env:JAVA_HOME\bin;$env:PATH"
if((sha "$env:JAVA_HOME\bin\server\jvm.dll") -ne $p.jdk.jvmSHA){throw 'wrong JVM'}
$env:MAVEN_OPTS='-Duser.home='+$D+'\maven-home'
$env:MAVEN_ARGS='';$env:JAVA_TOOL_OPTIONS=''
$mvn="$D\apache-maven-3.9.16\bin\mvn.cmd"
git init --quiet src;chk git
git -C src fetch --quiet --no-tags --depth=1 $p.source.url $p.source.commit;chk fetch
if((& git -C src rev-parse 'FETCH_HEAD^{tree}').Trim() -ne $p.source.tree){throw 'source tree mismatch'}
if((& git -C src rev-parse FETCH_HEAD).Trim() -ne $p.source.commit){throw 'source commit mismatch'}
$blob=(& git -C src rev-parse 'FETCH_HEAD:COPYRIGHT').Trim(); chk 'notice blob id'
if($blob -cne $p.source.copyrightGitBlob){throw "unexpected notice blob $blob"}
# CRC, text conversion and shell encoding are separate: copy the raw git object as bytes.
$start=[Diagnostics.ProcessStartInfo]::new()
$start.FileName=(Get-Command git.exe).Source
foreach($arg in @('-C',"$D\src",'cat-file','blob',$blob)){[void]$start.ArgumentList.Add($arg)}
$start.UseShellExecute=$false;$start.RedirectStandardOutput=$true
$proc=[Diagnostics.Process]::Start($start)
try {
 $raw=[IO.File]::Open("$D\COPYRIGHT.blob",[IO.FileMode]::CreateNew)
 try{$proc.StandardOutput.BaseStream.CopyTo($raw)}finally{$raw.Dispose()}
 $proc.WaitForExit(); if($proc.ExitCode -ne 0){throw 'git cat-file failed'}
} finally {$proc.Dispose()}
$rawsha=sha "$D\COPYRIGHT.blob"
if($rawsha -cne $p.source.copyrightSHA256 -or (Get-Item "$D\COPYRIGHT.blob").Length -ne $p.source.copyrightBytes){throw "wrong canonical COPYRIGHT: blob=$blob sha=$rawsha"}
# The archived view must match the same bytes before extraction. Never accept a second hash or rewrite the notice.
git -c core.autocrlf=false -c core.eol=lf -C src archive --format=zip --output "$D\src.zip" FETCH_HEAD;chk archive
$z=[IO.Compression.ZipFile]::OpenRead("$D\src.zip")
try {
 $noticeEntries=@($z.Entries|Where-Object FullName -ceq 'COPYRIGHT')
 if($noticeEntries.Count -ne 1 -or $noticeEntries[0].Length -ne $p.source.copyrightBytes){throw "archive notice length/count mismatch: blob=$blob count=$($noticeEntries.Count)"}
 $stream=$noticeEntries[0].Open()
 try{$ash=(Get-FileHash -Algorithm SHA256 -InputStream $stream).Hash.ToLowerInvariant()}finally{$stream.Dispose()}
 if($ash -cne $rawsha){throw "archive notice mismatch: raw=$rawsha extracted-stream=$ash"}
} finally {$z.Dispose()}
Write-Host "NOTICE_EXACT_OK blob=$blob length=$($p.source.copyrightBytes) sha256=$rawsha"
$receipt.noticeGitBlob=$blob;$receipt.noticeRawSHA=$rawsha;$receipt.noticeArchiveSHA=$ash
$n=Get-Content -Raw -LiteralPath "$ROOT/native-inputs.json"|ConvertFrom-Json
# Do not run the Java-only online/offline rehearsal again; materialize native build inputs once.
$kit="$D/pgsdk.zip";getfile $n.sdk.url $kit $n.sdk.sha256
if((Get-Item -LiteralPath $kit).Length -ne $n.sdk.bytes){throw 'EDB archive size mismatch'}
Expand-Archive -LiteralPath $kit -DestinationPath "$D/edb"
$pgroot=(Resolve-Path -LiteralPath "$D/edb/pgsql").Path
foreach($file in $n.sdk.members){
 $fp=Join-Path $pgroot $file.path
 if((sha $fp) -cne $file.sha256){throw "wrong EDB file: $($file.path)"}
}
foreach($file in $n.jdkMemberSHA){if((sha (Join-Path $env:JAVA_HOME $file.path)) -cne $file.sha256){throw "wrong JDK file: $($file.path)"}}
function samepath([string]$x,[string]$y){return [IO.Path]::GetFullPath($x).TrimEnd('\') -ieq [IO.Path]::GetFullPath($y).TrimEnd('\')}
$pgcfg=Join-Path $pgroot bin/pg_config.exe
if((& $pgcfg --version).Trim() -cne 'PostgreSQL 19.0'){throw 'PG 19.0 required'};chk 'pg_config version'
foreach($kv in $n.sdk.pgconfigPaths){
 $val=(& $pgcfg $kv.argument).Trim();chk $kv.argument
 if(!(samepath $val (Join-Path $pgroot $kv.expected))){throw "mixed PG SDK $($kv.argument)=$val"}
}
$vswhere=Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
$vs=(& $vswhere -latest -products '*' -version '[17.0,18.0)' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath);chk vswhere
if(!($vs -is [string]) -or !(Test-Path -LiteralPath $vs)){throw 'VS2022 x64 tools required'}
$vcvars=Join-Path $vs 'VC/Auxiliary/Build/vcvars64.bat'
$lines=(& $env:ComSpec /d /c ("call `""+$vcvars+"`" >nul && set"));chk vcvars64
foreach($line in $lines){$i=$line.IndexOf('=');if($i -gt 0){[Environment]::SetEnvironmentVariable($line.Substring(0,$i),$line.Substring($i+1),'Process')}}
if($env:VSCMD_ARG_TGT_ARCH -notin @('x64','amd64') -or !$env:VCINSTALLDIR -or $env:MSYSTEM){throw 'no pure MSVC x64 environment'}
$tool=@{}
foreach($exe in @('cl.exe','link.exe','dumpbin.exe')){
 $where=(Get-Command -Name $exe -CommandType Application -ErrorAction Stop|Select-Object -First 1).Source
 if(!$where.StartsWith($vs+'\',[StringComparison]::OrdinalIgnoreCase)){throw "foreign tool: $exe"}
 $tool[$exe]=[ordered]@{version=(Get-Item -LiteralPath $where).VersionInfo.FileVersion;sha256=(sha $where);path=$where.Substring($vs.Length+1)}
}
$baseDir="$D/native-src";Expand-Archive -LiteralPath "$D/src.zip" -DestinationPath $baseDir
if((sha "$baseDir/COPYRIGHT") -cne $p.source.copyrightSHA256){throw 'source notice mismatch'}
Set-Location -LiteralPath $baseDir
$sourceFiles=@(Get-ChildItem pljava-so/src/main/c -File -Recurse -Filter '*.c')
$stems=@($sourceFiles|ForEach-Object BaseName|Sort-Object -Unique)
if($sourceFiles.Count -ne 54 -or $stems.Count -ne 54){throw 'upstream translation units mismatch'}
$common=@('-B','-ntp','-C','-s',"$ROOT/settings-public-central-only.xml",'-gs',"$ROOT/settings-empty.xml","-Dmaven.repo.local=$D/deps",'-Dproject.build.outputTimestamp=2025-09-29T00:00:00Z',"-Dpgsql.pgconfig=$pgcfg")
function mbuild($phase,$extra){
 $log=Join-Path $D ($phase+'.log')
 & $mvn @common @extra *> $log
 if($LASTEXITCODE -ne 0){
  $exit=$LASTEXITCODE
  $diags=@(Get-Content -LiteralPath $log|Select-String -Pattern '(?i)\b(?:fatal error|error)\s+(?:C|LNK)[0-9]+\b')
  $diags|Select-Object -First 18|ForEach-Object{Write-Host ('FIRST_NATIVE_ERROR '+$_.Line)}
  $diags|Select-Object -Last 6|ForEach-Object{Write-Host ('LAST_NATIVE_ERROR '+$_.Line)}
  Get-Content -LiteralPath $log|Select-String -Pattern '^\[ERROR\]'|Select-Object -First 6|ForEach-Object{Write-Host $_.Line}
  Write-Host ("NATIVE_FAIL_LOG sha256="+(sha $log)+" diagnostics="+$diags.Count)
  throw "$phase exit=$exit"
 }
}
mbuild 'java-inputs' @('-pl','pljava','-am','package')
$materialized=@(
 @{path='pljava-api/target/pljava-api-1.6.10.jar';sha256=$n.java.jarApi},
 @{path='pljava/target/pljava-1.6.10.jar';sha256=$n.java.jarImpl}
)+@($n.java.headers)
if(@(Get-ChildItem 'pljava/target/javah-include' -Recurse -File -Filter '*.h').Count -ne 32){throw 'wrong generated header count'}
foreach($entry in $materialized){
 if((sha $entry.path) -cne $entry.sha256){throw "prerequisite differs from v3 Windows exact bytes: $($entry.path)"}
}
# Upstream's scripted native plugin must resolve reactor artifacts from a per-run local repo.
mbuild 'pgxs-local-install' @('-pl','pljava-pgxs','-am','install')
# V2: compare one compiler option without changing either supplier SDK or generated JNI inputs.
$receipt.compilerModeProbe=& "$ROOT/probe-c-mode.ps1" -SourceRoot $baseDir -PgRoot $pgroot -Scratch $D -Jdk $env:JAVA_HOME -Cl (Get-Command cl.exe).Source
if((sha "$ROOT/pljava-msvc-c11.patch") -cne '9be48abf5f1deaffe279efa23b64c282fb96ca3631dae7988fab15233a9325ab'){throw 'candidate patch byte mismatch'}
$pom=Join-Path $baseDir 'pljava-so/pom.xml'
# V4: accept only the two canonical raw blobs; never normalize a failed input.
function Get-PlJavaPomRawSHA([string]$Path,[string]$Phase,[string]$Expected){
 $bytes=[IO.File]::ReadAllBytes($Path)
 $actual=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
 $cr=0;$lf=0;$pairs=0
 for($nbyte=0;$nbyte -lt $bytes.Length;$nbyte++){
  if($bytes[$nbyte] -eq 13){$cr++}
  if($bytes[$nbyte] -eq 10){$lf++;if($nbyte -gt 0 -and $bytes[$nbyte-1] -eq 13){$pairs++}}
 }
 Write-Host "POM_RAW phase=$Phase bytes=$($bytes.Length) cr=$cr lf=$lf crlf=$pairs sha256=$actual expected=$Expected"
 if($actual -cne $Expected){throw "unexpected $Phase POM raw SHA-256: $actual"}
 return $actual
}
$pomBefore=Get-PlJavaPomRawSHA -Path $pom -Phase upstream -Expected '2da138cf7b190335dbb7d76f891793d8217bd7cd89e43eb328919e3abf48f1ea'
# git apply can run a working-tree EOL conversion even in --no-index mode.
# Set both policies per call, as for the pinned source archive; do not change user or repo config.
git -c core.autocrlf=false -c core.eol=lf apply --no-index --check --whitespace=error-all "$ROOT/pljava-msvc-c11.patch";chk 'check exact native POM patch'
git -c core.autocrlf=false -c core.eol=lf apply --no-index --whitespace=error-all "$ROOT/pljava-msvc-c11.patch";chk 'apply exact native POM patch'
$pomAfter=Get-PlJavaPomRawSHA -Path $pom -Phase patched -Expected '5e889d284839468429f67d75f91fd4c72e00e967d3c02f797c0fc70a9798b7ff'
if((sha "$baseDir/COPYRIGHT") -cne $p.source.copyrightSHA256){throw 'upstream notice changed'}
$receipt.nativePomRawSHA=$pomBefore;$receipt.nativePomC11SHA=$pomAfter
$receipt.compilerMode='/std:c11, C only, native PL/Java MSVC compile rule';$receipt.sourceChanges=@('pljava-so/pom.xml')
# V5, PG19 only. Preserve the POM, SDK and notice gates; touch only the pinned PL/Java source files.
$compatPinPath=Join-Path $ROOT 'pg19-type-api-inputs.json'
if((sha $compatPinPath) -cne '4982a9b9f7d59222061880e5d0288460456075f6a761f820f04cbc5e75ed9e05'){throw 'PG19 source manifest SHA mismatch'}
$compat=Get-Content -LiteralPath $compatPinPath -Raw | ConvertFrom-Json
$compatPatch=Join-Path $ROOT 'pljava-pg19-type-api.patch'
if($compat.sourceCommit -cne $p.source.commit -or $compat.files.Count -ne 11 -or (sha $compatPatch) -cne $compat.patchSHA256){throw 'PG19 source patch provenance mismatch'}
foreach($entry in $compat.files){
 $f=Join-Path $baseDir $entry.path
 $actual=sha $f
 if($actual -cne $entry.pre){throw "PG19 source preimage mismatch: $($entry.path) actual=$actual expected=$($entry.pre)"}
}
git -c core.autocrlf=false -c core.eol=lf apply --no-index --check --whitespace=error-all "$compatPatch";chk 'check PG19 API patch'
git -c core.autocrlf=false -c core.eol=lf apply --no-index --whitespace=error-all "$compatPatch";chk 'apply PG19 API patch'
foreach($entry in $compat.files){
 $actual=sha (Join-Path $baseDir $entry.path)
 if($actual -cne $entry.post){throw "PG19 source postimage mismatch: $($entry.path) actual=$actual expected=$($entry.post)"}
}
if((sha $pom) -cne $pomAfter -or (sha "$baseDir/COPYRIGHT") -cne $p.source.copyrightSHA256){throw 'protected native POM or notice changed'}
$receipt.sourceChanges+=@($compat.files|ForEach-Object {$_.path})
$receipt.pg19SourcePatchSHA256=$compat.patchSHA256
$receipt.pg19MatchedSourceFiles=$compat.files.Count
Write-Host "PG19_SOURCE_API_EXACT_OK pre=11 post=11 patch=$($compat.patchSHA256)"
mbuild 'native-link' @('-pl','pljava-so','package')
if(!(Select-String -LiteralPath "$D/native-link.log" -Pattern 'Using compiling/linking rules for Windows MSVC' -SimpleMatch -Quiet)){throw 'upstream did not select MSVC'}
if(Test-Path -LiteralPath 'pljava-packaging/target'){throw 'unexpected installer packaging'}
$target='pljava-so/target/pljava-pgxs'
$dll=(Resolve-Path -LiteralPath "$target/pljava-so-1.6.10.dll").Path
$objects=@(Get-ChildItem -LiteralPath $target -Filter '*.obj' -File)
if($objects.Count -ne 54 -or (Compare-Object $stems @($objects.BaseName|Sort-Object -Unique))){throw 'not 54 pinned object files'}
foreach($obj in $objects){
 $dirs=(& dumpbin.exe /nologo /directives $obj.FullName)-join "`n";chk 'object CRT directives'
 if($dirs -notmatch '(?i)[/-]DEFAULTLIB:"?MSVCRT(?:[.]lib)?(?:"|\s|$)' -or $dirs -match '(?i)[/-]DEFAULTLIB:"?(LIBCMTD?|MSVCRTD)(?:[.]lib)?(?:"|\s|$)'){throw "non-release-DLL CRT: $($obj.Name)"}
}
$headersDump=(& dumpbin.exe /nologo /headers $dll)-join "`n";chk 'PE headers'
if($headersDump -notmatch '(?im)^\s*8664 machine \(x64\)' -or $headersDump -notmatch '(?im)^\s*20B magic # \(PE32\+\)'){throw 'not PE32+ AMD64'}
$exports=(& dumpbin.exe /nologo /exports $dll)-join "`n";chk 'exports'
foreach($name in $n.requiredDllExports){if($exports -cnotmatch ('(?m)^\s*[0-9]+\s+[0-9A-Fa-f]+\s+[0-9A-Fa-f]+\s+'+[regex]::Escape($name)+'(?:\s|$)')){throw "missing $name"}}
$imports=(& dumpbin.exe /nologo /dependents $dll)-join "`n";chk 'imports'
$modules=@([regex]::Matches($imports,'(?im)^\s*([A-Z0-9_.-]+\.(?:dll|exe))\s*$')|ForEach-Object{$_.Groups[1].Value.ToLowerInvariant()}|Sort-Object -Unique)
if('postgres.exe' -notin $modules -or 'jvm.dll' -in $modules -or ($modules -match '(?i)^(?:vcruntime\d+d|ucrtbased|msvcr\d+d)\.dll$')){throw 'unexpected PostgreSQL/JVM/CRT link mode'}
$jexports=(& dumpbin.exe /nologo /exports (Join-Path $env:JAVA_HOME bin/server/jvm.dll))-join "`n";chk 'JVM exports'
if($jexports -cnotmatch '(?m)^\s*[0-9]+\s+[0-9A-Fa-f]+\s+[0-9A-Fa-f]+\s+JNI_CreateJavaVM(?:\s|$)'){throw 'pinned JVM lacks JNI_CreateJavaVM'}
$receipt.scope='WINDOWS_PG19_REAL_PLJAVA_MSVC_LINK_NOT_DB_LOAD'
$receipt.nativeDllSha=sha $dll;$receipt.nativeDllBytes=(Get-Item -LiteralPath $dll).Length;$receipt.msvcTools=$tool
$receipt.nativeSourceCount=54;$receipt.coffObjectCount=$objects.Count;$receipt.sdkArchiveSHA=$n.sdk.sha256
$receipt.reusedJavaEvidenceRun=$n.java.evidenceRun;$receipt.v3InputsMatched=34;$receipt.jdkSha=$p.jdk.sha256;$receipt.jvmSha=$p.jdk.jvmSHA
$receipt.pgImports=$modules;$receipt.expectedExports=$n.requiredDllExports;$receipt.dynamicJVMExport='JNI_CreateJavaVM'
$receipt.databaseStarted=$false;$receipt.jvmLoadedInPostgres=$false;$receipt.formalDistribution=$false
finish
