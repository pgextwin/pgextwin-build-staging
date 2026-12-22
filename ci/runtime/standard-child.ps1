# The runner schedules this single task as LocalService; never an elevated database process.
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3.0
$base=$PSScriptRoot
$work=Join-Path $base 'work'
. "$base\bounded-native.ps1"
. "$base\sql-probe.ps1"
$allowed=@('ENTER','NON_ELEVATED','PG_VERSION','INITDB','PG_START','PG_READY','PG_IDENTITY','SQL','STOP','DONE')
$script:seq=0
$phase='ENTER'
function Mark-Phase([string]$Name){
 if($Name -cnotin $allowed){throw 'Unknown phase'}
 $script:seq++
 $dst=Join-Path $work ('phase-{0:D2}-{1}.json' -f $script:seq,$Name)
 Write-AtomicJson $dst ([ordered]@{phase=$Name;utc=[DateTime]::UtcNow.ToString('o')})
}
function Assert-LowToken([ValidateSet('SHELL','POSTGRES_START','POSTGRES_READY','BACKEND')][string]$Step,[Diagnostics.Process]$Process){
 if($Step -ceq 'SHELL'){
  $result=[PlrLocalServiceToken]::Current()
 } else {
  if($null -eq $Process -or $Process.HasExited){throw "PLR token process already exited before $Step"}
  $result=[PlrLocalServiceToken]::OwnedPid($Process.Id)
 }
 $afterExit=$Step -cne 'SHELL' -and $Process.HasExited
 Write-AtomicJson "$work\token-$Step.json" ([ordered]@{step=$Step;passed=$result.Pass -and -not $afterExit;apiStage=$result.Stage;win32=$result.Win32;managedType=$result.ManagedType;processExited=$afterExit})
 if(-not $result.Pass -or $afterExit){throw "PLR token rejected for $Step"}
}
$server=$null;$stopped=$false;$sqlPass=$false;$cleanupFailed=$false
$stageHash=$null;$primaryFailed=$false;$primaryPhase=$null
$data=Join-Path $work 'data'
$pidPath=Join-Path $data 'postmaster.pid'
$pwFile=Join-Path $work 'initpw.txt'
$pgBin=Join-Path $base 'pgsql\bin'
$pin=Get-Content -Raw -LiteralPath "$base/pins.json"|ConvertFrom-Json
$meta=Get-Content -Raw -LiteralPath "$base/runtime-meta.json"|ConvertFrom-Json
$sqlClient=$null;$backend=$null;$se=$null;$sqlStage='NOT_STARTED'
$ctl=Join-Path $pgBin 'pg_ctl.exe'
try {
 Mark-Phase $phase
 $phase='NON_ELEVATED';Mark-Phase $phase
 Add-Type -Path "$base\localservice-token.cs"
 Assert-LowToken 'SHELL'
 Set-Location -LiteralPath $work
 $env:TEMP=$work;$env:TMP=$work
 $env:JAVA_HOME=Join-Path $base 'jdk'
 $env:JAVA_TOOL_OPTIONS=$null;$env:_JAVA_OPTIONS=$null;$env:JDK_JAVA_OPTIONS=$null
 $env:PGSERVICE=$null;$env:PGSERVICEFILE=$null;$env:PGOPTIONS=$null;$env:PGHOSTADDR=$null
 $env:PGSSLMODE='disable';$env:PGCONNECT_TIMEOUT='5'
 $env:PATH="$pgBin;$env:JAVA_HOME\bin;$env:JAVA_HOME\bin\server;$env:SystemRoot\System32;$env:SystemRoot"
 $phase='PG_VERSION';Mark-Phase $phase
 $pg=Invoke-LimitedNative "$pgBin\pg_config.exe" @('--version') 10 $phase
 if($pg.out.Trim() -cne 'PostgreSQL 19.0'){throw 'Wrong unchanged PG version'}
 $phase='INITDB';Mark-Phase $phase
 $env:PGPASSWORD=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
 [IO.File]::WriteAllText($pwFile,$env:PGPASSWORD,[Text.Encoding]::ASCII)
 [void](Invoke-LimitedNative "$pgBin\initdb.exe" @('-D',$data,'-U','pj_qa_admin','--auth=scram-sha-256',"--pwfile=$pwFile",'--encoding=UTF8','--no-locale') 65 $phase)
 Remove-Item -LiteralPath $pwFile
 $phase='PG_START';Mark-Phase $phase
 $listener=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,0)
 try {$listener.Start();$port=$listener.LocalEndpoint.Port} finally {$listener.Stop()}
 if($data -match '["\r\n]' -or $port -lt 1024){throw 'Invalid disposable PostgreSQL target'}
 # Foreground postgres is an owned Process handle, not a Windows service.
 $saved=$env:PGPASSWORD;$env:PGPASSWORD=$null
 try {
  $server=Start-Process -FilePath "$pgBin\postgres.exe" -ArgumentList ('-D "'+$data+'" -h 127.0.0.1 -p '+$port) -WorkingDirectory $work -RedirectStandardOutput "$work\postgres.stdout" -RedirectStandardError "$work\postgres.stderr" -PassThru
 } finally {$env:PGPASSWORD=$saved;$saved=$null}
 Write-AtomicJson "$work\owned-server.json" ([ordered]@{pid=$server.Id;startedUtc=$server.StartTime.ToUniversalTime().ToString('o');port=$port})
 Assert-LowToken 'POSTGRES_START' $server
 $phase='PG_READY';Mark-Phase $phase
 $until=[Diagnostics.Stopwatch]::StartNew();$ready=$false
 do {
  if($server.HasExited){throw 'Disposable postgres exited before readiness'}
  $status=Invoke-LimitedNative "$pgBin\pg_isready.exe" @('-q','-h','127.0.0.1','-p',"$port",'-t','2') 4 $phase -AllowExit
  $ready=$status.code -eq 0
  if(-not $ready){Start-Sleep -Milliseconds 800}
 } while(-not $ready -and $until.Elapsed.TotalSeconds -lt 40)
 if(-not $ready){throw 'PostgreSQL readiness deadline'}
 $phase='PG_IDENTITY';Mark-Phase $phase
 $c=@('-X','-h','127.0.0.1','-p',"$port",'-U','pj_qa_admin','-d','postgres','-w','-v','ON_ERROR_STOP=1')
 $observed=(Invoke-LimitedNative "$pgBin\psql.exe" ($c+@('-Atc','show data_directory')) 12 $phase).out.Trim()
 $pidLines=[IO.File]::ReadAllLines($pidPath)
 if($pidLines.Count -lt 2 -or [int]$pidLines[0] -ne $server.Id -or
    [IO.Path]::GetFullPath($observed).TrimEnd('\') -ine [IO.Path]::GetFullPath($data).TrimEnd('\') -or
    [IO.Path]::GetFullPath($pidLines[1]).TrimEnd('\') -ine [IO.Path]::GetFullPath($data).TrimEnd('\')){
  throw 'SQL is not attached to the disposable PostgreSQL process'
 }
 Assert-LowToken 'POSTGRES_READY' $server
 $phase='SQL';Mark-Phase $phase;$sqlStage='CLIENT_PREP'
 $psSpec=[Diagnostics.ProcessStartInfo]::new()
 $psSpec.FileName=Join-Path $pgBin 'psql.exe';$psSpec.UseShellExecute=$false
 $psSpec.RedirectStandardOutput=$true;$psSpec.RedirectStandardError=$true;$psSpec.RedirectStandardInput=$true
 $psSpec.CreateNoWindow=$true;$psSpec.WorkingDirectory=$work
 $jp=(Join-Path $base 'jdk\bin\server\jvm.dll').Replace('\','/')
 $mod=(Join-Path $base 'pgsql\share\pljava\pljava-1.6.10.jar').Replace('\','/')+';'+(Join-Path $base 'pgsql\share\pljava\pljava-api-1.6.10.jar').Replace('\','/')
 foreach($arg in ($c+@('-qAt','-v','VERBOSITY=sqlstate','-v',"jvm_path=$jp",'-v',"module_path=$mod"))){[void]$psSpec.ArgumentList.Add($arg)}
 $sqlClient=[Diagnostics.Process]::new();$sqlClient.StartInfo=$psSpec
 $sqlStage='CLIENT_START'
 if(!$sqlClient.Start()){throw 'psql did not start'}
 $so=$sqlClient.StandardOutput.ReadToEndAsync();$se=$sqlClient.StandardError.ReadToEndAsync()
 $sqlStage='SUBMIT'
 $row=Join-Path $work 'backend.tsv';$flag=Join-Path $work 'backend.ready'
 if((Test-Path -LiteralPath $row) -or (Test-Path -LiteralPath $flag)){throw 'occupied_signal'}
 $sf=(Join-Path $base 'smoke.sql').Replace('\','/');$outRow=$row.Replace('\','/')
 if($sf -match "[\x00-\x1f']" -or $outRow -match "[\x00-\x1f']"){throw 'unsafe psql filename'}
 $sqlClient.StandardInput.WriteLine("\o '$outRow'");$sqlClient.StandardInput.WriteLine("\i '$sf'");$sqlClient.StandardInput.WriteLine('\o')
 # psql processes these instructions serially: reopen only AFTER closing/flushing backend.tsv.
 $outFlag=$flag.Replace('\','/');if($outFlag -match "[\x00-\x1f']"){throw 'marker_filename'}
 $sqlClient.StandardInput.WriteLine("\o '$outFlag'");$sqlClient.StandardInput.WriteLine('\qecho PLJAVA_ROW_CLOSED_V2');$sqlClient.StandardInput.WriteLine('\o');$sqlClient.StandardInput.Flush()
 $sqlStage='ROW_WAIT'
 $timer=[Diagnostics.Stopwatch]::StartNew();$fields=$null
 do {
  if($sqlClient.HasExited){throw "psql exited before Java response exit=$($sqlClient.ExitCode)"}
  $v=Read-PljCompletedRow $row $flag;if($null -ne $v){$fields=$v.Split('|');break}
  Start-Sleep -Milliseconds 300
 }while($timer.Elapsed.TotalSeconds -lt 80)
 if(!$fields){throw 'no SQL/JVM response before deadline'}
 $sqlStage='BACKEND_PID'
 $backend=Get-Process -Id ([int]$fields[0]) -ErrorAction Stop
 if($backend.Path -ine (Join-Path $pgBin 'postgres.exe') -or $backend.HasExited){throw 'wrong SQL backend'}
 $sqlStage='BACKEND_TOKEN'
 Assert-LowToken 'BACKEND' $backend
 $sqlStage='BACKEND_PARENT'
 $parentPID=[int](Get-CimInstance Win32_Process -Filter ('ProcessId='+$backend.Id) -ErrorAction Stop).ParentProcessId
 if($parentPID -ne $server.Id -or $server.HasExited){throw 'not child of our PG'}
 function PidStamp([Diagnostics.Process]$pr){return [ordered]@{pid=$pr.Id;creationFileTime=$pr.StartTime.ToUniversalTime().ToFileTimeUtc().ToString();sid='S-1-5-19';elevated=$false}}
 $load=[ordered]@{}
 foreach($ent in @(@('postgres',(Join-Path $pgBin 'postgres.exe'),$pin.postgres),@('native',(Join-Path $base 'pgsql\lib\pljava-so-1.6.10.dll'),$meta.staged),@('jvm',(Join-Path $base 'jdk\bin\server\jvm.dll'),$pin.jvm))){
  $k=$ent[0];$sqlStage=@{postgres='MODULE_PG';native='MODULE_PLJAVA';jvm='MODULE_JVM'}[$k];$full=[IO.Path]::GetFullPath($ent[1]);$expect=$ent[2];$baseName=[IO.Path]::GetFileName($full)
  $ms=@($backend.Modules|Where-Object {$_.ModuleName -ieq $baseName})
  if($ms.Count -ne 1 -or [IO.Path]::GetFullPath($ms[0].FileName) -ine $full){throw "wrong or absent loaded $k"}
  $actual=(Get-FileHash -Algorithm SHA256 -LiteralPath $ms[0].FileName).Hash.ToLowerInvariant();if($actual -cne $expect){throw "loaded $k differs"}
  $load[$k]=[ordered]@{count=$ms.Count;path=$full;sha256=$actual}
 }
 if($backend.HasExited -or $sqlClient.HasExited){throw 'SQL session no longer alive during readback'}
 $sqlStage='PROCESS_STAMPS'
 $ids=[ordered]@{shell=(PidStamp (Get-Process -Id $PID));postmaster=(PidStamp $server);backend=(PidStamp $backend)}
 $sqlStage='CLIENT_FINISH'
 $sqlClient.StandardInput.WriteLine('RESET ROLE;');$sqlClient.StandardInput.WriteLine('\q');$sqlClient.StandardInput.Close()
 if(!$sqlClient.WaitForExit(16000) -or $sqlClient.ExitCode -ne 0 -or !$backend.WaitForExit(16000)){throw 'psql or Java backend did not exit normally'}
 if(-not [Threading.Tasks.Task]::WaitAll([Threading.Tasks.Task[]]@($so,$se),2000)){throw 'psql IO did not drain'}
 $sqlPass=$true
} catch {
 $primaryFailed=$true;$primaryPhase=$phase
 # Never expose raw process output or credentials in a public diagnostic.
 $reason=if($_.Exception.Message -match 'deadline'){ 'deadline' } elseif($_.Exception.Message -match 'exit=([0-9]+)'){ 'native_exit_'+$Matches[1] } else { 'phase_check' }
 $e=$_.Exception.GetBaseException();$line=0;$site='unknown'
 foreach($loc in @('standard-child.ps1','sql-probe.ps1','bounded-native.ps1')){if($_.InvocationInfo.ScriptName -ieq (Join-Path $base $loc)){$line=[int]$_.InvocationInfo.ScriptLineNumber;$site=$loc}}
 $type=$e.GetType().FullName;if($type -cnotmatch '^(?:System|Microsoft)[.][A-Za-z0-9.]{1,112}$'){$type='System.Exception'}
 $cause=Get-PljSafeCause $e.Message;$messageSHA=Get-PljExceptionSHA $e.Message
 $etype=switch($e.GetType().Name){'IOException'{'IO'} 'UnauthorizedAccessException'{'ACCESS'} 'Win32Exception'{'WIN32'} 'ManagementException'{'WMI'} 'RuntimeException'{'POWERSHELL'} 'InvalidOperationException'{'INVALID_OP'} default{'OTHER'}}
 $stateCode='NONE';$exitCode=-1;$smokeLine=0
 try{if($sqlClient -and $sqlClient.HasExited){$exitCode=$sqlClient.ExitCode; if($se -and $se.Wait(1000)){$stateCode=Select-PljSQLState $se.Result;$smokeLine=Get-PljSmokeLine $se.Result (Join-Path $base 'smoke.sql') 45}}}catch{}
 Write-AtomicJson "$work\primary-failure.json" @{phase=$phase;sub=$sqlStage;reason=$reason;kind=$etype;hresult=[int]$e.HResult;line=$line;site=$site;type=$type;cause=$cause;exceptionSHA=$messageSHA;psqlExit=$exitCode;sqlstate=$stateCode;smokeLine=$smokeLine}
} finally {
 $env:PGPASSWORD=$null
 if($sqlClient){
  try {if(!$sqlClient.HasExited){$sqlClient.StandardInput.Close();if(!$sqlClient.WaitForExit(3000)){$sqlClient.Kill();[void]$sqlClient.WaitForExit(2000)}}}catch{}finally{$sqlClient.Dispose()}
 }
 try {
  if(Test-Path -LiteralPath $pwFile){Remove-Item -LiteralPath $pwFile}
  if($null -ne $server){
   $phase='STOP';Mark-Phase $phase
   if(-not $server.HasExited){
    $shutdown=Invoke-LimitedNative $ctl @('-D',$data,'-m','fast','-t','22','-w','stop') 30 $phase
    if($shutdown.code -ne 0 -or -not $server.WaitForExit(4000) -or $server.ExitCode -ne 0){throw 'Owned PostgreSQL fast stop was not verified'}
   } else {throw 'Owned PostgreSQL exited before the requested fast stop'}
   if(Test-Path -LiteralPath $pidPath){throw 'Postmaster PID file remains'}
   $stopped=$true
  }
 } catch {
  $cleanupFailed=$true
  Write-AtomicJson "$work\cleanup-failure.json" @{phase='STOP';exception=$_.Exception.GetType().Name;reason='stop_not_verified'}
 } finally {if($null -ne $server){$server.Dispose()}}
}
if($primaryFailed -or $cleanupFailed -or -not $sqlPass -or -not $stopped){throw "PL/Java child failed phase=$primaryPhase cleanupFailed=$cleanupFailed"}
Mark-Phase 'DONE'
Write-AtomicJson "$work\complete.json" ([ordered]@{identities=$ids;loaded=$load;sqlPid=[int]$fields[0];modulePid=$backend.Id;moduleStartTime=$ids.backend.creationFileTime;backendParent=$parentPID;
 sql=@{extversion=$fields[3];serverVersionNum=190000;javaSpec=$fields[2];role=$fields[1];superuser=$false;javaTrusted=$true;javauTrusted=$false;nullStrict=$true;vmoptions='-Djava.security.manager=allow'};
 normalStop=$stopped;postmasterExited=$stopped;backendExited=$backend.HasExited})
$backend.Dispose()
