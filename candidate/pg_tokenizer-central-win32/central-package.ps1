[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][string]$UpstreamDir,
 [Parameter(Mandatory=$true)][string]$BuildOutputDir
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
# Checkout may have converted tracked LF bytes to CRLF before autocrlf is disabled.
# Check the immutable tree and allow only that exact checkout transformation.
$verifyShared=@'
import hashlib
from pathlib import Path
import subprocess
import sys

def check_worktree(expected, current):
    if current == expected:
        return False
    if current.replace(b"\r\n", b"\n") == expected and b"\r\n" not in expected:
        return True
    raise ValueError("Shared implementation differs beyond checkout CRLF")

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def verify(repo, relative, pin):
    tree = git(repo, "rev-parse", "HEAD:" + relative).decode().strip()
    original = git(repo, "cat-file", "blob", "HEAD:" + relative)
    blob = hashlib.sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest()
    if tree != pin or blob != pin:
        raise ValueError("Tracked shared implementation differs: " + relative)
    path = repo / relative
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(repo):
        raise ValueError("Shared worktree path differs: " + relative)
    restored = check_worktree(original, path.read_bytes())
    if restored:
        path.write_bytes(original)
    if path.read_bytes() != original:
        raise ValueError("Shared worktree readback differs: " + relative)
    print("Shared implementation verified:", relative, pin, "checkoutCRLFRestored=" + str(restored))

if __name__ == "__main__":
    repo = Path(sys.argv[1]).resolve(strict=True)
    verify(repo, "scripts/windows-package.ps1", "57f0b2a30e218a8c9f36986bb7a99455664497d8")
    verify(repo, "scripts/verify-license-bytes.py", "3673db972d2f7b3bac68846b700371e34de62303")
'@
& python -B -c $verifyShared $repo
if ($LASTEXITCODE -ne 0) { throw 'Existing shared implementation differs' }
$decl=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'extension.template.json') | ConvertFrom-Json -AsHashtable
$pins=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'static-license-input.json') | ConvertFrom-Json
if (-not $pins.candidateOnly -or $pins.formalPackageReady -or $pins.fullTransitiveNoticeClosure) { throw 'Candidate scope mismatch' }
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
function Sha([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
$unpacked=Join-Path $BuildOutputDir 'candidate-unpacked'
$pack=Join-Path $BuildOutputDir 'central-reference'
$work=Join-Path $BuildOutputDir 'central-package'
New-Item -ItemType Directory -Path (Join-Path $pack 'licenses'),$work | Out-Null
Set-Content -LiteralPath (Join-Path $pack '.gitattributes') -Value '* -text' -Encoding utf8NoBOM
foreach ($r in $pins.references) {
 $path=Join-Path $PSScriptRoot ('licenses/'+$r.name)
 if ((Sha $path) -cne $r.sha256 -or (Sha (Join-Path $BuildOutputDir ('licenses/'+$r.name))) -cne $r.sha256) { throw 'Reference bytes differ' }
 Copy-Item -LiteralPath $path -Destination (Join-Path $pack ('licenses/'+$r.name))
}
# Preserve existing candidate limitation bytes from the already verified builder ZIP.
Copy-Item -LiteralPath (Join-Path $unpacked 'LIMITATIONS.md') -Destination (Join-Path $pack 'LIMITATIONS.md')
N git @('-C',$pack,'init','-q')
N git @('-C',$pack,'config','core.autocrlf','false')
N git @('-C',$pack,'add','--','.gitattributes','licenses','LIMITATIONS.md')
N git @('-C',$pack,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Temporary exact candidate references')
. (Join-Path $repo 'scripts/windows-package.ps1')
$verified=Invoke-PackageLicenseVerification @{licenseFiles=@($decl.license.files)} $pack $UpstreamDir $work
if ($verified.verified.upstreamCommit -cne $pins.upstreamCommit -or @($verified.verified.licenses).Count -ne 2) { throw 'K4 reference readback mismatch' }
$decl.packaging['schemaVersion']=1
$decl.packaging['distribution']=$decl.build.distribution
$decl.packaging['packageInfo']=@(Get-Content -LiteralPath (Join-Path $unpacked 'package-info.txt'))
$map=Join-Path $work 'package-map.json'
$decl.packaging | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
$pgVer=(& (Join-Path $PgRoot 'bin/pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVer -notmatch '^PostgreSQL 18\.') { throw 'Wrong candidate PG version' }
$tokens=@{extensionName='pg_tokenizer';upstreamRepository='supervc-stack/pg_tokenizer.rs';upstreamRef='0.1.1';upstreamCommit=$pins.upstreamCommit;version='0.1.1';pgMajor=18;pgTested=$pgVer;architecture='Windows x64'}
$plan=Resolve-WindowsPackage $map $pack $UpstreamDir $BuildOutputDir $verified.stage $verified.verified $tokens -LicenseSourceStage $verified.sourceStage
$install=@($plan.files | Where-Object { 'install' -cin $_.targets })
$zipFiles=@($plan.files | Where-Object { 'zip' -cin $_.targets })
$original=@('lib/pg_tokenizer.dll','share/extension/pg_tokenizer.control','share/extension/pg_tokenizer--0.1.1.sql','share/extension/pg_tokenizer--0.1.0--0.1.1.sql','LICENSE','THIRD-PARTY-NOTICES.md','LIMITATIONS.md')
if ($install.Count -ne 4 -or $zipFiles.Count -ne 7 -or @($zipFiles | Where-Object { $_.destination -cnotin $original }).Count) { throw 'Package placement differs from baseline' }
foreach ($f in $zipFiles) {
 if ((Sha $f.source) -cne (Sha (Join-Path $unpacked $f.destination))) { throw "Package source differs from baseline: $($f.destination)" }
}
Copy-PackageFiles $plan $PgRoot install
$stage=Join-Path $work 'stage'
$list=Join-Path $work 'verified-license-list.json'
Write-WindowsPackageStage $plan $stage $list
foreach ($f in $install) {
 if ((Sha (Join-Path $PgRoot $f.destination)) -cne (Sha $f.source)) { throw "Install placement mismatch: $($f.destination)" }
}
foreach ($f in $zipFiles) {
 if ((Sha (Join-Path $stage $f.destination)) -cne (Sha $f.source)) { throw "ZIP stage placement mismatch: $($f.destination)" }
}
$zip=Join-Path $work 'pg_tokenizer-central-candidate.zip'
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip
N python.exe (@('-B','-c','import sys,zipfile,pathlib,hashlib; z=zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; names=[e.filename for e in z.infolist() if not e.is_dir()]; assert len(names)==len(sys.argv[3:]) and set(names)==set(sys.argv[3:]); assert all(hashlib.sha256(z.read(n)).digest()==hashlib.sha256((pathlib.Path(sys.argv[2])/n).read_bytes()).digest() for n in names); z.close()',$zip,$stage)+@($original)+@('PACKAGE-INFO.txt'))
$result=@{candidateOnly=$true;centralResolverUsed=$true;existingK4=$true;staticLicenseReferenceChecks=2;installMembers=4;zipMembers=8;zipSha256=(Sha $zip);fullTransitiveNoticeClosure=$false;formalRedistribution=$false;zipUploaded=$false}
$result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $work 'result.json') -Encoding utf8NoBOM
