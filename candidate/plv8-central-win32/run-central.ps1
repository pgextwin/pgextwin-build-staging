$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$pg=Join-Path $env:RUNNER_TEMP 'edb/pgsql'
$up=Join-Path $env:RUNNER_TEMP 'upstream'
$build=Join-Path $env:RUNNER_TEMP 'plv8-central-output'
$pack=Join-Path $env:RUNNER_TEMP 'plv8-central-reference'
$work=Join-Path $env:RUNNER_TEMP 'plv8-central-package'
New-Item -ItemType Directory -Path $build,$pack,$work | Out-Null
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
# pg_ctl can print "server started" while its inherited pipe stays open on Windows.
# File-redirection plus bounded process waits avoid retaining a native pipeline.
function Run-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label) {
 Write-Host "PROBE_PHASE $Label begin"
 $stdout=Join-Path $work "$Label.stdout"
 $stderr=Join-Path $work "$Label.stderr"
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
function Sha([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
N python @('-X','utf8',(Join-Path $PSScriptRoot 'run_boundary.py'),'adapter',$pg,$up,$build)
$decl=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'extension.template.json') | ConvertFrom-Json -AsHashtable
if (-not $decl.candidateOnly -or $decl.formalPackageReady -or $decl.redistributionNoticeComplete) { throw 'Candidate scope differs' }
N python @('-B',(Join-Path $PSScriptRoot 'materialize-license-inputs.py'),$up,$pack,(Join-Path $build 'Release'))
Set-Content -LiteralPath (Join-Path $pack '.gitattributes') -Value '* -text' -Encoding utf8NoBOM
N git @('-C',$pack,'init','-q')
N git @('-C',$pack,'config','core.autocrlf','false')
N git @('-C',$pack,'add','--','.gitattributes','licenses')
N git @('-C',$pack,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Temporary exact public source references')
. (Join-Path $repo 'scripts/windows-package.ps1')
$verified=Invoke-PackageLicenseVerification @{licenseFiles=@($decl.license.files)} $pack $up $work
if ($verified.verified.upstreamCommit -cne $decl.upstreamCommit -or @($verified.verified.licenses).Count -ne 25) { throw 'K4 source reference mismatch' }
$map=Join-Path $work 'package-map.json'
$decl.packaging | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
$pgVer=(& (Join-Path $pg 'bin/pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVer -notmatch '^PostgreSQL 18\.') { throw 'PG18 SDK required' }
$tokens=@{extensionName='plv8';upstreamRepository='plv8/plv8';upstreamRef='v3.2.5';upstreamCommit=$decl.upstreamCommit;version='3.2.5';pgMajor=18;pgTested=$pgVer;architecture='Windows x64'}
$plan=Resolve-WindowsPackage $map $pack $up $build $verified.stage $verified.verified $tokens -LicenseSourceStage $verified.sourceStage
$install=@($plan.files | Where-Object { 'install' -cin $_.targets })
$zipFiles=@($plan.files | Where-Object { 'zip' -cin $_.targets })
if ($install.Count -ne 3 -or $zipFiles.Count -ne 28) { throw 'Central placement count mismatch' }
Copy-PackageFiles $plan $pg install
$stage=Join-Path $work 'stage'
Write-WindowsPackageStage $plan $stage (Join-Path $work 'k4.json')
foreach ($f in $install) { if ((Sha (Join-Path $pg $f.destination)) -cne (Sha $f.source)) { throw 'Install placement mismatch' } }
$zip=Join-Path $work 'plv8-central-candidate.zip'
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip
N python (@('-B','-c','import sys,zipfile,pathlib,hashlib; z=zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; names=[e.filename for e in z.infolist() if not e.is_dir()]; assert len(names)==len(sys.argv[3:]) and set(names)==set(sys.argv[3:]); assert all(hashlib.sha256(z.read(n)).digest()==hashlib.sha256((pathlib.Path(sys.argv[2])/n).read_bytes()).digest() for n in names); z.close()',$zip,$stage)+@($zipFiles.destination)+@('PACKAGE-INFO.txt'))
$data=Join-Path $env:RUNNER_TEMP 'plv8-central-data'
$pgctl=Join-Path $pg 'bin/pg_ctl.exe'
N (Join-Path $pg 'bin/initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8')
@("port = 55435","listen_addresses = '127.0.0.1'","logging_collector = on","log_directory = 'log'","log_filename = 'postgresql.log'") | Add-Content -LiteralPath (Join-Path $data 'postgresql.conf') -Encoding ascii
$started=$false
try {
 $started=$true
 Run-Bounded $pgctl @('-D',$data,'-l',(Join-Path $env:RUNNER_TEMP 'plv8-central-pg.log'),'-w','-t','60','start') 90 'pg-start'
 N python @('-X','utf8',(Join-Path $PSScriptRoot 'run_boundary.py'),'smoke',$pg,$up,$build)
} finally {
 if ($started) { Run-Bounded $pgctl @('-D',$data,'-m','fast','-w','-t','60','stop') 90 'pg-stop' }
}
@{status='pass';head=(& git -C $repo rev-parse HEAD).Trim();pgMajor=18;candidateOnly=$true;centralAdapterBoundary=$true;centralSmokeBoundary=$true;centralResolverUsed=$true;existingK4=$true;licenseReferences=25;installMembers=3;zipMembers=29;zipSha256=(Sha $zip);createExtension=$true;addJsResult=42;i18n=$false;redistributionNoticeComplete=$false;formalRedistribution=$false;originalUpload=$false} | ConvertTo-Json | Set-Content (Join-Path $env:RUNNER_TEMP 'plv8-pg18-central-receipt.json') -Encoding utf8NoBOM
