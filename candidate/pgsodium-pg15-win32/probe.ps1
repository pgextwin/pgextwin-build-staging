$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$root=Join-Path $env:RUNNER_TEMP 'pgsodium-pg15-probe'
New-Item -ItemType Directory -Path $root | Out-Null
$receipt=Join-Path $env:RUNNER_TEMP 'pgsodium-pg15-probe-receipt.json'
$pin='a8b8a2739bab1f7a07445b1c911e2bd1abf67784'
$sodiumPin='b31e16007ab367999aa20228e6e47bb069dd0693'
$sdk='postgresql-15.20-1-windows-x64-binaries.zip'
$sdkSha='6fbe06a1c3d63494baa7a76ad6426968fa5b6cfdd37fbfd5c2febd3be748eb09'
function Run([string]$Exe,[string[]]$ArgsList){
 & $Exe @ArgsList | Out-Host
 if($LASTEXITCODE -ne 0){throw "$Exe failed ($LASTEXITCODE)"}
}
# pg_ctl can print "server started" while its inherited pipe stays open on Windows.
# File-redirection plus bounded process waits avoid retaining a native pipeline.
function Run-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label) {
 Write-Host "PROBE_PHASE $Label begin"
 $stdout=Join-Path $root "$Label.stdout"
 $stderr=Join-Path $root "$Label.stderr"
 # All arguments here are fixed flags or isolated filesystem paths; reject embedded quotes.
 if(@($ArgsList | Where-Object { $_.Contains('"') }).Count){throw 'Unexpected quoted process argument'}
 $quoted=($ArgsList | ForEach-Object { '"' + $_ + '"' }) -join ' '
 $proc=Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
 try {
  if(!$proc.WaitForExit($Seconds*1000)){
   $proc.Kill($true)
   throw "$Label timed out after $Seconds seconds"
  }
  $exit=$proc.ExitCode
  Get-Content $stdout -Tail 40 -ErrorAction SilentlyContinue | Out-Host
  Get-Content $stderr -Tail 40 -ErrorAction SilentlyContinue | Out-Host
  if($exit -ne 0){throw "$Label failed ($exit)"}
  Write-Host "PROBE_PHASE $Label passed"
 } finally { $proc.Dispose() }
}
function Clone-Pinned([string]$Url,[string]$Dir,[string]$Commit) {
 Run 'git' @('clone','--no-checkout','--quiet',$Url,$Dir)
 Run 'git' @('-C',$Dir,'checkout','--detach','--quiet',$Commit)
 $actual=(& git -C $Dir rev-parse HEAD).Trim()
 if($LASTEXITCODE -ne 0 -or $actual -cne $Commit){throw 'Source pin mismatch'}
}
$started=$false
$phase='build'
try {
 $sdkZip=Join-Path $root $sdk
 Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$sdk" -OutFile $sdkZip -TimeoutSec 300
 if((Get-FileHash $sdkZip -Algorithm SHA256).Hash.ToLowerInvariant() -cne $sdkSha){throw 'SDK SHA mismatch'}
 Expand-Archive $sdkZip (Join-Path $root 'edb')
 $pg=Join-Path $root 'edb\pgsql'
 $pgConfig=Join-Path $pg 'bin\pg_config.exe'
 $pgVersion=(& $pgConfig --version | Out-String).Trim()
 if($LASTEXITCODE -ne 0 -or $pgVersion -notmatch '^PostgreSQL 15\.'){throw 'PG15 SDK required'}
 $vswhere=Join-Path ([Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) 'Microsoft Visual Studio\Installer\vswhere.exe'
 $vs=(& $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath | Select-Object -First 1)
 if(!$vs){throw 'MSVC installation missing'}
 $vcvars=Join-Path $vs 'VC\Auxiliary\Build\vcvars64.bat'
 $envDump=cmd /c ('"' + $vcvars + '" >nul 2>&1 && set')
 if($LASTEXITCODE -ne 0){throw 'vcvars64 failed'}
 foreach($line in $envDump){if($line -match '^([^=]+)=(.*)$'){Set-Item -Path "Env:$($matches[1])" -Value $matches[2]}}
 $src=Join-Path $root 'pgsodium'
 $sodium=Join-Path $root 'libsodium'
 Clone-Pinned 'https://github.com/michelp/pgsodium.git' $src $pin
 Clone-Pinned 'https://github.com/jedisct1/libsodium.git' $sodium $sodiumPin
 # Scratch-only adjustment: match PostgreSQL/extension dynamic CRT.
 $props=Join-Path $sodium 'builds\msvc\properties\ReleaseLIB.props'
 $propsText=[IO.File]::ReadAllText($props)
 $old='<RuntimeLibrary>MultiThreaded</RuntimeLibrary>'
 if(([regex]::Matches($propsText,[regex]::Escape($old))).Count -ne 1){throw 'Unexpected libsodium CRT preimage'}
 [IO.File]::WriteAllText($props,$propsText.Replace($old,'<RuntimeLibrary>MultiThreadedDLL</RuntimeLibrary>'))
 $solution=Join-Path $sodium 'builds\msvc\vs2022\libsodium.sln'
 Run 'msbuild.exe' @($solution,'/m','/p:Configuration=StaticRelease','/p:Platform=x64','/verbosity:minimal')
 $libs=@(Get-ChildItem (Join-Path $sodium 'bin') -Recurse -File -Filter 'libsodium.lib')
 if($libs.Count -ne 1){throw 'Static libsodium.lib not uniquely found'}
 $sodiumLib=$libs[0].FullName
 $incSodium=Join-Path $sodium 'src\libsodium\include'
 if(!(Test-Path (Join-Path $incSodium 'sodium.h'))){throw 'sodium.h missing'}
 # Upstream provides Windows access/getline support; replace only POSIX header.
 $header=Join-Path $src 'src\pgsodium.h'
 $headerText=[IO.File]::ReadAllText($header)
 $headerOld='#include <unistd.h>'
 if(([regex]::Matches($headerText,[regex]::Escape($headerOld))).Count -ne 1){throw 'Unexpected pgsodium header preimage'}
 $headerNew="#ifdef _WIN32" + [char]10 + '#include <io.h>' + [char]10 + '#else' + [char]10 + '#include <unistd.h>' + [char]10 + '#endif'
 [IO.File]::WriteAllText($header,$headerText.Replace($headerOld,$headerNew))
 $build=Join-Path $root 'build'
 New-Item -ItemType Directory -Path $build | Out-Null
 $incs=@('include/server/port/win32_msvc','include/server/port/win32','include/server','include') | ForEach-Object {'/I'+(Join-Path $pg $_)}
 $incs += '/I'+$incSodium
 $sources=@(Get-ChildItem (Join-Path $src 'src') -File -Filter '*.c' | Sort-Object Name)
 if(!$sources.Count){throw 'Extension sources missing'}
 $objects=@()
 $exports=@('Pg_magic_func','_PG_init')
 foreach($source in $sources){
  $obj=Join-Path $build ($source.BaseName+'.obj')
  Run 'cl.exe' (@('/nologo','/O2','/MD','/TC','/std:c17','/utf-8','/DWIN32','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS','/DSODIUM_STATIC')+$incs+@('/c',$source.FullName,"/Fo$obj"))
  $objects += $obj
  foreach($m in [regex]::Matches([IO.File]::ReadAllText($source.FullName),'PG_FUNCTION_INFO_V1\s*\(\s*(\w+)\s*\)')){
   $exports += @($m.Groups[1].Value,('pg_finfo_'+$m.Groups[1].Value))
  }
 }
 $exports=@($exports | Sort-Object -Unique)
 $def=Join-Path $build 'pgsodium.def'
 @('LIBRARY pgsodium','EXPORTS')+@($exports | ForEach-Object {"  $_"}) | Set-Content $def -Encoding ascii
 $dll=Join-Path $build 'pgsodium.dll'
 Run 'link.exe' (@('/nologo','/DLL','/MACHINE:X64',"/DEF:$def","/OUT:$dll")+$objects+@($sodiumLib,(Join-Path $pg 'lib\postgres.lib'),'advapi32.lib','bcrypt.lib','ws2_32.lib'))
 $deps=(& dumpbin.exe /DEPENDENTS $dll | Out-String)
 if($LASTEXITCODE -ne 0 -or $deps -match '(?im)^\s*libsodium\.dll\s*$'){throw 'Static libsodium dependency check failed'}
 $sqlFiles=@(Get-ChildItem (Join-Path $src 'extension') -File -Filter 'pgsodium--*.sql')
 if(!$sqlFiles.Count){throw 'Extension SQL missing'}
 Copy-Item $dll (Join-Path $pg 'lib\pgsodium.dll')
 Copy-Item (Join-Path $src 'pgsodium.control') (Join-Path $pg 'share\extension\pgsodium.control')
 $sqlFiles | Copy-Item -Destination (Join-Path $pg 'share\extension')
 $data=Join-Path $root 'data'
 $pgctl=Join-Path $pg 'bin\pg_ctl.exe'
 Run (Join-Path $pg 'bin\initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8')
 @"
port=55440
listen_addresses='127.0.0.1'
"@ | Add-Content (Join-Path $data 'postgresql.conf') -Encoding ascii
 $phase='pg-start'
 $started=$true
 Run-Bounded $pgctl @('-D',$data,'-l',(Join-Path $root 'postgres.log'),'-w','-t','30','start') 45 'pg-start'
 $sql=@'
CREATE EXTENSION pgsodium;
DO $body$ BEGIN
 IF (SELECT extversion FROM pg_extension WHERE extname='pgsodium') IS DISTINCT FROM '3.1.11' THEN RAISE EXCEPTION 'extension version mismatch'; END IF;
 IF octet_length(pgsodium.randombytes_buf(32)) IS DISTINCT FROM 32 THEN RAISE EXCEPTION 'random length mismatch'; END IF;
 IF encode(pgsodium.crypto_generichash('abc'::bytea,NULL::bytea),'hex') IS DISTINCT FROM 'bddd813c634239723171ef3fee98579b94964e3bb1cb3e427262c8c068d52319' THEN RAISE EXCEPTION 'BLAKE2b-256 mismatch'; END IF;
END $body$;
'@
 $sqlPath=Join-Path $root 'smoke.sql'
 Set-Content $sqlPath $sql -Encoding utf8NoBOM
 $phase='pg-smoke'
 $env:PGCONNECT_TIMEOUT='10'
 $env:PGOPTIONS='-c statement_timeout=30000'
 Run-Bounded (Join-Path $pg 'bin\psql.exe') @('-X','-w','-h','127.0.0.1','-p','55440','-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-f',$sqlPath) 90 'pg-smoke'
 $phase='pg-stop'
 Run-Bounded $pgctl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop'
 $started=$false
 $stage=Join-Path $root 'package'
 New-Item -ItemType Directory -Path (Join-Path $stage 'lib'),(Join-Path $stage 'share\extension'),(Join-Path $stage 'licenses') -Force | Out-Null
 Copy-Item $dll (Join-Path $stage 'lib')
 Copy-Item (Join-Path $src 'pgsodium.control') (Join-Path $stage 'share\extension')
 $sqlFiles | Copy-Item -Destination (Join-Path $stage 'share\extension')
 Copy-Item (Join-Path $src 'LICENSE') (Join-Path $stage 'licenses\pgsodium-LICENSE')
 Copy-Item (Join-Path $sodium 'LICENSE') (Join-Path $stage 'licenses\libsodium-LICENSE')
 $zip=Join-Path $root 'pgsodium-3.1.11-pg15-windows-x64-candidate.zip'
 Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip
 @{status='pass';pgMajor=15;extensionCommit=$pin;libsodiumCommit=$sodiumPin;libsodiumCandidateVersion='1.0.23-RELEASE';sdkSha256=$sdkSha;zipSha256=(Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant();zipBytes=(Get-Item $zip).Length;createExtension=$true;randomLength=$true;blake2b256=$true;staticLink=$true;keyManagementTested=$false;originalUpload=$false;formalRedistribution=$false} | ConvertTo-Json | Set-Content $receipt -Encoding utf8NoBOM
} catch {
 @{status='fail';phase=$phase;pgMajor=15;extensionCommit=$pin;libsodiumCommit=$sodiumPin;originalUpload=$false} | ConvertTo-Json | Set-Content $receipt -Encoding utf8NoBOM
 throw
} finally {
 if($started){Run-Bounded $pgctl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop-cleanup'}
}
