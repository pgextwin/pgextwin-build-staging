param([string]$Base)
$ErrorActionPreference='Stop'
$w="$Base\work"; $up="$Base\upstream"; $bin="$Base\pgsql\bin"; $r=[ordered]@{ok=$false;phase='TOKEN';suiteStarted=$false;normalShutdown=$false;productAcceptance=$false}
$start=$false
function CheckExit([string]$where){if($LASTEXITCODE -ne 0){throw "$where exit=$LASTEXITCODE"}}
function Save-Json($obj,[string]$name){
 $dst=Join-Path $w $name;$tmp=$dst+'.tmp'
 [IO.File]::WriteAllText($tmp,($obj|ConvertTo-Json -Depth 7),[Text.UTF8Encoding]::new($false))
 [IO.File]::Move($tmp,$dst,$true)
}
function Phase([string]$value){
 $r.phase=$value
 Save-Json ([ordered]@{phase=$value;utc=[DateTimeOffset]::UtcNow.ToString('o');suiteStarted=$r.suiteStarted}) 'worker-phase.json'
}
try{
 Phase 'TOKEN'
 $env:TEMP=$env:TMP=$w; $env:LC_ALL='C';$env:LANG='C';$env:PGCLIENTENCODING='UTF8';$env:Path="$bin;C:\Program Files\Git\usr\bin;$env:Path"
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
 $r.sid=$identity.User.Value
 if($r.sid -ne 'S-1-5-19' -or @($identity.Groups.Value) -contains 'S-1-5-32-544'){throw 'not standard LocalService'}
 $cfg=Get-Content "$Base\ci\lane.json" -Raw|ConvertFrom-Json
 $pins=Get-Content "$Base\ci\pins.json" -Raw|ConvertFrom-Json
 $slot=$pins.sdk.([string]$cfg.major)
 Phase 'INITDB'; & "$bin\initdb.exe" -D "$w\db" -A trust -U postgres --encoding=UTF8 --no-locale *> "$w\init.log";CheckExit initdb
 $lis=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,0);$lis.Start();$port=$lis.LocalEndpoint.Port;$lis.Stop()
 Phase 'LOCALSERVER_START'
 $py=(Get-Content "$Base\ci\host.json" -Raw|ConvertFrom-Json).python
 if(![IO.Path]::IsPathFullyQualified($py) -or [IO.Path]::GetFileName($py) -ine 'python.exe'){throw 'fixed helper host missing'}
 & $py -I -B "$Base\ci\serverctl.py" start $Base "$port" *> "$w\server-helper-start.log";CheckExit serverctl_start
 $r.serverReady=Get-Content "$w\server-ready.json" -Raw|ConvertFrom-Json
 if($r.serverReady.ready -ne $true -or $r.serverReady.port -ne $port){throw 'owned server readiness mismatch'}
 $start=$true
 $args0=@('-X','-h','127.0.0.1','-p',"$port",'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1')
 Phase 'PR_SMOKE'
 $v=& "$bin\psql.exe" @args0 -Atc "SHOW server_version_num";CheckExit version
 $rel=$slot.release.Split('-')[0].Split('.'); if([int]$v -ne (([int]$rel[0])*10000+[int]$rel[1])){throw 'server major/minor mismatch'}
 $r.serverVersionNum=[int]$v
 $dd=& "$bin\psql.exe" @args0 -Atc "SHOW data_directory";CheckExit data_directory
 if([IO.Path]::GetFullPath([string]$dd) -ine [IO.Path]::GetFullPath("$w\db")){throw 'connected data directory mismatch'}
 $r.connectedOwnedDataDirectory=$true
 & "$bin\psql.exe" @args0 -f "$Base\ci\smoke.sql" *> "$w\smoke.log";CheckExit smoke
 Phase 'BOUNDARY'; & "$bin\psql.exe" @args0 -f "$Base\ci\boundary.sql" *> "$w\boundary.log"; CheckExit boundary
 Phase 'SAME_BACKEND_DLL'
 $forward=$Base.Replace('\','/')
 @("SELECT '1.2.3'::semver;","\pset format unaligned","\pset tuples_only on","SELECT pg_backend_pid() \g '$forward/work/backend.pid'","\! powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File $Base\ci\observe.ps1 -Base $Base")|Set-Content "$w\load.sql" -Encoding ascii
 & "$bin\psql.exe" @args0 -f "$w\load.sql" *> "$w\load.log";CheckExit load
 $module=Get-Content "$w\module.json" -Raw|ConvertFrom-Json
 if(!$module.backendPid -or $module.sha256 -cne (Get-FileHash "$Base\pgsql\lib\semver.dll").Hash.ToLowerInvariant()){throw 'observed module mismatch'}
 $r.module=$module
 Phase 'PREPARE_REGRESS'
 & "$bin\createdb.exe" -h 127.0.0.1 -p $port -U postgres regsemver;CheckExit createdb
 Copy-Item -LiteralPath "$up\test" -Destination "$w\test" -Recurse
 # Only the upstream Unix scratch literal is mapped; assertions and expected bytes untouched.
 $p="$w\test\sql\base.sql";$txt=[IO.File]::ReadAllText($p)
 $old="'/tmp/semver_binary_copy.bin'";if([regex]::Matches($txt,[regex]::Escape($old)).Count -ne 1){throw 'scratch fixture preimage'}
 [IO.File]::WriteAllText($p,$txt.Replace($old,"'$forward/work/semver_binary_copy.bin'"),[Text.UTF8Encoding]::new($false))
 $r.baseFixtureSha256=(Get-FileHash $p).Hash.ToLowerInvariant()
 $reg=Join-Path $Base $slot.regress.path
 $out=New-Item -ItemType Directory -Path "$w\result"
 Push-Location $w
 try{
  $r.suiteStarted=$true;Phase 'UPSTREAM_REGRESS'
  & $reg "--bindir=$bin" "--inputdir=$w\test" "--expecteddir=$w\test" "--outputdir=$w\result" --use-existing --dbname=regsemver --host=127.0.0.1 "--port=$port" --user=postgres base corpus *> "$w\regress.log";CheckExit pg_regress
  foreach($s in @('base','corpus')){
   $a=[IO.File]::ReadAllText("$w\result\results\$s.out")
   $need=if($s -eq 'base'){408}else{76}
   $expectedNeg=if($s -eq 'corpus'){1}else{0}
   $neg=@([regex]::Matches($a,'(?m)^not ok [^\r\n]+')|ForEach-Object {$_.Value})
   if([regex]::Matches($a,'(?m)^(?:not )?ok [0-9]+\b').Count -ne $need -or $neg.Count -ne $expectedNeg -or ($expectedNeg -and $neg[0] -cnotmatch '^not ok 36 - .* # TODO Large versions overflow integer bounds$')){throw "$s unexpected TAP result"}
  }
 }finally{Pop-Location}
 $r.baseTAP=408;$r.corpusTAP=76;$r.corpusExpectedTODO=1;Phase 'DONE';$r.ok=$true
}catch{$r.error=$_.Exception.Message;$r.errorId=$_.FullyQualifiedErrorId;$r.errorLine=$_.InvocationInfo.ScriptLineNumber;foreach($f in @('regress.log','smoke.log','boundary.log','load.log','server-helper-start.log','init.log','server.log')){if(Test-Path "$w\$f"){$r.lastLog=$f;$r.tail=@(Get-Content "$w\$f" -Tail 12);break}}
 if(Test-Path "$w\result\regression.diffs"){$r.diffTail=@(Get-Content "$w\result\regression.diffs" -Tail 30)}
}finally{
 try{
 if($start -or (Test-Path -LiteralPath "$w\server-owner.json" -PathType Leaf)){
  Save-Json ([ordered]@{phase='SHUTDOWN';previousPhase=$r.phase;suiteStarted=$r.suiteStarted}) 'worker-phase.json'
  & $py -I -B "$Base\ci\serverctl.py" stop $Base *> "$w\server-helper-stop.log"
  if($LASTEXITCODE -eq 0){
   $r.serverStopped=Get-Content "$w\server-stopped.json" -Raw|ConvertFrom-Json
   $r.normalShutdown=($r.serverStopped.normalShutdown -eq $true -and $r.serverStopped.pidGone -eq $true -and $r.serverStopped.pidFileAbsent -eq $true)
  }else{$r.normalShutdown=$false;$r.cleanupError="serverctl stop exit=$LASTEXITCODE"}
 }
 }catch{$r.cleanupError=$_.Exception.Message;$r.normalShutdown=$false}
 finally{Save-Json $r 'worker.json'}
}
if(!$r.ok -or !$r.normalShutdown){exit 1}
