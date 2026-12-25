#Requires -Version 7.0
param([Parameter(Mandatory)][string]$Base,[Parameter(Mandatory)][int]$Port)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$work=Join-Path $Base 'work';$db=Join-Path $work 'db';$bin=Join-Path $Base 'pgsql/bin'
$r=[ordered]@{ status='HOLD_NOT_RUN'; localService=$false; nonElevated=$false; actualPgStarted=$false; actualPgStopped=$false; ownedLoopbackObserved=$false; port=$Port; formalBindingCount=0 }
$started=$false
try {
    $id=[Security.Principal.WindowsIdentity]::GetCurrent()
    $p=[Security.Principal.WindowsPrincipal]::new($id)
    $r.localService=($id.User.Value -ceq 'S-1-5-19')
    $r.nonElevated=(!$p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator))
    if(!$r.localService -or !$r.nonElevated -or $Port -lt 1024 -or $Port -ge 49152){throw 'OWNED_LOCAL_ONLY_REQUIRED'}
    if(Test-Path -LiteralPath $db){throw 'FRESH_DATABASE_REQUIRED'}
    & (Join-Path $bin 'initdb.exe') -D $db -U postgres --auth-host=trust --auth-local=trust --no-locale --encoding=UTF8 *> (Join-Path $work 'initdb.log')
    if($LASTEXITCODE -ne 0){throw 'INITDB'}
    Add-Content -LiteralPath (Join-Path $db 'postgresql.conf') -Encoding utf8 -Value @("port = $Port","listen_addresses = '127.0.0.1'","unix_socket_directories = ''","shared_buffers = '32MB'")
    & (Join-Path $bin 'pg_ctl.exe') -D $db -l (Join-Path $work 'postgres.log') -w -t 30 start *> (Join-Path $work 'start.log')
    if($LASTEXITCODE -ne 0){throw 'PG_START'}
    $started=$true;$r.actualPgStarted=$true
    $ownPid=[int](@(Get-Content -LiteralPath (Join-Path $db 'postmaster.pid') -TotalCount 1)[0])
    $ls=@(Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction Stop)
    if($ls.Count -ne 1 -or $ls[0].LocalAddress -cne '127.0.0.1' -or $ls[0].OwningProcess -ne $ownPid){throw 'PG_OWNED_LISTENER'}
    $instance=Get-Process -Id $ownPid -ErrorAction Stop
    if($instance.Path -ine (Join-Path $bin 'postgres.exe')){throw 'PG_OWNED_PROCESS'}
    $r.ownedLoopbackObserved=$true
    $value=@(& (Join-Path $bin 'psql.exe') -X -At --no-password -h 127.0.0.1 -p "$Port" -U postgres -d postgres -v ON_ERROR_STOP=1 -c "select current_setting('port') || '|' || inet_server_addr()::text")
    if($LASTEXITCODE -ne 0 -or $value.Count -ne 1 -or $value[0] -cne "$Port|127.0.0.1/32"){ 
        if($LASTEXITCODE -ne 0 -or $value.Count -ne 1 -or $value[0] -cne "$Port|127.0.0.1"){throw 'PG_LOOPBACK_QUERY'}
    }
    $r.status='PG_OWNED_LOOPBACK_OBSERVED'
} catch { $r.status='HOLD_PG_PROBE' }
finally {
    if($started -or (Test-Path -LiteralPath (Join-Path $db 'postmaster.pid'))){
        & (Join-Path $bin 'pg_ctl.exe') -D $db -w -t 30 -m fast stop *> (Join-Path $work 'stop.log')
        $r.actualPgStopped=($LASTEXITCODE -eq 0 -and !(Test-Path -LiteralPath (Join-Path $db 'postmaster.pid')))
    }
    if(!$r.actualPgStarted -or !$r.actualPgStopped -or !$r.ownedLoopbackObserved){$r.status='HOLD_PG_PROBE'}
    [IO.File]::WriteAllText((Join-Path $work 'worker-receipt.json'),($r|ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
}
if($r.status -cne 'PG_OWNED_LOOPBACK_OBSERVED'){exit 2}
