param([Parameter(Mandatory)][ValidateSet(15,19)][int]$Major)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. "$PSScriptRoot\sql-evidence.ps1"
$dir=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$incoming=Read-KcacheBoundedJson (Join-Path $dir "ci-diagnostic/failure-readback.json")
$allowedStages=@('PREPARE','BASELINE','NATIVE_BUILD','KCACHE','COMPLETE')
$rootOut=[ordered]@{
 schema='pgextwin.kcache.public-sql-diagnostics/v1';scope='PG15_19_CPU_ONLY_DIAGNOSTIC';major=$Major;productAcceptance=$false
 repo='pgextwin/pgextwin-build-staging';ref='refs/heads/rehearsal/verify-pg-stat-kcache-localservice-v5';head=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;attempt=$env:GITHUB_RUN_ATTEMPT
 runtimeOutcome=(Get-KcacheEnum $env:RUNTIME_OUTCOME @('success','failure','cancelled') 'unknown')
 parentStage='PREPARE';inputStatus='not_available';result='not_verified';phases=[ordered]@{}
}
if($env:GITHUB_REPOSITORY -cne $rootOut.repo -or $env:GITHUB_REF -cne $rootOut.ref -or $env:GITHUB_SHA -cnotmatch '^[a-f0-9]{40}$' -or $env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{5,14}$' -or $env:GITHUB_RUN_ATTEMPT -cne '1'){throw 'Unexpected evidence identity'}
if($null -ne $incoming -and (Get-KcacheField $incoming 'schema') -ceq $rootOut.schema -and (Get-KcacheField $incoming 'major') -eq $Major -and (Get-KcacheField $incoming 'repo') -ceq $rootOut.repo -and
   (Get-KcacheField $incoming 'ref') -ceq $rootOut.ref -and (Get-KcacheField $incoming 'head') -ceq $rootOut.head -and (Get-KcacheField $incoming 'run') -ceq $rootOut.run -and (Get-KcacheField $incoming 'attempt') -ceq '1'){
 $rootOut.inputStatus='captured'
 $rootOut.parentStage=Get-KcacheEnum (Get-KcacheField $incoming 'parentStage') $allowedStages 'PREPARE'
 $rootOut.result=Get-KcacheEnum (Get-KcacheField $incoming 'result') @('incomplete','passed','failed') 'not_verified'
 try {
  foreach($name in @('BASELINE','KCACHE')){
   $x=Get-KcacheField (Get-KcacheField $incoming 'phases') $name
   if($x -isnot [System.Collections.IDictionary]){continue}
   $rootOut.phases[$name]=Select-KcachePublicScope (Get-KcacheField $x 'sql') (Get-KcacheField $x 'failure') (Get-KcacheField $x 'stop') $name (Get-KcacheField $x 'phase') (Get-KcacheField $x 'taskCode') (Get-KcacheField $x 'taskState')
  }
 } catch {
  $rootOut.inputStatus='bounded_projection_failed'
  $rootOut.result='not_verified'
  $rootOut.phases=[ordered]@{}
 }
}
$reviewed=Join-Path $dir "ci-reviewed"
[void](New-Item -Path $reviewed -ItemType Directory)
$out=Join-Path $reviewed "kcache-diagnostic.json"
$body=$rootOut | ConvertTo-Json -Depth 12 -Compress
if($body.Length -gt 8192){throw 'Public diagnostic cap exceeded'}
[IO.File]::WriteAllText($out,$body,[Text.UTF8Encoding]::new($false))
Write-Host "$body"
