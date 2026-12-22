. "$PSScriptRoot/common.ps1"
. "$PSScriptRoot/bounded-native.ps1"
$p=Get-Content (Join-Path $ROOT 'inputs.json') -Raw|ConvertFrom-Json
if($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{5,14}$'){throw 'Invalid runner identity'}
getfile $p.postgresUrl "$D\pg.zip" $p.postgresSha
getfile $p.r.url "$D\R.exe" $p.r.expectedSha256FromWinget
getfile $p.plr.url "$D\$($p.plr.name)" $p.plr.sha256
if((Get-Item "$D\$($p.plr.name)").Length -ne $p.plr.bytes){throw 'wrong PL/R length'}
$sig=Get-AuthenticodeSignature -LiteralPath "$D\R.exe"
if($sig.Status -ne 'Valid' -or !$sig.SignerCertificate){throw "CRAN installer trust unresolved: $($sig.Status)"}
Expand-Archive -LiteralPath "$D\pg.zip" -DestinationPath "$D\edb"
$rh=Join-Path $D 'R'
[void](Invoke-LimitedNative "$D\R.exe" @('/CURRENTUSER','/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',"/DIR=$rh") 180 'R_INSTALLER')
$tag=Invoke-LimitedNative "$rh\bin\x64\Rscript.exe" @('--vanilla','-e',"stopifnot(as.character(getRversion())=='4.6.2',as.character(R.version[['svn rev']])=='90784',R.version[['arch']]=='x86_64',R.version[['crt']]=='ucrt');cat('R462_OK')") 20 'R_NATIVE_VERSION'
if($tag.out.Trim() -cne 'R462_OK'){throw 'R version evidence missing'}
$receipt.cranSigner=$sig.SignerCertificate.Subject
$receipt.pg_SHA=sha "$D\edb\pgsql\bin\postgres.exe"
$receipt.R_SHA=sha "$rh\bin\x64\R.dll";$receipt.zip=$p.plr.sha256
$low=Join-Path $env:ProgramData ('plr-rjc-v3-'+$env:GITHUB_RUN_ID)
$task='plr-rjc-v3-'+$env:GITHUB_RUN_ID
if((Test-Path -LiteralPath $low) -or (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue)){throw 'Refusing existing task or workspace'}
[void](New-Item -ItemType Directory $low)
$work=Join-Path $low 'work'
$pgRoot=Join-Path $low 'pgsql'
$pgExe=Join-Path $pgRoot 'bin\postgres.exe'
$ctl=Join-Path $pgRoot 'bin\pg_ctl.exe';$data=Join-Path $work 'data'
$pidFile=Join-Path $data 'postmaster.pid'
$made=$false;$cleanupOK=$false;$trace=@()
function Write-PublicProgress {
 $keep=@()
 foreach($f in @(Get-ChildItem -LiteralPath $work -File -Filter 'phase-*.json' -ErrorAction SilentlyContinue | Sort-Object Name)){
  if($f.Name -cnotmatch '^phase-(\d{2})-(ENTER|NON_ELEVATED|R_RUNTIME|PG_VERSION|INITDB|PG_START|PG_READY|PG_IDENTITY|SQL|STOP|DONE)\.json$' -or $f.Length -gt 1024){continue}
  $keep+=($f.Name.Substring(6).Replace('.json',''))
 }
 return $keep
}
try{
 & icacls.exe $low /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX' | Out-Null;chk icacls
 [void](New-Item -ItemType Directory $work)
 & icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M' | Out-Null;chk icacls
 Copy-Item "$D\edb\pgsql" -Destination $pgRoot -Recurse
 Copy-Item $rh -Destination "$low\R" -Recurse
 if((sha $pgExe) -cne $receipt.pg_SHA -or (sha "$low\R\bin\x64\R.dll") -cne $receipt.R_SHA){throw 'Staged executable bytes differ'}
 # Use the single untouched PG copy. Only the fixed PL/R DLL and PL/R extension files are added.
 $cfg=Join-Path $pgRoot 'bin\pg_config.exe'
 $lib=(Invoke-LimitedNative $cfg @('--pkglibdir') 10 'PG_LIB').out.Trim()
 $share=(Invoke-LimitedNative $cfg @('--sharedir') 10 'PG_SHARE').out.Trim()
 $pgPrefix=[IO.Path]::GetFullPath($pgRoot).TrimEnd('\')+'\'
 foreach($dir in @($lib,$share)){
  if(-not [IO.Path]::GetFullPath($dir).StartsWith($pgPrefix,[StringComparison]::OrdinalIgnoreCase)){throw 'PG destination outside staging'}
 }
 Add-Type -AssemblyName System.IO.Compression.FileSystem
 $z=[IO.Compression.ZipFile]::OpenRead("$D\$($p.plr.name)")
 try {
  $members=Get-Content (Join-Path $ROOT 'pg18-original-members.json') -Raw|ConvertFrom-Json
  if($members.zipSha256 -cne $p.plr.sha256 -or $members.assetId -ne $p.plr.assetId -or
     $members.zipBytes -ne $p.plr.bytes -or $z.Entries.Count -ne $members.zipEntries){throw 'Mismatch in fixed original ZIP evidence'}
  $notice=@($z.Entries|Where-Object {$_.FullName -ceq 'PLR_LICENSE'})
  if($notice.Count -ne 1){throw 'Original notice not found'}
  $in=$notice[0].Open()
  try { $noticeSha=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($in)).ToLowerInvariant() } finally { $in.Dispose() }
  if($noticeSha -cne $members.licenseSha256){throw 'Original license SHA mismatch'}
  $expected=@($members.installedMembers.PSObject.Properties)
  if($expected.Count -ne 25){throw 'Expected exactly the 25 runtime members'}
  foreach($m in $expected){
   if($m.Name -cnotmatch '^lib/plr\.dll$|^share/extension/plr(?:[-.][a-zA-Z0-9_.-]+)?\.(?:sql|control)$'){throw 'Non-runtime member under expected set'}
   $e=@($z.Entries|Where-Object {$_.FullName -ceq $m.Name})
   if($e.Count -ne 1){throw 'Expected unique fixed runtime member'}
   $dest=if($m.Name -ceq 'lib/plr.dll'){Join-Path $lib 'plr.dll'}else{Join-Path "$share\extension" $e[0].Name}
   [IO.Compression.ZipFileExtensions]::ExtractToFile($e[0],$dest,$false)
   if((sha $dest) -cne $m.Value){throw 'Extracted runtime member SHA mismatch'}
  }
  $receipt.originalNoticeSHA=$noticeSha
  $receipt.runtimeMembers=$expected.Count
 }finally{$z.Dispose()}
 $receipt.plrDllSHA=sha (Join-Path $lib 'plr.dll')
 foreach($src in @('standard-child.ps1','bounded-native.ps1','localservice-token.cs','smoke-stock-pg.sql')){Copy-Item (Join-Path $ROOT $src) $low}
 $a=New-ScheduledTaskAction -Execute (Get-Command pwsh.exe).Source -Argument ('-NoProfile -NonInteractive -File "'+$low+'\standard-child.ps1"') -WorkingDirectory $work
 $user=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 $opts=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 5) -MultipleInstances IgnoreNew
 Register-ScheduledTask -Action $a -Principal $user -Settings $opts -TaskName $task | Out-Null;$made=$true
 Start-ScheduledTask -TaskName $task
 $deadline=[Diagnostics.Stopwatch]::StartNew();$previous='';$lastPhase='DISPATCH'
 do {
  Start-Sleep -Seconds 2
  $state=(Get-ScheduledTask -TaskName $task).State
  $info=Get-ScheduledTaskInfo -TaskName $task
  $trace=@(Write-PublicProgress)
  if($trace.Count){$lastPhase=$trace[-1]}
  if($lastPhase -cne $previous){
   Write-Output ("PLR_TASK_PROGRESS phase=$lastPhase state=$state elapsed="+[int]$deadline.Elapsed.TotalSeconds)
   $previous=$lastPhase
  }
  if($deadline.Elapsed.TotalSeconds -ge 35 -and $trace.Count -eq 0){throw "PL/R scheduler did not enter child; state=$state code=$($info.LastTaskResult)"}
  if($trace.Count -and $state -notin @('Running','Queued')){break}
 }while($deadline.Elapsed.TotalSeconds -lt 285)
 if($state -in @('Running','Queued') -or $info.LastTaskResult -ne 0 -or -not (Test-Path -LiteralPath "$work\complete.json")){
  throw "PL/R child failed or deadline phase=$lastPhase state=$state code=$($info.LastTaskResult)"
 }
 $child=Get-Content "$work\complete.json" -Raw|ConvertFrom-Json
 $phases=@('01-ENTER','02-NON_ELEVATED','03-R_RUNTIME','04-PG_VERSION','05-INITDB','06-PG_START','07-PG_READY','08-PG_IDENTITY','09-SQL','10-STOP','11-DONE')
 if(($trace -join ',') -cne ($phases -join ',') -or $child.schema -cne 'pgextwin.plr.standard-child/v3' -or
    $child.sid -cne 'S-1-5-19' -or $child.postgresSid -cne 'S-1-5-19' -or
    $child.elevated -cne $false -or $child.postgresElevated -cne $false -or
    -not $child.pass -or -not $child.stopped -or $child.smokeHash -cnotmatch '^[0-9a-f]{64}$' -or (Test-Path -LiteralPath $pidFile)){throw 'Child evidence incomplete'}
 foreach($test in @('SHELL','POSTGRES_START','POSTGRES_READY')){
  $t=Get-Content -LiteralPath "$work\token-$test.json" -Raw|ConvertFrom-Json
  if($t.step -cne $test -or $t.passed -isnot [bool] -or -not $t.passed -or $t.apiStage -cne 'VERIFIED' -or
     $t.win32 -ne 0 -or $t.managedType -cne 'NONE' -or $t.processExited -isnot [bool] -or $t.processExited){throw 'Missing read-only token evidence'}
 }
 $receipt.tokenEvidence=@('SHELL','POSTGRES_START','POSTGRES_READY')
 $owned=Get-Content "$work\owned-server.json" -Raw|ConvertFrom-Json
 $remaining=Get-Process -Id $owned.pid -ErrorAction SilentlyContinue
 if($remaining -and $remaining.StartTime.ToUniversalTime().ToString('o') -ceq $owned.startedUtc){throw 'Original PostgreSQL PID remains'}
 $receipt.standardAccount=$child.sid;$receipt.postgresAccount=$child.postgresSid
 $receipt.elevated=$false;$receipt.postgresElevated=$false
 $receipt.scope='PG18.7_PLR_REAL_SQL_ONLY';$receipt.phases=$trace
 $receipt.smoke='CREATE EXTENSION, untrusted, R 4.6.2 x64 UCRT, 42/0/NULL; stopped';$receipt.smokeLogHash=$child.smokeHash
 $receipt.postgresStopped=$true
}finally{
 # Fall back to a bounded fast stop only with independently matched original PID,
 # exact executable, creation time, and this disposable datadir in postmaster.pid.
 if($made -and (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue)){
  $state=(Get-ScheduledTask -TaskName $task).State
  if($state -in @('Running','Queued')){
   Stop-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
   $stopWatch=[Diagnostics.Stopwatch]::StartNew()
   do {Start-Sleep -Milliseconds 700;$state=(Get-ScheduledTask -TaskName $task).State}while($state -in @('Running','Queued') -and $stopWatch.Elapsed.TotalSeconds -lt 10)
  }
  if($state -notin @('Running','Queued')){
   Unregister-ScheduledTask -TaskName $task -Confirm:$false
   $made=$false
  }
 }
 if(-not $made -and (Test-Path -LiteralPath $pidFile) -and (Test-Path -LiteralPath "$work\owned-server.json")){
  try {
   $o=Get-Content -LiteralPath "$work\owned-server.json" -Raw|ConvertFrom-Json
   $known=Get-Process -Id $o.pid -ErrorAction Stop
   $lines=[IO.File]::ReadAllLines($pidFile)
   if($lines.Count -ge 2 -and [int]$lines[0] -eq $known.Id -and
      [IO.Path]::GetFullPath($lines[1]) -ieq [IO.Path]::GetFullPath($data) -and
      $known.Path -ieq $pgExe -and $known.StartTime.ToUniversalTime().ToString('o') -ceq $o.startedUtc){
    [void](Invoke-LimitedNative $ctl @('-D',$data,'-m','fast','-t','12','-w','stop') 16 'OWNED_PARENT_CLEANUP')
    Write-Output 'PLR_OWNED_PARENT_CLEANUP requested (not admission)'
   }
  }catch{Write-Output 'PLR_OWNED_PARENT_CLEANUP not verified'}
 }
 foreach($tokenStep in @('SHELL','POSTGRES_START','POSTGRES_READY')){
  $tp=Join-Path $work "token-$tokenStep.json"
  if(Test-Path -LiteralPath $tp){
   if((Get-Item -LiteralPath $tp).Length -le 1024){
    $t=Get-Content -LiteralPath $tp -Raw|ConvertFrom-Json
    if($t.step -ceq $tokenStep -and $t.apiStage -cmatch '^[A-Z_]{3,32}$' -and
       ($t.win32 -is [int] -or $t.win32 -is [long]) -and $t.win32 -ge 0 -and $t.win32 -le 65535 -and
       $t.managedType -cmatch '^[A-Za-z0-9.]{1,50}$' -and $t.processExited -is [bool] -and $t.passed -is [bool]){
     Write-Output "PLR_TOKEN_PROBE target=$tokenStep stage=$($t.apiStage) win32=$($t.win32) managed=$($t.managedType) exited=$($t.processExited) pass=$($t.passed)"
    }
   }
  }
 }
 foreach($diag in @('primary-failure.json','cleanup-failure.json')){
  $q=Join-Path $work $diag
  if(Test-Path -LiteralPath $q){
   $d=Get-Content -LiteralPath $q -Raw|ConvertFrom-Json
   if($d.phase -cmatch '^[A-Z_]{1,15}$' -and $d.exception -cmatch '^[A-Za-z.]{1,60}$' -and $d.reason -cmatch '^[a-z0-9_]{1,25}$'){Write-Output ("PLR_CHILD_DIAGNOSTIC record=$diag phase=$($d.phase) type=$($d.exception) reason=$($d.reason)")}
  }
 }
 $cleanupOK=-not $made -and -not (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue) -and -not (Test-Path -LiteralPath $pidFile)
 if(Test-Path -LiteralPath "$work\owned-server.json"){
  $o=Get-Content -LiteralPath "$work\owned-server.json" -Raw|ConvertFrom-Json
  $known=Get-Process -Id $o.pid -ErrorAction SilentlyContinue
  if($known -and $known.StartTime.ToUniversalTime().ToString('o') -ceq $o.startedUtc){$cleanupOK=$false}
 }
 if($cleanupOK){Remove-Item -LiteralPath $low -Recurse -Force}
 else{Write-Output 'PLR_CLEANUP_UNVERIFIED ephemeral job teardown only'}
}
if(-not $cleanupOK -or (Test-Path -LiteralPath $low)){throw 'Disposable task/workspace cleanup is not verified'}
$receipt.taskRemoved=$true;$receipt.workspaceRemoved=$true
$receipt.correspondingSourceAccepted=$false;$receipt.redistributionAccepted=$false
finish
