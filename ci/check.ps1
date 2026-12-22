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
git -C src archive --format=zip --output "$D\src.zip" FETCH_HEAD;chk archive
$maps=@{};foreach($phase in @('online','offline')){
 Expand-Archive "$D\src.zip" -DestinationPath "$D\$phase"
 Set-Location "$D\$phase"
 if((sha COPYRIGHT) -ne $p.source.copyrightSHA256){throw 'notice mismatch'}
 $a=@('-B','-ntp','-C','-X','-s',"$ROOT\settings-public-central-only.xml",'-gs',"$ROOT\settings-empty.xml","-Dmaven.repo.local=$D\deps",'-Dproject.build.outputTimestamp=2025-09-29T00:00:00Z')
 if($phase -eq 'offline'){$a+=@('-o')};$a+=@('-pl','pljava','-am','clean','verify')
 & $mvn @a *> "$D\$phase.log"; chk "Maven $phase"
 if(!(Select-String "$D\$phase.log" -Quiet -SimpleMatch '--release 9') -or !(Select-String "$D\$phase.log" -Quiet -SimpleMatch 'BUILD SUCCESS')){throw 'missing release 9/build success'}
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
