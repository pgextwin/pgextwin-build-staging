$ErrorActionPreference='Stop';Set-StrictMode -Version 3
$b=$PSScriptRoot;$w=Join-Path $b 'work';$pg=Join-Path $b 'pgsql/bin';$d=Join-Path $w 'data'
. "$b/bounded.ps1"
$pin=Get-Content -Raw "$b/pins.json"|ConvertFrom-Json;$stage=Get-Content -Raw "$b/staged.json"|ConvertFrom-Json -AsHashtable
$phase='token';$server=$null;$result=$null;$normalStop=$false;$port=0;$env:TEMP=$w;$env:TMP=$w
function Hash-P([string]$Path){(Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()}
function Q([string]$Db,[string]$Sql){
 (Invoke-LimitedNative "$pg/psql.exe" @('-X','-w','-qAt','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p',"$port",'-d',$Db,'-U','scope_admin','-c',$Sql) 25 'PSQL').out.Trim()
}
try{
 [IO.File]::WriteAllText("$w/entered",'1');Add-Type -Path "$b/token.cs";$who=[PlrLocalServiceToken]::Current()
 if(!$who.Pass){throw 'LocalService required'}
 $env:PGCLIENTENCODING='UTF8';$env:PGSERVICE=$null;$env:PGSERVICEFILE=$null;$env:PGOPTIONS=$null;$env:PGHOSTADDR=$null;$env:PGCONNECT_TIMEOUT='4';$env:PGSSLMODE='disable'
 $phase='init';$env:PGPASSWORD=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
 [IO.File]::WriteAllText("$w/pw",$env:PGPASSWORD)
 [void](Invoke-LimitedNative "$pg/initdb.exe" @('-D',$d,'-U','scope_admin','--auth=scram-sha-256',"--pwfile=$w/pw",'--encoding=UTF8','--no-locale') 60 'INITDB')
 Remove-Item -LiteralPath "$w/pw"
 $s=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,0);try{$s.Start();$port=$s.LocalEndpoint.Port}finally{$s.Stop()}
 if($port -lt 1024){throw 'bad port'}
 $db='scope14_'+$pin.name;$phase='start'
 $env:PGPASSFILE=Join-Path $w 'loopback.pgp';[IO.File]::WriteAllText($env:PGPASSFILE,('127.0.0.1:'+$port+':*:scope_admin:'+$env:PGPASSWORD+[Environment]::NewLine))
 $saved=$env:PGPASSWORD;$env:PGPASSWORD=$null
 try{$args0='-D "'+$d+'" -h 127.0.0.1 -p '+$port+' -c autovacuum=off'
  if($pin.preload){$args0+=' -c shared_preload_libraries='+$pin.preload}
  $server=Start-Process -FilePath "$pg/postgres.exe" -ArgumentList $args0 -WorkingDirectory $w -RedirectStandardOutput "$w/server.out" -RedirectStandardError "$w/server.err" -PassThru
 }finally{$env:PGPASSWORD=$saved;$saved=$null}
 $clock=[Diagnostics.Stopwatch]::StartNew();$ok=$false
 do{if($server.HasExited){throw 'owned postmaster exited'};$r=Invoke-LimitedNative "$pg/pg_isready.exe" @('-q','-p',"$port",'-h','127.0.0.1','-t','1') 3 'READY' -AllowExit
 if($r.code -eq 0){$ok=$true;break};Start-Sleep -Milliseconds 400}while($clock.Elapsed.TotalSeconds -lt 30)
 if(!$ok){throw 'timed out at owned SQL readiness'}
 $pidfile=[IO.File]::ReadAllLines("$d/postmaster.pid");$fromSql=Q 'postgres' 'show data_directory'
 if([int]$pidfile[0] -ne $server.Id -or [IO.Path]::GetFullPath($fromSql) -ine [IO.Path]::GetFullPath($d) -or (Q 'postgres' 'show server_version_num') -ne '180007'){throw 'wrong postmaster/PG'}
 $pt=[PlrLocalServiceToken]::OwnedPid($server.Id);if(!$pt.Pass -or $server.HasExited){throw 'postmaster token'}
 [void](Q 'postgres' "CREATE DATABASE $db")
 $phase='install'
 if($pin.name -ceq 'pg_profile'){[void](Q $db 'CREATE EXTENSION dblink');[void](Q $db 'CREATE EXTENSION pg_stat_statements')}
 [void](Q $db ('CREATE EXTENSION '+$pin.sqlName))
 if((Q $db ("SELECT extversion FROM pg_extension WHERE extname='"+$pin.sqlName+"'")) -cne $pin.sqlVersion){throw 'installed SQL version'}
 $phase='module'
 $moduleHash=$null
 if($pin.dll){
  # With these two libraries explicitly preloaded, the target is the live postmaster itself.
  $want=Join-Path "$b/pgsql" ($pin.dll.Replace('/','\'));$server.Refresh()
  $mods=@($server.Modules|Where-Object {$_.FileName -ieq $want})
  if($mods.Count -ne 1 -or $server.HasExited){throw 'module not loaded from staged PG by the live owned postmaster'}
  $moduleHash=Hash-P $mods[0].FileName;if($moduleHash -cne $stage.installed[$pin.dll]){throw 'loaded/staged SHA mismatch'}
 }
 $phase='probe';$python=[IO.File]::ReadAllText("$b/python.txt").Trim()
 $env:SCOPE_EPHEMERAL_PASSWORD=$env:PGPASSWORD
 $script=if($pin.name -in @('orafce','pg_show_plans')){'probe.py'}else{'extra.py'}
 $res=Invoke-LimitedNative $python @('-I','-B',"$b/$script",$pin.name,'--psql',"$pg/psql.exe",'--port',"$port",'--db',$db,'--role','scope_admin','--receipt',"$w/probe.json") 105 'OWNED_PROBE' -AllowExit
 $env:SCOPE_EPHEMERAL_PASSWORD=$null
 if($res.code -ne 0){$detail=($res.err -split '[\r\n]'|Where-Object {$_ -match '^(RuntimeError|ValueError|TimeoutError): [a-zA-Z0-9 =_\-:()]{1,160}$'}|Select-Object -Last 1);if($detail){[IO.File]::WriteAllText("$w/sanitized.txt",$detail)};throw "probe exit $($res.code)"}
 $result=Get-Content -Raw "$w/probe.json"|ConvertFrom-Json -AsHashtable
 if($result['productAcceptance'] -ne $false -or $result['mode'] -cne $pin.name){throw 'scope mismatch'}
} catch {
 $msg=$_.Exception.Message
 $safe=if($msg -match '^[a-zA-Z0-9 ()=_/-]{1,120}$'){$msg}else{'details withheld'}
 $extra=if(Test-Path "$w/sanitized.txt"){[IO.File]::ReadAllText("$w/sanitized.txt")}else{''};[IO.File]::WriteAllText("$w/failure.txt","phase=$phase reason=$safe $extra")
 throw
} finally {
 $env:SCOPE_EPHEMERAL_PASSWORD=$null;$env:PGPASSWORD=$null
 if($server -and !$server.HasExited){
  $pf=Join-Path $d 'postmaster.pid'
  if((Test-Path $pf) -and [int]([IO.File]::ReadAllLines($pf)[0]) -eq $server.Id -and [IO.Path]::GetFullPath($server.Path) -ieq [IO.Path]::GetFullPath("$pg/postgres.exe")){
   $stop=Invoke-LimitedNative "$pg/pg_ctl.exe" @('-D',$d,'-m','fast','-w','-t','20','stop') 24 'STOP' -AllowExit
   $normalStop=$stop.code -eq 0 -and $server.WaitForExit(6000) -and !(Test-Path $pf)
  }
 }
}
if(!$result -or !$normalStop){throw 'owned PostgreSQL was not stopped normally'}
Write-AtomicJson "$w/complete.json" @{normalStop=$true;processExited=$server.HasExited;tokenOK=$who.Pass;pgTokenOK=$pt.Pass;shellSid='S-1-5-19';dbRole='scope_admin on disposable cluster only';postmasterPID=$server.Id;moduleSHA=$moduleHash;probe=$result}
