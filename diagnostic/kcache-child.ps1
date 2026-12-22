# Runs only as the limited LocalService task principal. Do not run directly.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$root=$PSScriptRoot
$work=Join-Path $root work
. "$root\bounded-native.ps1"
. "$root\sql-evidence.ps1"
$config=Get-Content -LiteralPath "$root\scope.json" -Raw | ConvertFrom-Json
$phase='ENTRY';$script:seq=0;$sqlReason=$null
$stopEvidence=[ordered]@{attempted=$false;identityMatched=$false;pgCtlExit=$null;postgresExited=$null;postgresExit=$null;pidFileRemains=$false;verified=$false}
$proc=$null;$clean=$false;$passed=$false
$data=Join-Path $work data
$pidFile=Join-Path $data postmaster.pid
$pw=Join-Path $work password.init
$bin=Join-Path $root pgsql/bin
$ctl=Join-Path $bin pg_ctl.exe
function Phase([string]$n) {
 $script:phase=$n
 $script:seq++
 Write-AtomicJson (Join-Path $work ('phase-{0:D2}.json' -f $script:seq)) @{phase=$n}
}
function Assert-ProcessToken([string]$where,[Diagnostics.Process]$p) {
 $ans=if($where -ceq 'SHELL'){[PlrLocalServiceToken]::Current()}else{
  if($null -eq $p -or $p.HasExited){throw 'owned process already exited'}
  [PlrLocalServiceToken]::OwnedPid($p.Id)
 }
 $exited=$where -cne 'SHELL' -and $p.HasExited
 Write-AtomicJson "$work\token-$where.json" @{step=$where;passed=($ans.Pass -and -not $exited);apiStage=$ans.Stage;win32=$ans.Win32;processExited=$exited}
 if(-not $ans.Pass -or $exited){throw 'LocalService token verification failed'}
}
try {
 Phase 'ENTRY'
 if(-not [OperatingSystem]::IsWindows() -or $config.major -notin @(15,19) -or $config.scope -cnotin @('BASELINE','KCACHE')){throw 'Invalid scope'}
 Add-Type -Path "$root\localservice-token.cs"
 Assert-ProcessToken 'SHELL' $null
 Set-Location -LiteralPath $work
 $env:PATH="$bin;$env:SystemRoot\System32;$env:SystemRoot"
 $env:TEMP=$work;$env:TMP=$work
 foreach($k in @('PGSERVICE','PGSERVICEFILE','PGOPTIONS','PGHOSTADDR','PGPASSFILE')){Remove-Item "Env:$k" -ErrorAction SilentlyContinue}
 $env:PGSSLMODE='disable';$env:PGCONNECT_TIMEOUT='5';$env:PGCLIENTENCODING='UTF8'
 $cfg=Invoke-LimitedNative "$bin\pg_config.exe" @('--version') 10 'PG_VERSION'
 if($cfg.out.Trim() -cne ('PostgreSQL '+$config.version)){throw 'Unexpected PostgreSQL'}
 Phase 'INITDB'
 $env:PGPASSWORD=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
 [IO.File]::WriteAllText($pw,$env:PGPASSWORD,[System.Text.Encoding]::ASCII)
 [void](Invoke-LimitedNative "$bin\initdb.exe" @('-D',$data,'-U','pgextwin_kcache_test','-A','scram-sha-256',"--pwfile=$pw",'--encoding=UTF8','--no-locale') 65 $phase)
 Remove-Item -LiteralPath $pw
 Phase 'PG_START'
 $listener=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,0)
 try {$listener.Start();$port=$listener.LocalEndpoint.Port} finally {$listener.Stop()}
 if($port -lt 1024 -or $data -match '["\r\n]'){throw 'Invalid disposable PG target'}
 $preload=if($config.scope -ceq 'KCACHE'){' -c shared_preload_libraries=pg_stat_statements,pg_stat_kcache -c compute_query_id=on'}else{''}
 $saved=$env:PGPASSWORD;$env:PGPASSWORD=$null
 try {
  $proc=Start-Process -FilePath "$bin\postgres.exe" -WorkingDirectory $work -ArgumentList ('-D "'+$data+'" -h 127.0.0.1 -p '+$port+' -c lc_messages=C'+$preload) -RedirectStandardOutput "$work\pg-out.txt" -RedirectStandardError "$work\pg-err.txt" -PassThru
 } finally {$env:PGPASSWORD=$saved;$saved=$null}
 Write-AtomicJson "$work\owned.json" @{pid=$proc.Id;startedUtc=$proc.StartTime.ToUniversalTime().ToString('o')}
 Assert-ProcessToken 'POSTGRES_START' $proc
 Phase 'PG_READY'
 $timer=[Diagnostics.Stopwatch]::StartNew();$ok=$false
 do {
  if($proc.HasExited){throw 'Disposable postgres exited ahead of readiness'}
  $a=Invoke-LimitedNative "$bin\pg_isready.exe" @('-q','-h','127.0.0.1','-p',"$port",'-t','2') 4 $phase -AllowExit
  $ok=($a.code -eq 0)
  if(-not $ok){Start-Sleep -Milliseconds 800}
 } while(-not $ok -and $timer.Elapsed.TotalSeconds -lt 40)
 if(-not $ok){throw 'Readiness deadline'}
 $args0=@('-X','-v','VERBOSITY=verbose','-v','SHOW_CONTEXT=never','-h','127.0.0.1','-p',"$port",'-U','pgextwin_kcache_test','-d','postgres','-w','-v','ON_ERROR_STOP=1')
 $actual=(Invoke-LimitedNative "$bin\psql.exe" ($args0+@('-Atc','show data_directory')) 12 'PG_IDENTITY').out.Trim()
 $lines=[IO.File]::ReadAllLines($pidFile)
 if($lines.Count -lt 2 -or [int]$lines[0] -ne $proc.Id -or [IO.Path]::GetFullPath($lines[1]) -ine [IO.Path]::GetFullPath($data) -or [IO.Path]::GetFullPath($actual) -ine [IO.Path]::GetFullPath($data)){throw 'PostgreSQL PID and datadir did not match both locally and over SQL'}
 Assert-ProcessToken 'POSTGRES_READY' $proc
 Phase 'SQL'
 if($config.scope -ceq 'BASELINE'){
  $baseline="SELECT CASE WHEN inet_server_addr()='127.0.0.1'::inet AND current_setting('server_version_num')='$($config.serverVersionNum)' AND current_setting('shared_preload_libraries')='' AND NOT EXISTS (SELECT FROM pg_extension WHERE extname='pg_stat_kcache') THEN 'KCACHE_BASELINE_SQL_PASS' ELSE 'KCACHE_BASELINE_SQL_DENY' END"
  $sql=Invoke-LimitedNative "$bin\psql.exe" ($args0+@('-qAtc',$baseline)) 15 $phase -AllowExit
 } else {
  $sql=Invoke-LimitedNative "$bin\psql.exe" ($args0+@('-qAt','-v',"pg_major=$($config.major)",'-f',"$root\functional-traced.sql")) 75 $phase -AllowExit
 }
 $ev=Convert-KcachePsqlEvidence $sql.out $sql.err $sql.code $config.major $config.scope
 Write-AtomicJson "$work\sql-result.json" $ev
 if(-not $ev.eligible){
  $sqlReason=if($ev.reason -ceq 'psql_nonzero'){'sql_nonzero'}else{'sql_marker'}
  throw 'Fixed SQL did not pass; sanitized result already retained'
 }
 $passed=$true
} catch {
 $why=if($sqlReason){$sqlReason}elseif($_.Exception.Message -match 'deadline'){'native_deadline'}elseif($_.Exception.Message -match 'output limit'){'native_output_limit'}elseif($phase -ceq 'SQL'){'sql_other'}else{'phase_check'}
 if($phase -ceq 'SQL' -and -not (Test-Path -LiteralPath "$work\sql-result.json")){
  Write-AtomicJson "$work\sql-result.json" @{eligible=$false;reason='native_failure';category='no_error_text'}
 }
 Write-AtomicJson "$work\failure.json" @{phase=$phase;exception=$_.Exception.GetType().Name;reason=$why}
} finally {
 $env:PGPASSWORD=$null
 try {
  if(Test-Path -LiteralPath $pw){Remove-Item -LiteralPath $pw}
  if($null -ne $proc){
   Phase 'STOP';$stopEvidence.attempted=$true
   if($proc.HasExited){throw 'Premature owned PostgreSQL exit'}
   $pidInfo=[IO.File]::ReadAllLines($pidFile)
   if($pidInfo.Count -lt 2 -or [int]$pidInfo[0] -ne $proc.Id -or [IO.Path]::GetFullPath($pidInfo[1]) -ine [IO.Path]::GetFullPath($data)){throw 'Refusing stop on unverified owned data directory'}
   $stopEvidence.identityMatched=$true
   $st=Invoke-LimitedNative $ctl @('-D',$data,'-m','fast','-t','22','-w','stop') 30 $phase -AllowExit
   $stopEvidence.pgCtlExit=$st.code
   $stopEvidence.postgresExited=$proc.WaitForExit(4000)
   if($stopEvidence.postgresExited){$stopEvidence.postgresExit=$proc.ExitCode}
   $stopEvidence.pidFileRemains=Test-Path -LiteralPath $pidFile
   if($st.code -ne 0 -or -not $stopEvidence.postgresExited -or $stopEvidence.postgresExit -ne 0 -or $stopEvidence.pidFileRemains){throw 'Normal stop proof missing'}
   $stopEvidence.verified=$true
   $clean=$true
  }
 } catch {
  Write-AtomicJson "$work\cleanup-failure.json" @{phase='STOP';exception=$_.Exception.GetType().Name}
 } finally {
  if($null -ne $proc){
   $stopEvidence.postgresExited=$proc.HasExited
   if($proc.HasExited){$stopEvidence.postgresExit=$proc.ExitCode}
  }
  $stopEvidence.pidFileRemains=Test-Path -LiteralPath $pidFile
  Write-AtomicJson "$work\stop-result.json" $stopEvidence
  if($null -ne $proc){$proc.Dispose()}
 }
}
if(-not $passed -or -not $clean){throw 'Diagnostic failed; see bounded phase and token diagnostics'}
Phase 'DONE'
Write-AtomicJson "$work\complete.json" @{scope=$config.scope;major=$config.major;sid='S-1-5-19';postgresSid='S-1-5-19';sql=$true;stopped=$true;pass=$true;elevated=$false;postgresElevated=$false}
