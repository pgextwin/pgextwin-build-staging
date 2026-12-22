$ErrorActionPreference='Stop'
Set-StrictMode -Version 3.0
if (-not $IsWindows -or $env:RUNNER_OS -cne 'Windows' -or $env:RUNNER_ARCH -ne 'X64') {throw 'Windows x64 required'}
function sha([string]$p) {(Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant()}
function chk([string]$what) {if($LASTEXITCODE -ne 0){throw "$what exit=$LASTEXITCODE"}}
function getfile([string]$url,[string]$path,[string]$hash,[string]$alg='SHA256') {
 if(-not $url.StartsWith('https://',[StringComparison]::Ordinal)){throw 'non HTTPS'}
 & curl.exe --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --connect-timeout 25 --max-time 300 --output $path $url; chk 'HTTPS GET'
 if ((Get-FileHash -Algorithm $alg -LiteralPath $path).Hash -ine $hash){throw "input hash mismatch: $([IO.Path]::GetFileName($path))"}
}
$ROOT=$PSScriptRoot
$D=Join-Path $env:RUNNER_TEMP ("lane-"+$env:GITHUB_RUN_ID)
if(Test-Path -LiteralPath $D){throw 'Non-fresh lab'}
[void](New-Item $D -ItemType Directory); Set-Location $D
$receipt=[ordered]@{repo=$env:GITHUB_REPOSITORY;ref=$env:GITHUB_REF;sha=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=$env:GITHUB_RUN_ATTEMPT;osVersion=[Environment]::OSVersion.VersionString;imageVersion=$env:ImageVersion;productAcceptance=$false}
function finish {
 $o=Join-Path $env:GITHUB_WORKSPACE 'ci-receipt'
 [void](New-Item -ItemType Directory $o)
 $receipt|ConvertTo-Json -Depth 8|Set-Content (Join-Path $o 'readback.json') -Encoding utf8
 if((Get-Item (Join-Path $o 'readback.json')).Length -gt 128KB){throw 'receipt too large'}
}

