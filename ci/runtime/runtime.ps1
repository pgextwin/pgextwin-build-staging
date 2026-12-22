$ErrorActionPreference='Stop';Set-StrictMode -Version 3.0
 $caseRoot=$PSScriptRoot;$w=Join-Path $env:GITHUB_WORKSPACE 'ci-receipt';$d=Join-Path $env:RUNNER_TEMP ('lane-'+$env:GITHUB_RUN_ID)
 if($env:GITHUB_REPOSITORY -cne 'pgextwin/pgextwin-build-staging' -or $env:GITHUB_RUN_ATTEMPT -cne '1' -or $env:GITHUB_REF -cne 'refs/heads/rehearsal/verify-pljava-1610-pg19-sql-localservice-v3'){throw 'invalid Run context'}
 function HashExact([string]$path){return (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
 . "$caseRoot/bounded-native.ps1"
 . "$caseRoot/sql-probe.ps1"
 $pin=Get-Content -Raw -LiteralPath "$caseRoot/pins.json"|ConvertFrom-Json
 $oldPath=Join-Path $caseRoot 'v5-readback.json';$oldSHA=HashExact $oldPath
 if($oldSHA -cne '0ef2c357d8de10bf4c134568e0e5b67534c4f4248df99b0b15e723fe579b7df5'){throw 'old evidence corrupted'}
 $prior=Get-Content -Raw -LiteralPath $oldPath|ConvertFrom-Json
 $curr=Get-Content -Raw -LiteralPath "$w/readback.json"|ConvertFrom-Json
 foreach($report in @($curr,$prior)){
  if($report.scope -cne 'WINDOWS_PG19_REAL_PLJAVA_MSVC_LINK_NOT_DB_LOAD' -or $report.coffObjectCount -ne 54 -or $report.nativeSourceCount -ne 54 -or $report.v3InputsMatched -ne 34 -or
     $report.sdkArchiveSHA -cne $pin.pgsdk -or $report.jdkSha -cne $pin.jdk -or $report.jvmSha -cne $pin.jvm -or $report.noticeRawSHA -cne $pin.notice -or $report.noticeArchiveSHA -cne $pin.notice -or
     $report.productAcceptance -ne $false -or $report.databaseStarted -ne $false -or $report.jvmLoadedInPostgres -ne $false -or $report.nativeDllSha -cnotmatch '^[0-9a-f]{64}$'){throw 'incomplete native acceptance'}
 }
 if($curr.repo -cne $env:GITHUB_REPOSITORY -or $curr.ref -cne $env:GITHUB_REF -or $curr.sha -cne $env:GITHUB_SHA -or $curr.run -cne $env:GITHUB_RUN_ID -or $curr.attempt -cne '1'){throw 'live native provenance'}
 if($prior.sha -cne $pin.nativeHead -or $prior.run -cne '50994856746' -or $prior.attempt -cne '1' -or $prior.nativeDllSha -cne '926ea7f755b0692711fd016139c0f9298170ede110d989bd79fc42cf9a9a041a'){throw 'old native identity'}
 $label='plj-pg19-sql-a1-'+$env:GITHUB_RUN_ID;$low=Join-Path $env:ProgramData $label;$task=$label
 if($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{5,14}$' -or (Test-Path -LiteralPath $low) -or (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue)){throw 'workspace or task occupied'}
 $src=Join-Path $d 'native-src';$jdirs=@(Get-ChildItem -LiteralPath "$d/jdk" -Directory -Filter 'jdk-21.0.13.1+2*')
 if($jdirs.Count -ne 1){throw 'JDK input not unique'}
 $work=Join-Path $low 'work';$pgRoot=Join-Path $low 'pgsql';$javaRoot=Join-Path $low 'jdk';$pgexe=Join-Path $pgRoot 'bin/postgres.exe'
 $registered=$false;$clean=$false;$child=$null
 function RPath([string]$p){return [IO.Path]::GetFullPath($p).TrimEnd('\')}
 function StageFile([string]$from,[string]$to,[string]$want){if((HashExact $from) -cne $want -or (Test-Path -LiteralPath $to)){throw 'source hash or destination occupied'};[IO.File]::Copy($from,$to,$false);if((HashExact $to) -cne $want){throw 'staged hash mismatch'}}
 try {
  [void][IO.Directory]::CreateDirectory($low);& icacls.exe $low /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null;if($LASTEXITCODE){throw 'lab ACL failed'}
  [void][IO.Directory]::CreateDirectory($work);& icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null;if($LASTEXITCODE){throw 'data ACL failed'}
  Copy-Item -LiteralPath "$d/edb/pgsql" -Destination $pgRoot -Recurse
  Copy-Item -LiteralPath $jdirs[0].FullName -Destination $javaRoot -Recurse
  if((HashExact $pgexe) -cne $pin.postgres -or (HashExact "$javaRoot/bin/server/jvm.dll") -cne $pin.jvm){throw 'PG or JVM bytes differ'}
  $table=@{};foreach($key in @('pkglibdir','sharedir','sysconfdir')){
   $x=(Invoke-LimitedNative "$pgRoot/bin/pg_config.exe" @("--$key") 10 'CONFIG_DIR').out.Trim()
   if(!(RPath $x).StartsWith((RPath $pgRoot)+'\',[StringComparison]::OrdinalIgnoreCase)){throw "external install destination $key"}
   $table[$key]=RPath $x
  }
  if($table.pkglibdir -ine (RPath "$pgRoot/lib") -or $table.sharedir -ine (RPath "$pgRoot/share")){throw 'unexpected PG layout'}
  $sh=Join-Path $table.sharedir 'pljava';if(Test-Path -LiteralPath $sh){throw 'stale PLJava installation'}
  foreach($q in @($sh,$table.sysconfdir)){[void][IO.Directory]::CreateDirectory($q)}
  $dllPath=Join-Path $table.pkglibdir 'pljava-so-1.6.10.dll'
  StageFile "$src/pljava-so/target/pljava-pgxs/pljava-so-1.6.10.dll" $dllPath $curr.nativeDllSha
  StageFile "$src/pljava/target/pljava-1.6.10.jar" "$sh/pljava-1.6.10.jar" $pin.jars.impl
  StageFile "$src/pljava-api/target/pljava-api-1.6.10.jar" "$sh/pljava-api-1.6.10.jar" $pin.jars.api
  $prefix='pljava-packaging/src/main/resources/'
  foreach($item in @(@('pljava.control','control',(Join-Path $table.sharedir 'extension/pljava.control')), @('pljava.sql','sql',(Join-Path $sh 'pljava--1.6.10.sql')), @('pljava.policy','policy',(Join-Path $table.sysconfdir 'pljava.policy')))){
   $name=$item[0];$kind=$item[1];$dest=$item[2];$rel=$prefix+$name;$f=Join-Path $src $rel
   if((HashExact $f) -cne $pin.sourceRaw.PSObject.Properties[$rel].Value -or (Test-Path -LiteralPath $dest)){throw "unexpected raw or existing $kind"}
   $text=[IO.File]::ReadAllText($f,[Text.UTF8Encoding]::new($false,$true))
   if($kind -ceq 'control'){$text=$text.Replace('$'+'{project.version}','1.6.10')}
   if($kind -ceq 'sql'){$text=$text.Replace('$'+'{module.pathname}','pljava-so-1.6.10')}
   [IO.File]::WriteAllText($dest,$text,[Text.UTF8Encoding]::new($false))
   if((HashExact $dest) -cne $pin.scripts.PSObject.Properties[$kind].Value){throw "wrong staged $kind"}
  }
  if((HashExact "$caseRoot/smoke.sql") -cne $pin.smokeSHA -or (HashExact "$src/COPYRIGHT") -cne $pin.notice){throw 'smoke/notice mismatch'}
  foreach($f in @('standard-child.ps1','sql-probe.ps1','localservice-token.cs','bounded-native.ps1','smoke.sql','pins.json')){Copy-Item -LiteralPath (Join-Path $caseRoot $f) -Destination $low}
  $built=$curr.nativeDllSha;$staged=HashExact $dllPath
  Write-AtomicJson "$low/runtime-meta.json" @{built=$built;staged=$staged}
  $a=New-ScheduledTaskAction -Execute (Get-Command pwsh.exe).Source -Argument ('-NoProfile -NonInteractive -File "'+$low+'\standard-child.ps1"') -WorkingDirectory $work
  $user=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
  $opts=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 7) -MultipleInstances IgnoreNew
  Register-ScheduledTask -Action $a -Principal $user -Settings $opts -TaskName $task|Out-Null;$registered=$true;Start-ScheduledTask -TaskName $task
  $time=[Diagnostics.Stopwatch]::StartNew()
  do {Start-Sleep -Seconds 2;$state=(Get-ScheduledTask -TaskName $task).State
   if($time.Elapsed.TotalSeconds -ge 40 -and !(Test-Path -LiteralPath "$work/phase-01-ENTER.json")){throw 'limited task did not enter'}
   if($state -notin @('Running','Queued') -and (Test-Path -LiteralPath "$work/phase-01-ENTER.json")){break}
  }while($time.Elapsed.TotalSeconds -lt 365)
  $info=Get-ScheduledTaskInfo -TaskName $task
  if($state -in @('Running','Queued') -or $info.LastTaskResult -ne 0 -or !(Test-Path -LiteralPath "$work/complete.json")){throw "limited task failure or timeout $state/$($info.LastTaskResult)"}
  $child=Get-Content -Raw -LiteralPath "$work/complete.json"|ConvertFrom-Json
  foreach($step in @('SHELL','POSTGRES_START','POSTGRES_READY','BACKEND')){
   $t=Get-Content -Raw -LiteralPath "$work/token-$step.json"|ConvertFrom-Json
   if($t.step -cne $step -or $t.passed -isnot [bool] -or !$t.passed -or $t.apiStage -cne 'VERIFIED' -or $t.win32 -ne 0 -or $t.processExited -ne $false){throw "token gate $step"}
  }
  if(!$child.normalStop -or !$child.backendExited -or !$child.postmasterExited){throw 'no normal exit'}
 } finally {
  if($registered){
   if((Get-ScheduledTask -TaskName $task).State -in @('Running','Queued')){Stop-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue;Start-Sleep -Seconds 2}
   if((Get-ScheduledTask -TaskName $task).State -notin @('Running','Queued')){Unregister-ScheduledTask -TaskName $task -Confirm:$false;$registered=$false}
  }
  $ownedPath=Join-Path $work 'owned-server.json';$data=Join-Path $work 'data';$pidfile=Join-Path $data 'postmaster.pid'
  if(!$registered -and (Test-Path -LiteralPath $ownedPath) -and (Test-Path -LiteralPath $pidfile)){
   try{$o=Get-Content -Raw -LiteralPath $ownedPath|ConvertFrom-Json;$pidLines=[IO.File]::ReadAllLines($pidfile)
    $pr=Get-Process -Id ([int]$o.pid) -ErrorAction Stop
    if($pidLines.Count -ge 2 -and [int]$pidLines[0] -eq $pr.Id -and (RPath $pidLines[1]) -ieq (RPath $data) -and (RPath $pr.Path) -ieq (RPath $pgexe) -and $pr.StartTime.ToUniversalTime().ToString('o') -ceq $o.startedUtc){
     [void](Invoke-LimitedNative "$pgRoot/bin/pg_ctl.exe" @('-D',$data,'-m','fast','-w','-t','12','stop') 16 'OWNED_FALLBACK')
    }
   }catch{Write-Host 'PLJAVA_SQL_OWNED_STOP_NOT_VERIFIED'}
  }
  $clean=!$registered -and !(Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue) -and !(Test-Path -LiteralPath $pidfile)
  if(Test-Path -LiteralPath $ownedPath){$o=Get-Content -Raw -LiteralPath $ownedPath|ConvertFrom-Json;$pr=Get-Process -Id ([int]$o.pid) -ErrorAction SilentlyContinue;if($pr -and $pr.StartTime.ToUniversalTime().ToString('o') -ceq $o.startedUtc){$clean=$false}}
  if($child){
   foreach($key in @('backend','postmaster','shell')){$rec=$child.identities.PSObject.Properties[$key].Value;$live=Get-Process -Id $rec.pid -ErrorAction SilentlyContinue;if($live -and $live.StartTime.ToUniversalTime().ToFileTimeUtc().ToString() -ceq $rec.creationFileTime){$clean=$false}}
  }
  if(Test-Path -LiteralPath "$work/primary-failure.json"){$err=Get-Content -Raw -LiteralPath "$work/primary-failure.json"|ConvertFrom-Json;$allowedText=(Get-PljSafeCause $err.cause);if($err.cause -cin @('WITHHELD','OS_SHARING_VIOLATION','OS_ACCESS_DENIED')){$allowedText=$err.cause}
   if($err.exceptionSHA -cmatch '^[0-9a-f]{64}$' -and $err.cause -ceq $allowedText -and $err.type -cmatch '^(?:System|Microsoft)[.][A-Za-z0-9.]{1,112}$' -and $err.site -cin @('standard-child.ps1','sql-probe.ps1','bounded-native.ps1','unknown') -and $err.phase -cin @('ENTER','NON_ELEVATED','PG_VERSION','INITDB','PG_START','PG_READY','PG_IDENTITY','SQL','STOP','DONE') -and $err.sub -cin @('NOT_STARTED','CLIENT_PREP','CLIENT_START','SUBMIT','ROW_WAIT','BACKEND_PID','BACKEND_TOKEN','BACKEND_PARENT','MODULE_PG','MODULE_PLJAVA','MODULE_JVM','PROCESS_STAMPS','CLIENT_FINISH') -and $err.reason -cmatch '^(?:deadline|phase_check|native_exit_[0-9]{1,10})$' -and $err.kind -cin @('IO','ACCESS','WIN32','WMI','POWERSHELL','INVALID_OP','OTHER') -and $err.sqlstate -cmatch '^(?:NONE|[A-Z0-9]{5})$'){Write-Host ("SQL_FAILED phase={0} sub={1} reason={2} kind={3} hresult={4} line={5} psqlExit={6} sqlstate={7} exceptionType={8} site={9} originalCause={10} exceptionMessageSHA={11} smokeLine={12}" -f $err.phase,$err.sub,$err.reason,$err.kind,([int]$err.hresult),([int]$err.line),([int]$err.psqlExit),$err.sqlstate,$err.type,$err.site,$allowedText,$err.exceptionSHA,([int]$err.smokeLine))}}
  if($clean -and (Test-Path -LiteralPath $low)){Remove-Item -LiteralPath $low -Recurse -Force}
 }
 if(!$child -or !$clean -or (Test-Path -LiteralPath $low)){throw 'SQL/disposal not accepted'}
 $r=[ordered]@{repo=$env:GITHUB_REPOSITORY;repoID='1504524330';attempt=1;productAcceptance=$false;mode='SAME_JOB_BUILD_AND_TEST';nativeContext=@($prior.run,$prior.sha,$prior.ref);sqlContext=@($curr.run,$curr.sha,$curr.ref);v5ReadbackSHA=$oldSHA;nativeChecks=@{pass=$true;objects=$curr.coffObjectCount;headerPins=32;notice=$curr.noticeRawSHA};dll=@{built=$built;staged=$staged;loaded=$child.loaded.native.sha256};v5NativeDLL=$prior.nativeDllSha;v5NativeDLLInReadback=$prior.nativeDllSha;sameAsV5Bytes=($built -ceq $prior.nativeDllSha);identities=$child.identities;sqlPid=$child.sqlPid;modulePid=$child.modulePid;moduleStartTime=$child.moduleStartTime;backendParent=$child.backendParent;pgroot=$pgRoot;javahome=$javaRoot;loaded=$child.loaded;sql=$child.sql;officialPolicy=$true;cleanup=@{backendExited=$child.backendExited;postmasterExited=$child.postmasterExited;normalStop=$child.normalStop;noTrackedProcess=$clean;workspaceRemoved=$true;taskRemoved=$true}}
 foreach($k in @('jdk','jvm','pgsdk','postgres','notice','smokeSHA','v5WorkflowSHA','jars','scripts')){$r[$k]=$pin.PSObject.Properties[$k].Value}
 Write-AtomicJson "$w/sql-readback.json" $r
 & python (Join-Path $caseRoot 'verify.py') "$w/sql-readback.json" $oldPath $oldSHA $prior.run $prior.ref $curr.run $curr.sha $curr.ref $prior.nativeDllSha
 if($LASTEXITCODE){throw 'independent runtime result verification failed'}

