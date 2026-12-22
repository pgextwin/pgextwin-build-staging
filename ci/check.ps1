. "$PSScriptRoot/common.ps1"
$p=Get-Content "$ROOT\inputs.json" -Raw|ConvertFrom-Json
getfile $p.sdk.downloadUrl "$D\sdk.zip" $p.sdk.sdkArchiveOfficialSHA512 SHA512
if((Get-Item "$D\sdk.zip").Length -ne $p.sdk.bytes){throw 'SDK size mismatch'}
Expand-Archive "$D\sdk.zip" -DestinationPath "$D\sdk"
$dot="$D\sdk\dotnet.exe";if((sha $dot) -ne $p.sdk.WindowsAMDX64PEHostSha256){throw 'SDK host mismatch'}
$env:DOTNET_ROOT="$D\sdk";$env:DOTNET_MULTILEVEL_LOOKUP='0';$env:DOTNET_CLI_HOME="$D\home";$env:DOTNET_NOLOGO='1';$env:DOTNET_CLI_TELEMETRY_OPTOUT='1';$env:DOTNET_GENERATE_ASPNET_CERTIFICATE='false';$env:DOTNET_CLI_USE_MSBUILD_SERVER='0';$env:DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE='1'
$env:PATH="$D\sdk;$env:PATH"
$env:NUGET_PACKAGES="$D\nuget"
$version=& $dot --version; chk 'sdk'
if($version -cne '11.0.100'){throw 'wrong SDK; do not silently bump'}
New-Item "$D\feed" -ItemType Directory|Out-Null
foreach($n in $p.packages){
 $path=Join-Path "$D\feed" $n.locator
 getfile $n.officialUrl $path $n.rawSha256
 if((Get-Item $path).Length -ne $n.rawBytes -or (Get-FileHash $path -Algorithm SHA512).Hash -ine $n.catalogSHA512){throw 'NuGet catalog mismatch'}
 & $dot nuget verify $path --all --configfile "$ROOT\Pinned.NuGet.Config" *> "$D\verify.log";chk "nuget verify $($n.id)"
 if((Get-Content "$D\verify.log" -Raw) -match '(?im)\bwarning\b|\berror\s+NU\d+'){throw 'signature warning/error; not accepted'}
}
if($p.packages.Count -ne 7){throw 'expect 7 packs'}
New-Item "$D\probe" -ItemType Directory|Out-Null
Set-Location "$D\probe"
@'
<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net11.0</TargetFramework><OutputType>Exe</OutputType><DisableTransitiveFrameworkReferenceDownloads>true</DisableTransitiveFrameworkReferenceDownloads><PublishAot>true</PublishAot><RuntimeIdentifier>win-x64</RuntimeIdentifier><SelfContained>true</SelfContained><NuGetAudit>false</NuGetAudit><TreatWarningsAsErrors>true</TreatWarningsAsErrors></PropertyGroup></Project>
'@|Set-Content Probe.csproj -Encoding utf8
'System.Console.WriteLine("CLI_TOOLCHAIN_CONTROL_" + 42);'|Set-Content Program.cs -Encoding utf8
("<configuration><packageSources><clear/><add key='local' value='"+[Security.SecurityElement]::Escape("$D\feed")+"'/></packageSources></configuration>") |Set-Content NuGet.Config -Encoding utf8
$known=@{};foreach($n in $p.packages){$known[$n.id.ToLowerInvariant()]=$n.version}
function safeids($xs){return @( $xs|ForEach-Object { if([string]$_ -cmatch '^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$'){[string]$_} } | Sort-Object -Unique )}
function failstep([string]$stage,[int]$code,[string]$log){
 $text=if(Test-Path $log){[IO.File]::ReadAllText($log)}else{''}
 $codes=@([regex]::Matches($text,'(?i)\b(?:NU\d{4}|NETSDK\d{4}|MSB\d{4}|IL\d{4}|LNK\d{4}|CS\d{4})\b')|ForEach-Object{$_.Value.ToUpperInvariant()}|Sort-Object -Unique|Select-Object -First 24)
 $ids=@([regex]::Matches($text,'(?im)Unable to find package\s+([A-Za-z0-9][A-Za-z0-9_.-]{0,127})\b')|ForEach-Object{$_.Groups[1].Value.TrimEnd('.')})
 $ap=Join-Path (Get-Location) 'obj/project.assets.json'
 if(Test-Path $ap){
  $failed=Get-Content $ap -Raw|ConvertFrom-Json -AsHashtable
  if($failed.Contains('logs')){foreach($e in $failed.logs){if($e.Contains('libraryId')){$ids+=@($e.libraryId)}}}
 }
 $receipt.scope='TOOLCHAIN_CONTROL_FAILED';$receipt.pass=$false;$receipt.failedStep=$stage;$receipt.exitCode=$code
 $receipt.diagnosticCodes=@($codes);$receipt.diagnosticPackageIds=@(safeids $ids|Select-Object -First 32)
 if(Test-Path $log){$receipt.privateLogSHA=sha $log}
 Write-Host ("DENIED "+$stage+" exit="+$code+" codes="+($codes -join ',')+" packageIds="+($receipt.diagnosticPackageIds -join ','))
 finish
 throw "$stage failed; bounded diagnostics saved; no product pass"
}
# Identify Windows-only implicit framework downloads before restore. Graph evaluation; no package fetch in these two calls.
foreach($mode in @('v1-graph','v2-graph')){
 $prop=if($mode -ceq 'v1-graph'){'false'}else{'true'}
 $graph="$D\$mode.json";$glog="$D\$mode.log"
 & $dot msbuild Probe.csproj -nologo -t:GenerateRestoreGraphFile "-p:RestoreGraphOutputPath=$graph" "-p:RestoreConfigFile=$D\probe\NuGet.Config" "-p:DisableTransitiveFrameworkReferenceDownloads=$prop" *> $glog
 $rc=$LASTEXITCODE;if($rc -ne 0){failstep $mode $rc $glog}
 $doc=Get-Content $graph -Raw|ConvertFrom-Json -AsHashtable
 if($doc.projects.Count -ne 1){throw 'unexpected extra project'}
 $key=@($doc.projects.Keys)[0];$fx=$doc.projects[$key].frameworks['net11.0']
 $refs=@($fx.frameworkReferences.Keys);if($refs.Count -ne 1 -or $refs[0] -cne 'Microsoft.NETCore.App'){throw 'console framework scope changed'}
 $ids=@($fx.dependencies.Keys)
 if($fx.Contains('downloadDependencies')){$ids+=@($fx.downloadDependencies|ForEach-Object{$_.name})}
 $ids=@(safeids $ids);if($ids.Count -lt 3){throw 'unexpected empty or incomplete graph'}
 $unmapped=@($ids|Where-Object{!$known.ContainsKey($_.ToLowerInvariant())})
 $receipt[$mode]=[ordered]@{requested=$ids;outsidePins=$unmapped;graphSha=sha $graph}
 if($mode -eq 'v2-graph' -and $unmapped.Count -gt 0){failstep 'fixed graph outside known feed' 1 $glog}
}
& $dot restore Probe.csproj --disable-build-servers --configfile NuGet.Config --runtime win-x64 *> "$D\restore.log"
$rc=$LASTEXITCODE;if($rc -ne 0){failstep 'offline-source restore' $rc "$D\restore.log"}
$assets=Get-Content obj/project.assets.json -Raw|ConvertFrom-Json -AsHashtable
if($assets.project.restore.sources.Count -ne 1 -or [IO.Path]::GetFullPath([string](@($assets.project.restore.sources.Keys)[0])).TrimEnd('\') -ne "$D\feed"){throw 'unapproved restore source'}
$allowed=@{};foreach($n in $p.packages){$allowed[($n.id+'/'+$n.version).ToLowerInvariant()]=$n}
foreach($k in $assets.libraries.Keys){if(!$allowed.ContainsKey($k.ToLowerInvariant())){throw "unexpected restored library: $k"}}
& $dot publish Probe.csproj -r win-x64 -c Release --no-restore -o "$D\out" *> "$D\publish.log"
$rc=$LASTEXITCODE;if($rc -ne 0){failstep 'NativeAOT publish' $rc "$D\publish.log"}
$exe="$D\out\Probe.exe";New-Item "$D\standalone" -ItemType Directory|Out-Null
Copy-Item $exe "$D\standalone\Probe.exe";$bytes=[IO.File]::ReadAllBytes($exe)
$off=[BitConverter]::ToInt32($bytes,0x3c);if([BitConverter]::ToUInt32($bytes,$off) -ne 0x4550 -or [BitConverter]::ToUInt16($bytes,$off+4) -ne 0x8664){throw 'not AMD64 PE'}
# COM descriptor data-directory must be zero for a native-only entry; a .NET apphost control still needs managed files and must not pass single-file smoke.
$opt=$off+24;if([BitConverter]::ToUInt16($bytes,$opt) -ne 0x20b -or [BitConverter]::ToUInt32($bytes,$opt+112+8*14) -ne 0){throw 'not native PE32+'}
$env:DOTNET_ROOT="$D\no-sdk";$env:PATH="$env:SystemRoot\System32;$env:SystemRoot";Set-Location "$D\standalone"
$r=& '.\Probe.exe';chk native
if($r -cne 'CLI_TOOLCHAIN_CONTROL_42'){throw 'wrong AOT output'}
$receipt.pass=$true;$receipt.scope='SDK_AND_PACKS_AOT_CONTROL_ONLY_NOT_PRODUCT';$receipt.sourceOnlyNoEgressProof=$true;$receipt.packSignatures=7;$receipt.sdkSHA512=$p.sdk.sdkArchiveOfficialSHA512
$receipt.candidateUnchanged='c7d266725ed8b5bc5ae704ed03840b235233ca7c';$receipt.nativeExe=sha $exe;$receipt.marker=$r;$receipt.assetsSHA=sha "$D\probe\obj\project.assets.json";$receipt.realSignedBundle=$false;$receipt.applyEnabled=$false
finish
