$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$root=Join-Path $env:RUNNER_TEMP 'pgsodium-central'
New-Item -ItemType Directory -Path $root | Out-Null
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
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
 Run 'git' @('-c','core.autocrlf=false','clone','--no-checkout','--quiet',$Url,$Dir)
 Run 'git' @('-C',$Dir,'-c','core.autocrlf=false','checkout','--detach','--quiet',$Commit)
 $actual=(& git -C $Dir rev-parse HEAD).Trim()
 if($LASTEXITCODE -ne 0 -or $actual -cne $Commit){throw 'Source pin mismatch'}
}

$pin='a8b8a2739bab1f7a07445b1c911e2bd1abf67784'
$sdk='postgresql-17.12-4-windows-x64-binaries.zip'
$sdkZip=Join-Path $root $sdk
Invoke-WebRequest -Uri "https://get.enterprisedb.com/postgresql/$sdk" -OutFile $sdkZip -TimeoutSec 300
if ((Get-FileHash $sdkZip -Algorithm SHA256).Hash.ToLowerInvariant() -cne 'a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08') { throw 'SDK SHA mismatch' }
Expand-Archive $sdkZip (Join-Path $root 'edb')
$pg=Join-Path $root 'edb/pgsql'
$pgVer=(& (Join-Path $pg 'bin/pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVer -notmatch '^PostgreSQL 17\.') { throw 'PG17 required' }
$up=Join-Path $root 'upstream'
Clone-Pinned 'https://github.com/michelp/pgsodium.git' $up $pin
$build=Join-Path $root 'build-output'
New-Item -ItemType Directory -Path $build | Out-Null
Run python @('-X','utf8',(Join-Path $PSScriptRoot 'run_boundary.py'),'adapter',$root,$pg,$up,$build)
$decl=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'extension.template.json') | ConvertFrom-Json -AsHashtable
$pack=Join-Path $root 'central-reference'
$work=Join-Path $root 'central-package'
New-Item -ItemType Directory -Path (Join-Path $pack 'licenses'),$work | Out-Null
Set-Content -LiteralPath (Join-Path $pack '.gitattributes') -Value '* -text' -Encoding utf8NoBOM
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'licenses/pgsodium-LICENSE'),(Join-Path $PSScriptRoot 'licenses/libsodium-LICENSE') -Destination (Join-Path $pack 'licenses')
Run git @('-C',$pack,'init','-q')
Run git @('-C',$pack,'config','core.autocrlf','false')
Run git @('-C',$pack,'add','--','.gitattributes','licenses')
Run git @('-C',$pack,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Temporary exact public references')
. (Join-Path $repo 'scripts/windows-package.ps1')
$verified=Invoke-PackageLicenseVerification @{licenseFiles=@($decl.license.files)} $pack $up $work
if ($verified.verified.upstreamCommit -cne $pin -or @($verified.verified.licenses).Count -ne 2) { throw 'K4 reference count mismatch' }
$map=Join-Path $work 'package-map.json'
$decl.packaging | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
$tokens=@{extensionName='pgsodium';upstreamRepository='michelp/pgsodium';upstreamRef='v3.1.11';upstreamCommit=$pin;version='3.1.11';pgMajor=17;pgTested=$pgVer;architecture='Windows x64'}
$plan=Resolve-WindowsPackage $map $pack $up $build $verified.stage $verified.verified $tokens -LicenseSourceStage $verified.sourceStage
$install=@($plan.files | Where-Object { 'install' -cin $_.targets })
$zipFiles=@($plan.files | Where-Object { 'zip' -cin $_.targets })
if ($install.Count -ne 28 -or $zipFiles.Count -ne 30) { throw 'Package placement count differs' }
Copy-PackageFiles $plan $pg install
$stage=Join-Path $work 'stage'
Write-WindowsPackageStage $plan $stage (Join-Path $work 'k4.json')
foreach($f in $install){if((Get-FileHash -LiteralPath (Join-Path $pg $f.destination)).Hash -cne (Get-FileHash -LiteralPath $f.source).Hash){throw 'Install placement bytes differ'}}
$zip=Join-Path $work 'pgsodium-central-candidate.zip'
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip
Run python (@('-B','-c','import sys,zipfile,pathlib,hashlib; z=zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; names=[e.filename for e in z.infolist() if not e.is_dir()]; assert len(names)==len(sys.argv[3:]) and set(names)==set(sys.argv[3:]); assert all(hashlib.sha256(z.read(n)).digest()==hashlib.sha256((pathlib.Path(sys.argv[2])/n).read_bytes()).digest() for n in names); z.close()',$zip,$stage)+@($zipFiles.destination)+@('PACKAGE-INFO.txt'))
$data=Join-Path $root 'data'
$pgctl=Join-Path $pg 'bin/pg_ctl.exe'
Run (Join-Path $pg 'bin/initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8')
$getkeyScript=Join-Path $root 'pgsodium_getkey.cmd'
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'getkey/pgsodium_getkey.cmd') -Destination $getkeyScript
$getkeyConf=$getkeyScript.Replace('\','\\')
$pgLog=Join-Path $root 'postgres.log'
@("port=55440","listen_addresses='127.0.0.1'","shared_preload_libraries='pgsodium'","pgsodium.getkey_script='$getkeyConf'") | Add-Content (Join-Path $data 'postgresql.conf') -Encoding ascii
$started=$false
$serverRootKeyLoadedLogObserved=$false
try {
 try {
  Run-Bounded $pgctl @('-D',$data,'-l',$pgLog,'-w','-t','30','start') 45 'pg-start'
  $started=$true
 } catch {
  if (Test-Path -LiteralPath $pgLog) {
   Write-Host '=== postgres.log (tail 80) ==='
   Get-Content -LiteralPath $pgLog -Tail 80 | Out-Host
  }
  throw
 }
 $logText=Get-Content -Raw -LiteralPath $pgLog
 if ($logText -notmatch 'pgsodium primary server secret key loaded') { throw 'pgsodium primary server secret key loaded log not observed' }
 $serverRootKeyLoadedLogObserved=$true
 $keyFile=Join-Path $root 'pgsodium_root.key'
 if (!(Test-Path -LiteralPath $keyFile)) { throw 'pgsodium_root.key not created by getkey_script' }
 $keyHex=(Get-Content -Raw -LiteralPath $keyFile).Trim()
 if ($keyHex -notmatch '^[0-9a-f]{64}$') { throw 'pgsodium_root.key format invalid' }
 Run python @('-X','utf8',(Join-Path $PSScriptRoot 'run_boundary.py'),'smoke',$root,$pg,$up,$build)
} finally {
 if($started){Run-Bounded $pgctl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop'}
}
@{status='pass';candidateOnly=$true;head=(& git -C $repo rev-parse HEAD).Trim();pgMajor=17;centralAdapterBoundary=$true;centralSmokeBoundary=$true;centralResolverUsed=$true;existingK4=$true;licenseReferences=2;installMembers=28;zipMembers=31;zipSha256=(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLowerInvariant();keyManagementTested=$true;tceTested=$true;getkeyScriptNoOpenssl=$true;serverRootKeyLoadedLogObserved=$serverRootKeyLoadedLogObserved;formalRedistribution=$false;originalUpload=$false} | ConvertTo-Json | Set-Content (Join-Path $env:RUNNER_TEMP 'pgsodium-central-receipt.json') -Encoding utf8NoBOM
