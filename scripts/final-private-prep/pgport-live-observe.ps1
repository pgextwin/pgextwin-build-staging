#Requires -Version 7.0
param([Parameter(Mandatory)][string]$ExpectedCommit,[Parameter(Mandatory)][string]$AllowPinnedGet)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
# A real first Run failed before returning any observation. Record only a
# bounded phase/type/line, including errors before the old inner try.
$phase='PRIVATE_CONTEXT';$out=$null;$outOwned=$false;$r=$null
$base=$null;$registered=$false;$rules=$false;$owned=$false;$removed=$false
$name="pgextwin-pgport-$env:GITHUB_RUN_ID";$group="$name-egress"
try{
    $python=(Get-Command python.exe -CommandType Application|Select-Object -First 1).Source
    & $python -I -B "$PSScriptRoot/private-context.py" --expected-commit $ExpectedCommit
    if($LASTEXITCODE){throw 'PRIVATE_CONTEXT_REJECTED'}
    $phase='FRESH_RECEIPT_DIR'
    $out=Join-Path $env:RUNNER_TEMP ("pgextwin-pgport-observe-"+$env:GITHUB_RUN_ID)
    if(Test-Path -LiteralPath $out){throw 'FRESH_RECEIPT_DIR'}
    New-Item -ItemType Directory -Path $out|Out-Null;$outOwned=$true
    $r=[ordered]@{schema='pgextwin.private-pgport-live/v1';repo=$env:GITHUB_REPOSITORY;run=$env:GITHUB_RUN_ID;attempt=1;commit=$ExpectedCommit;ref=$env:GITHUB_REF;status='HOLD_NOT_RUN';phase=$phase;failure=$null;port=$null;dynamic=$null;excluded=@();sdkSha256=$null;sdkOriginalDeleted=$false;sdkStageFailure=$null;workerTask=$null;workerFailure=$null;workerStopFailure=$null;cleanupDetails=$null;netshObserved=$false;actualBindObserved=$false;actualPgStarted=$false;actualPgStopped=$false;ownedLoopbackObserved=$false;cleanupSafe=$false;formalBindingCount=0}
    $phase='CANDIDATE_METADATA'
    $root=(Resolve-Path -LiteralPath "$PSScriptRoot/../..").Path
    $m=Get-Content -Raw -LiteralPath "$root/build/metadata/postgresql.json"|ConvertFrom-Json
    $row=@($m.postgresql|Where-Object {$_.major -eq 16})
    if($row.Count -ne 1){throw 'EXACT_PG16_SCOPE'}
    $port=[int]$row[0].testPort;$r.port=$port
    if($port -lt 1024 -or $port -ge 49152){throw 'DECLARED_PORT_EXCLUDED'}
    $phase='NETSH_DYNAMIC'
    $netsh=Join-Path $env:SystemRoot 'System32/netsh.exe'
    $dynamic=(& $netsh interface ipv4 show dynamicport tcp 2>&1|Out-String)
    if($LASTEXITCODE){throw 'NETSH_DYNAMIC'}
    $start=[regex]::Matches($dynamic,'(?im)^\s*Start Port\s*:\s*(\d+)\s*$')
    $count=[regex]::Matches($dynamic,'(?im)^\s*Number of Ports\s*:\s*(\d+)\s*$')
    if($start.Count -ne 1 -or $count.Count -ne 1){throw 'NETSH_DYNAMIC_FORMAT'}
    $a=[int]$start[0].Groups[1].Value;$n=[int]$count[0].Groups[1].Value
    if($a -lt 1 -or $n -lt 1 -or ($a+$n-1) -gt 65535){throw 'DYNAMIC_RANGE_SHAPE'}
    $phase='NETSH_EXCLUDED'
    $excluded=(& $netsh interface ipv4 show excludedportrange protocol=tcp 2>&1|Out-String)
    if($LASTEXITCODE -or $excluded -notmatch '(?i)Start Port\s+End Port' -or $excluded -notmatch '(?i)(?:port exclusion ranges|excluded port ranges)'){throw 'NETSH_EXCLUDED_FORMAT'}
    $pairs=@()
    foreach($line in ($excluded -split "\r?\n")){
        if($line -match '^\s*(\d+)\s+(\d+)\s*(\*)?\s*$'){
            $x=[int]$Matches[1];$y=[int]$Matches[2]
            if($x -lt 1 -or $x -gt $y -or $y -gt 65535){throw 'EXCLUDED_RANGE_SHAPE'}
            $pairs+=@([ordered]@{start=$x;end=$y})
        } elseif($line -match '^\s*\d'){throw 'EXCLUDED_RANGE_UNPARSED_ROW'}
    }
    $r.netshObserved=$true;$r.dynamic=[ordered]@{start=$a;end=($a+$n-1)};$r.excluded=$pairs
    if(($port -ge $a -and $port -le ($a+$n-1)) -or @($pairs|Where-Object {$port -ge $_.start -and $port -le $_.end}).Count){throw 'OBSERVED_PORT_EXCLUDED'}
    $phase='DECLARED_PORT_OCCUPANCY'
    $active=@(Get-NetTCPConnection -ErrorAction Stop|Where-Object {$_.LocalPort -eq $port})
    if($active.Count){throw 'DECLARED_PORT_OCCUPIED'}
    # Owned loopback exclusive bind; no bind(0), no fallback and no external traffic.
    $phase='OWNED_LOOPBACK_BIND'
    $listener=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$port)
    try{$listener.Server.ExclusiveAddressUse=$true;$listener.Start();$r.actualBindObserved=($listener.LocalEndpoint.Port -eq $port)}finally{$listener.Stop()}
    if(!$r.actualBindObserved){throw 'ACTUAL_BIND_NOT_OBSERVED'}
    # Owner-approved exact one SDK GET for this fresh Run; no reuse from intake.
    $phase='EXPLICIT_PINNED_GET'
    if($AllowPinnedGet -cne 'true'){$r.status='HOLD_EXPLICIT_PINNED_GET_REQUIRED';throw 'PINNED_GET_FLAG_REQUIRED'}
    $phase='OWNED_WINDOWS_SCRATCH'
    $base=Join-Path $env:ProgramData $name
    if($base -cnotmatch '^[A-Za-z]:\\[A-Za-z0-9_\\-]+$' -or (Test-Path -LiteralPath $base) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) -or (Get-NetFirewallRule -Group $group -ErrorAction SilentlyContinue)){throw 'FRESH_OWNED_SCRATCH'}
    New-Item -ItemType Directory -Path $base|Out-Null;$owned=$true
    & icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null
    if($LASTEXITCODE){throw 'OWNED_BASE_ACL'}
    $work=Join-Path $base 'work';New-Item -ItemType Directory -Path $work|Out-Null
    & icacls.exe $work /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null
    if($LASTEXITCODE){throw 'OWNED_WORK_ACL'}
    $phase='EXACT_SAME_RUN_SDK_STAGE'
    $sdkResult=@(& $python -I -B "$PSScriptRoot/pgport-sdk-stage.py" --base $base --pg-major 16 --allow-pinned-get $AllowPinnedGet)
    $sdkExit=$LASTEXITCODE
    if($sdkResult.Count -ne 1){throw 'LOCAL_SDK_IDENTITY'}
    $sdkReceipt=$sdkResult[0]|ConvertFrom-Json -AsHashtable
    if($sdkExit){
        # The stage tool returns a bounded error receipt, never raw archive or
        # exception text. Keep its exact phase/code when the stage itself fails.
        if($sdkReceipt.status -ceq 'HOLD_SAME_RUN_SDK_STAGE' -and
           [string]$sdkReceipt.phase -cmatch '^[A-Z0-9_]{1,100}$' -and
           [string]$sdkReceipt.reason -cmatch '^[A-Za-z0-9_]{1,100}$' -and
           [string]$sdkReceipt.exceptionType -cmatch '^[A-Za-z0-9_]{1,100}$'){
            $r.sdkStageFailure=[ordered]@{phase=$sdkReceipt.phase;reason=$sdkReceipt.reason;exceptionType=$sdkReceipt.exceptionType;exitCode=$sdkExit}
        }
        throw 'LOCAL_SDK_IDENTITY'
    }
    if($sdkReceipt.status -cne 'EXACT_LOCAL_SDK_STAGED' -or $sdkReceipt.originalDeleted -ne $true){throw 'SDK_ORIGINAL_CLEANUP'}
    $r.sdkSha256=$sdkReceipt.sdkSha256;$r.sdkOriginalDeleted=$true
    $phase='PROGRAM_FIREWALL'
    # Use the prior successful diagnostic's exact Python LocalService task
    # bootstrap and token witness. The older PS worker is historical, not run.
    Copy-Item -LiteralPath "$PSScriptRoot/pgport-worker.py" -Destination $base
    Copy-Item -LiteralPath "$PSScriptRoot/pgport-listener-attest.ps1" -Destination $base
    Copy-Item -LiteralPath "$PSScriptRoot/reviewed/pgport-token-attest.ps1" -Destination "$base/attest.ps1"
    Copy-Item -LiteralPath "$PSScriptRoot/reviewed/pgport-token.cs" -Destination "$base/token.cs"
    $profiles=@(Get-NetFirewallProfile -PolicyStore ActiveStore -ErrorAction Stop)
    if(!$profiles.Count -or @($profiles|Where-Object {$_.Enabled -ne 'True'}).Count){throw 'ACTIVE_FIREWALL_REQUIRED'}
    $program=@('postgres.exe','pg_ctl.exe','initdb.exe','psql.exe'|ForEach-Object {Join-Path $base "pgsql/bin/$_"})
    $remote=@{IPv4=@('0.0.0.0/2','64.0.0.0/3','96.0.0.0/4','112.0.0.0/5','120.0.0.0/6','124.0.0.0/7','126.0.0.0/8','128.0.0.0/1');IPv6=@('::/1','8000::/1')}
    $proof=0
    for($i=0;$i -lt $program.Count;$i++){
        foreach($family in @('IPv4','IPv6')){
            $rn="$name-$i-$family";$rules=$true
            New-NetFirewallRule -Name $rn -DisplayName $rn -Group $group -Profile Any -PolicyStore PersistentStore -Direction Outbound -Action Block -Enabled True -Program $program[$i] -RemoteAddress $remote[$family]|Out-Null
            $rr=@(Get-NetFirewallRule -Name $rn -PolicyStore ActiveStore -ErrorAction Stop)
            if($rr.Count -ne 1 -or $rr[0].Action -ne 'Block' -or $rr[0].Direction -ne 'Outbound' -or $rr[0].Enabled -ne 'True'){throw 'EGRESS_ACTIVE_RULE'}
            $af=@($rr[0]|Get-NetFirewallApplicationFilter);$rf=@($rr[0]|Get-NetFirewallAddressFilter)
            $prof=[string]$rr[0].Profile
            if($af.Count -ne 1 -or $af[0].Program -ine $program[$i] -or $rf.Count -ne 1 -or
               !($prof -ceq 'Any' -or (($prof.Split(',')|ForEach-Object {$_.Trim()}|Sort-Object) -join ',') -ceq 'Domain,Private,Public')){throw 'EGRESS_FILTER'}
            $rj=ConvertTo-Json -InputObject @($rf[0].RemoteAddress|ForEach-Object {[string]$_}) -Compress
            $verify=@($rj|& $python -I -B "$PSScriptRoot/reviewed/verify-egress.py" --family $family)
            if($LASTEXITCODE -ne 0 -or $verify.Count -ne 1 -or $verify[0] -cne 'ADDRESS_SET_MATCH'){throw 'EGRESS_COVERAGE'}
            $proof++
        }
    }
    if($proof -ne 8){throw 'EGRESS_INCOMPLETE'}
    $phase='OWNED_LOCALSERVICE_PG'
    $pwsh=(Get-Command pwsh.exe -CommandType Application|Select-Object -First 1).Source
    [IO.File]::WriteAllText("$base/pwsh.txt",$pwsh,[Text.UTF8Encoding]::new($false))
    $action=New-ScheduledTaskAction -Execute $python -Argument ('-I -B "'+$base+'\pgport-worker.py" --port '+$port) -WorkingDirectory $base
    $low=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
    # Worker tool timeouts (including normal stop) fit inside six minutes;
    # do not cut off its finally with the former three-minute task budget.
    Register-ScheduledTask -TaskName $name -Action $action -Principal $low -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 6) -MultipleInstances IgnoreNew)|Out-Null
    $registered=$true
    $priorRun=(Get-ScheduledTaskInfo -TaskName $name -ErrorAction Stop).LastRunTime
    Start-ScheduledTask -TaskName $name
    $timer=[Diagnostics.Stopwatch]::StartNew()
    do{
        Start-Sleep -Seconds 1;$state=(Get-ScheduledTask -TaskName $name).State
        if($state -notin @('Running','Queued') -and (Test-Path -LiteralPath "$work/worker-receipt.json")){break}
        if($state -notin @('Running','Queued') -and (Test-Path -LiteralPath "$work/worker-entered.json") -and
           $timer.Elapsed.TotalSeconds -ge 5){break}
    }while($timer.Elapsed.TotalSeconds -lt 375)
    $ti=Get-ScheduledTaskInfo -TaskName $name -ErrorAction Stop
    $entered=Test-Path -LiteralPath "$work/worker-entered.json" -PathType Leaf
    $hasReceipt=Test-Path -LiteralPath "$work/worker-receipt.json" -PathType Leaf
    $lastPhase=$null
    if(Test-Path -LiteralPath "$work/worker-progress.json" -PathType Leaf){
        try{
            $wp=Get-Content -Raw -LiteralPath "$work/worker-progress.json"|ConvertFrom-Json -AsHashtable
            if([string]$wp.phase -cmatch '^[A-Z0-9_]{1,100}$'){$lastPhase=[string]$wp.phase}
        }catch{}
    }
    $r.workerTask=[ordered]@{state=[string]$state;lastTaskResult=[long]$ti.LastTaskResult;lastRunChanged=($ti.LastRunTime -gt $priorRun);
       entered=$entered;receiptPresent=$hasReceipt;lastPhase=$lastPhase;waitSeconds=[int]$timer.Elapsed.TotalSeconds}
    if($state -in @('Running','Queued') -or !$hasReceipt){throw 'WORKER_RECEIPT_REQUIRED'}
    $wr=Get-Content -Raw -LiteralPath "$work/worker-receipt.json"|ConvertFrom-Json -AsHashtable
    $r.workerFailure=$wr.failure;$r.workerStopFailure=$wr.stopFailure
    $r.actualPgStarted=($wr.actualPgStarted -eq $true);$r.actualPgStopped=($wr.actualPgStopped -eq $true)
    $r.ownedLoopbackObserved=($wr.ownedLoopbackObserved -eq $true)
    if(!$entered -or $ti.LastTaskResult -ne 0 -or $wr.status -cne 'PG_OWNED_LOOPBACK_OBSERVED' -or !$wr.localService -or !$wr.nonElevated -or $wr.port -ne $port -or !$r.actualPgStarted -or !$r.actualPgStopped -or !$r.ownedLoopbackObserved){throw 'PG_PROBE_INCOMPLETE'}
    $r.status='PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL'
}catch{
    # PowerShell ErrorRecord can contain paths or command arguments. Retain
    # only type, bounded identifier and line number, never raw error text.
    $type=$_.Exception.GetType().Name
    $id=[string]$_.FullyQualifiedErrorId
    if($id -cnotmatch '^[A-Za-z0-9_.,:-]{1,160}$'){$id='UNCLASSIFIED'}
    $msg=[string]$_.Exception.Message
    $reason=if($msg -cmatch '^[A-Z0-9_]{1,100}$'){$msg}else{$type}
    $line=[int]$_.InvocationInfo.ScriptLineNumber
    Write-Host "HOLD_NOT_RUN: PGPORT $phase $reason line=$line"
    if($null -ne $r){
        if($r.status -cne 'HOLD_EXPLICIT_PINNED_GET_REQUIRED'){$r.status='HOLD_NOT_RUN'}
        $r.failure=[ordered]@{phase=$phase;reason=$reason;exceptionType=$type;errorId=$id;line=$line}
    }
}
finally{
    try{
        if($registered){
            if((Get-ScheduledTask -TaskName $name).State -in @('Running','Queued')){Stop-ScheduledTask -TaskName $name;Start-Sleep -Seconds 2}
            if((Get-ScheduledTask -TaskName $name).State -notin @('Running','Queued')){Unregister-ScheduledTask -TaskName $name -Confirm:$false;$registered=$false}
        }
        # An incomplete worker can also leave an owned initdb/pg_ctl/psql.
        # Count only the exact SDK programs in this Run's own scratch.
        $ownedBins=@(if($owned){'postgres.exe','pg_ctl.exe','initdb.exe','psql.exe'|ForEach-Object {Join-Path $base "pgsql\bin\$_"}})
        $remnant=@(if($owned){Get-CimInstance Win32_Process -Filter "Name='postgres.exe' OR Name='pg_ctl.exe' OR Name='initdb.exe' OR Name='psql.exe'"|Where-Object {$ownedBins -contains $_.ExecutablePath}})
        $live=$registered -or $remnant.Count -gt 0
        if(!$live){
            if($rules){Get-NetFirewallRule -Group $group -ErrorAction SilentlyContinue|Remove-NetFirewallRule -ErrorAction Stop;$rules=@(Get-NetFirewallRule -Group $group -ErrorAction SilentlyContinue).Count -gt 0}
            if($owned -and !(Test-Path -LiteralPath "$base/work/db/postmaster.pid")){Remove-Item -LiteralPath $base -Recurse -Force}
        }
        $baseExists=($owned -and (Test-Path -LiteralPath $base))
        $pidfileExists=($owned -and (Test-Path -LiteralPath "$base/work/db/postmaster.pid"))
        if($null -ne $r){$r.cleanupDetails=[ordered]@{taskStillRegistered=$registered;ownedSdkProcesses=$remnant.Count;ownedRulesRemain=$rules;ownedBaseExists=$baseExists;pidfileExists=$pidfileExists}}
        $removed=(!$live -and !$rules -and !$baseExists)
    }catch{
        $removed=$false
        Write-Host "HOLD_NOT_RUN: PGPORT OWNED_CLEANUP $($_.Exception.GetType().Name)"
    }
    if($null -ne $r){
        $r.phase=$phase
        $r.cleanupSafe=$removed
        if(!$removed){$r.status='HOLD_CLEANUP_INCOMPLETE'}
        if($outOwned){
            try {
                [IO.File]::WriteAllText((Join-Path $out 'readback.json'),($r|ConvertTo-Json -Depth 9),[Text.UTF8Encoding]::new($false))
            } catch {
                $r.status='HOLD_RECEIPT_WRITE_INCOMPLETE'
                Write-Host "HOLD_NOT_RUN: PGPORT RECEIPT_WRITE $($_.Exception.GetType().Name)"
            }
        }
    }
}
if($null -eq $r -or $r.status -cne 'PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL'){exit 2}
exit 0
