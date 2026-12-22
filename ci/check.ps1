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
$maps=@{};foreach($phase in @('online','offline')){
 Expand-Archive "$D\src.zip" -DestinationPath "$D\$phase"
 Set-Location "$D\$phase"
 $esha=sha COPYRIGHT
 if($esha -cne $p.source.copyrightSHA256){throw "notice mismatch in $phase : blob=$blob raw=$rawsha archive=$ash extracted=$esha"}
 $receipt["extractedNotice_$phase"]=$esha
 $a=@('-B','-ntp','-C','-X','-s',"$ROOT\settings-public-central-only.xml",'-gs',"$ROOT\settings-empty.xml","-Dmaven.repo.local=$D\deps",'-Dproject.build.outputTimestamp=2025-09-29T00:00:00Z')
 if($phase -eq 'offline'){$a+=@('-o')};$a+=@('-pl','pljava','-am','clean','verify')
 $phaseLog=Join-Path -Path $D -ChildPath "$phase.log"
 & $mvn @a *> $phaseLog; chk "Maven $phase"
 # Never pass either the file or the compiler marker positionally.
 $hasRelease9=Select-String -LiteralPath $phaseLog -Pattern '(?<!\S)--release[ \t]+9(?=\s|$)' -CaseSensitive -Quiet -ErrorAction Stop
 $hasBuildSuccess=Select-String -LiteralPath $phaseLog -Pattern '^\s*(?:\[INFO\]\s+)?BUILD SUCCESS\s*$' -CaseSensitive -Quiet -ErrorAction Stop
 if(!$hasRelease9 -or !$hasBuildSuccess){throw "Maven ${phase}: release9=$hasRelease9 buildSuccess=$hasBuildSuccess"}
 if((Test-Path 'pljava-so/target') -or (Test-Path 'pljava-packaging/target')){throw 'out-of-scope module built'}
 $jar1=sha 'pljava-api/target/pljava-api-1.6.10.jar';$jar2=sha 'pljava/target/pljava-1.6.10.jar'
 $headers=@(Get-ChildItem 'pljava/target/javah-include' -Recurse -File -Filter '*.h' |Sort-Object FullName)
 if($headers.Count -ne 32){throw "JNI header count $($headers.Count) != 32"}
 $lines=@($headers|ForEach-Object{([IO.Path]::GetRelativePath((Get-Location).Path,$_.FullName).Replace('\','/'))+' '+(sha $_.FullName)})
 $maps[$phase]=@($jar1,$jar2)+$lines;Set-Location $D
}
if(Compare-Object $maps.online $maps.offline){throw 'online/offline JAR/JNI mismatch'}
$deps=@(Get-ChildItem "$D\deps" -Recurse -File|Where-Object Extension -in '.jar','.pom'|Sort-Object FullName)
if($deps.Count -eq 0){throw 'empty Maven cache'}
$lines=@($deps|ForEach-Object{[IO.Path]::GetRelativePath("$D\deps",$_.FullName).Replace('\','/')+' '+(sha $_.FullName)})
$lines|Set-Content "$D\maven-closure.txt" -Encoding utf8
$receipt.scope='WINDOWS_JAVA_ONLY_OFFLINE_REPLAY_NO_JNI_DLL_LOAD';$receipt.jdk=$p.jdk.sha256;$receipt.maven=$p.maven.sha512;$receipt.source=$p.source.commit
$receipt.release=9;$receipt.jarApi=$maps.online[0];$receipt.jarImpl=$maps.online[1];$receipt.headers=32;$receipt.headerFiles=$maps.online[2..33];$receipt.depFiles=$deps.Count;$receipt.depListSHA=sha "$D\maven-closure.txt"
finish
