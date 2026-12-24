$ErrorActionPreference='Stop';Set-StrictMode -Version 3
$b=$PSScriptRoot;$w=Join-Path $b 'work';$pg=Join-Path $b 'pgsql/bin';$d=Join-Path $w 'data'
. "$b/bounded.ps1"
. "$b/direct.ps1"
$pin=Get-Content -Raw "$b/pins.json"|ConvertFrom-Json -AsHashtable
$stage=Get-Content -Raw "$b/staged.json"|ConvertFrom-Json -AsHashtable
$phase='token';$server=$null;$holder=$null;$loader=$null;$done=$null;$port=0;$stopCount=0
$adm='scope_admin';$db='scope14_bulkload_direct';$cli="$pg/pg_bulkload.exe";$dll="$b/pgsql/lib/pg_bulkload.dll"
$cliSHA=$pin.members['bin/pg_bulkload.exe'].sha256;$dllSHA=$pin.members['lib/pg_bulkload.dll'].sha256
function Hash-P([string]$Path){(Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()}
function Args-P([string]$Db){@('-X','-w','-qAt','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p',"$port",'-d',$Db,'-U',$adm)}
function Q([string]$Db,[string]$Sql){(Invoke-LimitedNative "$pg/psql.exe" ((Args-P $Db)+@('-c',$Sql)) 8 'PSQL').out.Trim()}
function Assert-OwnedPostmaster($S) {
 $pidf=Join-Path $d 'postmaster.pid'
 if(!$S -or $S.HasExited -or !(Test-Path -LiteralPath $pidf) -or [int]([IO.File]::ReadAllLines($pidf)[0]) -ne $S.Id -or [IO.Path]::GetFullPath($S.Path) -ine [IO.Path]::GetFullPath("$pg/postgres.exe")){throw 'wrong owned postmaster'}
}
function Begin-Pg([string]$Suffix) {
 $sargs='-D "'+$d+'" -h 127.0.0.1 -p '+$port+' -c autovacuum=off -c statement_timeout=35000 -c lock_timeout=25000 -c idle_in_transaction_session_timeout=32000'
 # Assign before waiting so the caller can safely clean up a partial start.
 $script:server=Start-Process -FilePath "$pg/postgres.exe" -ArgumentList $sargs -WorkingDirectory $w -RedirectStandardOutput "$w/server$Suffix.out" -RedirectStandardError "$w/server$Suffix.err" -PassThru
 $watch=[Diagnostics.Stopwatch]::StartNew()
 do {
  if($server.HasExited){throw 'owned postmaster exited before readiness'}
  $r=Invoke-LimitedNative "$pg/pg_isready.exe" @('-q','-p',"$port",'-h','127.0.0.1','-t','1') 3 'READY' -AllowExit
  if($r.code -eq 0){
   Assert-OwnedPostmaster $server
   if([IO.Path]::GetFullPath((Q 'postgres' 'show data_directory')) -ine [IO.Path]::GetFullPath($d) -or (Q 'postgres' 'show server_version_num') -cne '180007'){throw 'wrong owned PG data or version'}
   if(![PlrLocalServiceToken]::OwnedPid($server.Id).Pass){throw 'postmaster token'}
   return
  }
  Start-Sleep -Milliseconds 400
 }while($watch.Elapsed.TotalSeconds -lt 25)
 throw 'owned PostgreSQL readiness deadline'
}
function End-Pg {
 Assert-OwnedPostmaster $server
 $parentID=$server.Id
 $end=Invoke-LimitedNative "$pg/pg_ctl.exe" @('-D',$d,'-m','fast','-w','-t','20','stop') 24 'NORMAL_STOP' -AllowExit
 if($end.code -ne 0 -or !$server.WaitForExit(5000) -or (Test-Path -LiteralPath "$d/postmaster.pid")){throw 'owned PostgreSQL normal stop not established'}
 $script:stopCount++
 return $parentID
}
function Read-RowJSON { Q $db "SELECT json_agg(json_build_array(id,v) ORDER BY id)::text FROM public.own_direct" }
function Assert-Rows([string]$Value) {
 $sl=$Value -replace '\s',''
 if($sl -cne '[[101,"alpha"],[102,"beta"],[103,"gamma"]]'){throw 'DIRECT observed table differs from fixed three rows'}
}
try {
 [IO.File]::WriteAllText("$w/entered",'1');Add-Type -Path "$b/token.cs"
 if(![Environment]::Is64BitProcess -or ![PlrLocalServiceToken]::Current().Pass){throw 'requires x64 non-elevated LocalService'}
 # No inheritable caller PostgreSQL settings. Fixture credentials will never appear in outputs.
 Get-ChildItem Env:PG*|ForEach-Object {Remove-Item -LiteralPath ('Env:'+$_.Name)}
 $env:TEMP=$w;$env:TMP=$w;$env:PGCLIENTENCODING='UTF8';$env:PGCONNECT_TIMEOUT='4';$env:PGSSLMODE='disable'
 if((Hash-P "$b/FIXTURE-DIRECT-3.csv") -cne $pin.fixtureSHA256 -or (Hash-P $cli) -cne $cliSHA -or (Hash-P $dll) -cne $dllSHA){throw 'staged bytes not exact'}
 $phase='init'
 $pw=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
 [IO.File]::WriteAllText("$w/pw",$pw,[Text.Encoding]::ASCII)
 [void](Invoke-LimitedNative "$pg/initdb.exe" @('-D',$d,'-U',$adm,'--auth=scram-sha-256',"--pwfile=$w/pw",'--encoding=UTF8','--no-locale') 60 'INITDB')
 Remove-Item -LiteralPath "$w/pw"
 $l=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,0)
 try{$l.Start();$port=$l.LocalEndpoint.Port}finally{$l.Stop()}
 if($port -lt 1024){throw 'unexpected reserved port'}
 $env:PGPASSFILE="$w/loopback.pgp"
 [IO.File]::WriteAllText($env:PGPASSFILE,('127.0.0.1:'+$port+':*:'+$adm+':'+$pw+"`r`n"),[Text.Encoding]::ASCII);$pw=$null
 $phase='start-1';Begin-Pg '1'
 $start1=Q 'postgres' "SELECT (extract(epoch from pg_postmaster_start_time())*1000000)::bigint"
 [void](Q 'postgres' "CREATE DATABASE $db")
 [void](Q $db 'CREATE EXTENSION pg_bulkload; CREATE TABLE public.own_direct(id integer PRIMARY KEY, v text NOT NULL) USING heap')
 if((Q $db "SELECT extversion FROM pg_extension WHERE extname='pg_bulkload'") -cne '3.1.23' -or (Q $db 'SELECT count(*) FROM public.own_direct') -cne '0'){throw 'fixture extension/version/empty gate'}
 Check-LoadStatus $d
 $phase='control'
 Copy-Item -LiteralPath "$b/FIXTURE-DIRECT-3.csv" -Destination "$w/fixture.csv"
 $csv=(Join-Path $w 'fixture.csv').Replace('\','/');$loadlog=(Join-Path $w 'direct.log').Replace('\','/')
 $parse=(Join-Path $w 'parse.bad').Replace('\','/');$dup=(Join-Path $w 'duplicate.bad').Replace('\','/')
 foreach($path in @($csv,$loadlog,$parse,$dup)){if($path -cnotmatch '^[A-Za-z]:/[A-Za-z0-9_./-]+$'){throw 'unexpected fixture path characters'}}
 $ctl="$w/direct.ctl"
 [IO.File]::WriteAllLines($ctl,@('TYPE=CSV','WRITER=DIRECT',"INPUT=$csv",'OUTPUT=public.own_direct',"LOGFILE=$loadlog","PARSE_BADFILE=$parse","DUPLICATE_BADFILE=$dup",'PARSE_ERRORS=0','DUPLICATE_ERRORS=0'),[Text.Encoding]::ASCII)
 # Gate the owned DIRECT backend before writes, not a separate LOAD or a postmaster-only image check.
 $phase='lock-witness'
 $holder=Start-OwnedCaptured "$pg/psql.exe" (Args-P $db) 'scope14_direct_lock_holder' -InputPipe
 $holder.p.StandardInput.WriteLine('BEGIN; LOCK TABLE public.own_direct IN ACCESS EXCLUSIVE MODE;')
 $holder.p.StandardInput.Flush()
 $holderRow="SELECT a.pid FROM pg_stat_activity a JOIN pg_locks l ON a.pid=l.pid WHERE a.datname=current_database() AND a.application_name='scope14_direct_lock_holder' AND a.client_addr='127.0.0.1'::inet AND l.relation='public.own_direct'::regclass AND l.mode='AccessExclusiveLock' AND l.granted"
 $watch=[Diagnostics.Stopwatch]::StartNew();$lockPid=''
 do {
  if($holder.p.HasExited){throw 'owned lock holder exited'}
  $lockPid=Q $db $holderRow
  if($lockPid -cmatch '^[1-9][0-9]+$'){break}
  Start-Sleep -Milliseconds 125
 }while($watch.Elapsed.TotalSeconds -lt 8)
 if($lockPid -cnotmatch '^[1-9][0-9]+$'){throw 'no owned fixture lock witness'}
 $phase='direct'
 $loader=Start-OwnedCaptured $cli @('-h','127.0.0.1','-p',"$port",'-d',$db,'-U',$adm,$ctl) 'scope14_direct_cli'
 $cliStarted=Get-Witness $loader.p $cli $cliSHA
 $backendRow="SELECT a.pid || '|' || (extract(epoch from a.backend_start)*1000000)::bigint || '|' || (extract(epoch from pg_postmaster_start_time())*1000000)::bigint FROM pg_stat_activity a JOIN pg_locks l ON a.pid=l.pid WHERE a.datname=current_database() AND a.usename='scope_admin' AND a.application_name='scope14_direct_cli' AND a.client_addr='127.0.0.1'::inet AND a.backend_type='client backend' AND a.wait_event_type='Lock' AND a.query LIKE 'SELECT * FROM pgbulkload.pg_bulkload(%' AND l.relation='public.own_direct'::regclass AND l.mode='AccessExclusiveLock' AND NOT l.granted AND $lockPid = ANY(pg_blocking_pids(a.pid))"
 $watch=[Diagnostics.Stopwatch]::StartNew();$actual=''
 do {
  if($loader.p.HasExited -or $holder.p.HasExited){throw 'CLI or holder ended before DLL readback'}
  $actual=Q $db $backendRow
  if($actual -cmatch '^[1-9][0-9]+\|[1-9][0-9]+\|[1-9][0-9]+$'){break}
  Start-Sleep -Milliseconds 100
 }while($watch.Elapsed.TotalSeconds -lt 10)
 if($actual -cnotmatch '^[1-9][0-9]+\|[1-9][0-9]+\|[1-9][0-9]+$'){throw 'no DIRECT backend blocked by own fixture lock'}
 $ids=$actual.Split('|')
 if([int]$ids[0] -eq $server.Id -or $ids[0] -ceq $lockPid -or $ids[2] -cne $start1){throw 'wrong backend identity'}
 $backend=Get-Process -Id ([int]$ids[0]) -ErrorAction Stop
 try{$backendStarted=Get-Witness $backend "$pg/postgres.exe" $dllSHA $dll
  if((Q $db $backendRow) -cne $actual -or (Get-Witness $backend "$pg/postgres.exe" $dllSHA $dll) -cne $backendStarted -or (Get-Witness $loader.p $cli $cliSHA) -cne $cliStarted){throw 'backend/CLI identity changed while reading'}
 }finally{$backend.Dispose()}
 $holder.p.StandardInput.WriteLine('COMMIT;')
 $holder.p.StandardInput.WriteLine('\q')
 $holder.p.StandardInput.Close()
 $unlock=Finish-OwnedCaptured $holder 5000 'fixture unlock';if($unlock.code -ne 0){throw 'fixture lock release failed'}
 $end=Finish-OwnedCaptured $loader 40000 'DIRECT CLI';$summary=Read-DirectSummary $end.text $end.code
 if((Hash-P $cli) -cne $cliSHA -or (Hash-P $dll) -cne $dllSHA){throw 'package mutated after load'}
 $phase='check-rows'
 $before=Read-RowJSON
 Assert-Rows $before
 Check-BadFile $parse;Check-BadFile $dup;Check-LoadStatus $d
 if(!(Test-Path -LiteralPath $loadlog) -or (Get-Item -LiteralPath $loadlog).Length -le 0){throw 'DIRECT log missing'}
 $phase='normal-restart'
 $firstPid=End-Pg
 Check-LoadStatus $d
 Begin-Pg '2'
 $start2=Q 'postgres' "SELECT (extract(epoch from pg_postmaster_start_time())*1000000)::bigint"
 if([long]$start2 -le [long]$start1){throw 'did not restart owned PostgreSQL'}
 $after=Read-RowJSON
 Assert-Rows $after
 $secondPid=End-Pg
 Check-LoadStatus $d
 $done=@{mode='DIRECT';productAcceptance=$false;pgVersion='18.7';windowsX64=$true;db=$db;serverLoopbackOnly=$true;cliExit=$end.code;
  cliPID=$loader.p.Id;cliCreatedFileTimeUtc=$cliStarted;actualCliSHA=$cliSHA;actualBackendDLLSHA=$dllSHA;backendPID=[int]$ids[0];
  backendStartSqlMicros=$ids[1];backendCreatedFileTimeUtc=$backendStarted;heldByPid=[int]$lockPid;sameLiveImageObservedTwice=$true;
  normalStop=$true;normalStopCount=$stopCount;freshPostmasterStarts=@($start1,$start2);postmasterPids=@($firstPid,$secondPid);
  tokenOK=$true;ownedBackendAndCliTokensOK=$true;pgTokenOK=$true;processExited=$server.HasExited;shellSid='S-1-5-19';
  fixtureSHA256=$pin.fixtureSHA256;sqlExtVersion='3.1.23';noLoadStatusResidual=$true;emptyBadFiles=$true;summary=$summary;
  before=(ConvertFrom-Json -InputObject $before -NoEnumerate);after=(ConvertFrom-Json -InputObject $after -NoEnumerate);
  reportLogSHA256=(Hash-P $loadlog);recoveryExecuted=$false;bufferedExecuted=$false;parallelExecuted=$false}
} catch {
 $msg=$_.Exception.Message
 $safe=if($msg -match '^[a-zA-Z0-9 ()=:_/-]{1,130}$'){$msg}else{'details withheld'}
 [IO.File]::WriteAllText("$w/failure.txt","phase=$phase reason=$safe")
 throw
} finally {
 if($holder -and !$holder.p.HasExited){try{$holder.p.StandardInput.Close();[void]$holder.p.WaitForExit(1500)}catch{}}
 if($loader -and !$loader.p.HasExited){[void]$loader.p.WaitForExit(8000)}
 if($server -and !$server.HasExited){try{[void](End-Pg)}catch{}}
 if($loader){$loader.p.Dispose()}
 if($holder){$holder.p.Dispose()}
 if($env:PGPASSFILE -and (Test-Path -LiteralPath $env:PGPASSFILE)){Remove-Item -LiteralPath $env:PGPASSFILE -Force}
 $env:PGPASSFILE=$null
}
if(!$done -or $done.normalStopCount -ne 2){throw 'incomplete DIRECT diagnostic'}
Write-AtomicJson "$w/complete.json" $done
