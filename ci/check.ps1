. "$PSScriptRoot/common.ps1"
$p=Get-Content "$ROOT\inputs.json" -Raw|ConvertFrom-Json
getfile $p.sdk.downloadUrl "$D\sdk.zip" $p.sdk.sdkArchiveOfficialSHA512 SHA512
if((Get-Item "$D\sdk.zip").Length -ne $p.sdk.bytes){throw 'SDK size mismatch'}
Expand-Archive "$D\sdk.zip" -DestinationPath "$D\sdk"
$dot="$D\sdk\dotnet.exe";if((sha $dot) -ne $p.sdk.WindowsAMDX64PEHostSha256){throw 'SDK host mismatch'}
$env:DOTNET_ROOT="$D\sdk";$env:DOTNET_MULTILEVEL_LOOKUP='0';$env:DOTNET_CLI_HOME="$D\home";$env:DOTNET_NOLOGO='1';$env:DOTNET_CLI_TELEMETRY_OPTOUT='1';$env:DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE='1'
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
<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net11.0</TargetFramework><OutputType>Exe</OutputType><PublishAot>true</PublishAot><RuntimeIdentifier>win-x64</RuntimeIdentifier><SelfContained>true</SelfContained><NuGetAudit>false</NuGetAudit><TreatWarningsAsErrors>true</TreatWarningsAsErrors></PropertyGroup></Project>
'@|Set-Content Probe.csproj -Encoding utf8
'System.Console.WriteLine("CLI_TOOLCHAIN_CONTROL_" + 42);'|Set-Content Program.cs -Encoding utf8
("<configuration><packageSources><clear/><add key='local' value='"+[Security.SecurityElement]::Escape("$D\feed")+"'/></packageSources></configuration>") |Set-Content NuGet.Config -Encoding utf8
& $dot restore Probe.csproj --configfile NuGet.Config --runtime win-x64 *> "$D\restore.log"; chk 'offline-source restore'
$assets=Get-Content obj/project.assets.json -Raw|ConvertFrom-Json -AsHashtable
if($assets.project.restore.sources.Count -ne 1 -or [IO.Path]::GetFullPath([string](@($assets.project.restore.sources.Keys)[0])).TrimEnd('\') -ne "$D\feed"){throw 'unapproved restore source'}
$allowed=@{};foreach($n in $p.packages){$allowed[($n.id+'/'+$n.version).ToLowerInvariant()]=$n}
foreach($k in $assets.libraries.Keys){if(!$allowed.ContainsKey($k.ToLowerInvariant())){throw "unexpected restored library: $k"}}
& $dot publish Probe.csproj -r win-x64 -c Release --no-restore -o "$D\out" *> "$D\publish.log";chk publish
$exe="$D\out\Probe.exe";New-Item "$D\standalone" -ItemType Directory|Out-Null
Copy-Item $exe "$D\standalone\Probe.exe";$bytes=[IO.File]::ReadAllBytes($exe)
$off=[BitConverter]::ToInt32($bytes,0x3c);if([BitConverter]::ToUInt32($bytes,$off) -ne 0x4550 -or [BitConverter]::ToUInt16($bytes,$off+4) -ne 0x8664){throw 'not AMD64 PE'}
# COM descriptor data-directory must be zero for a native-only entry; a .NET apphost control still needs managed files and must not pass single-file smoke.
$opt=$off+24;if([BitConverter]::ToUInt16($bytes,$opt) -ne 0x20b -or [BitConverter]::ToUInt32($bytes,$opt+112+8*14) -ne 0){throw 'not native PE32+'}
$env:DOTNET_ROOT="$D\no-sdk";$env:PATH="$env:SystemRoot\System32;$env:SystemRoot";Set-Location "$D\standalone"
$r=& '.\Probe.exe';chk native
if($r -cne 'CLI_TOOLCHAIN_CONTROL_42'){throw 'wrong AOT output'}
$receipt.scope='SDK_AND_PACKS_AOT_CONTROL_ONLY_NOT_PRODUCT';$receipt.sourceOnlyNoEgressProof=$true;$receipt.packSignatures=7;$receipt.sdkSHA512=$p.sdk.sdkArchiveOfficialSHA512
$receipt.candidateUnchanged='c7d266725ed8b5bc5ae704ed03840b235233ca7c';$receipt.nativeExe=sha $exe;$receipt.marker=$r;$receipt.assetsSHA=sha "$D\probe\obj\project.assets.json";$receipt.realSignedBundle=$false;$receipt.applyEnabled=$false
finish
