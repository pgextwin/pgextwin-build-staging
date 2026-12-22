# The runner schedules this single task as LocalService; never an elevated database process.
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3.0
$base=$PSScriptRoot
$work=Join-Path $base 'work'
. "$base\bounded-native.ps1"
$allowed=@('ENTER','NON_ELEVATED','R_RUNTIME','PG_VERSION','INITDB','PG_START','PG_READY','PG_IDENTITY','SQL','STOP','DONE')
$script:seq=0
$phase='ENTER'
function Mark-Phase([string]$Name){
 if($Name -cnotin $allowed){throw 'Unknown phase'}
 $script:seq++
 $dst=Join-Path $work ('phase-{0:D2}-{1}.json' -f $script:seq,$Name)
 Write-AtomicJson $dst ([ordered]@{phase=$Name;utc=[DateTime]::UtcNow.ToString('o')})
}
function Assert-LowToken([Diagnostics.Process]$Process){
 [PlrSmokeReadOnlyToken]::Require($Process.Handle)
}
$server=$null;$stopped=$false;$sqlPass=$false;$cleanupFailed=$false
$stageHash=$null;$primaryFailed=$false;$primaryPhase=$null
$data=Join-Path $work 'data'
$pidPath=Join-Path $data 'postmaster.pid'
$pwFile=Join-Path $work 'initpw.txt'
$pgBin=Join-Path $base 'pgsql\bin'
$rHome=Join-Path $base 'R';$rBin=Join-Path $rHome 'bin\x64'
$ctl=Join-Path $pgBin 'pg_ctl.exe'
try {
 Mark-Phase $phase
 $phase='NON_ELEVATED';Mark-Phase $phase
 Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Security.Principal;
public static class PlrSmokeReadOnlyToken {
  [DllImport("advapi32.dll",SetLastError=true)]
  private static extern bool OpenProcessToken(IntPtr p,uint access,out IntPtr t);
  [DllImport("advapi32.dll",SetLastError=true)]
  private static extern bool GetTokenInformation(IntPtr t,int k,out int value,int length,out int used);
  [DllImport("kernel32.dll",SetLastError=true)]
  private static extern bool CloseHandle(IntPtr h);
  public static void Require(IntPtr p) {
    if(!OpenProcessToken(p,0x0008,out IntPtr t)) throw new InvalidOperationException("Could not verify test token.");
    try {
      if(!GetTokenInformation(t,20,out int elevated,4,out int length) || length!=4 || elevated!=0)
        throw new InvalidOperationException("Not a non-elevated token.");
      using(var who=new WindowsIdentity(t)){
        if(who.User==null || who.User.Value!="S-1-5-19" || who.IsSystem ||
           new WindowsPrincipal(who).IsInRole(WindowsBuiltInRole.Administrator))
          throw new InvalidOperationException("Incorrect LocalService token.");
        if(who.Groups==null) throw new InvalidOperationException("Unknown token groups.");
        foreach(var group in who.Groups)
          if(group.Value=="S-1-5-32-544") throw new InvalidOperationException("Administrators group present.");
      }
    } finally { CloseHandle(t); }
  }
}
'@
 Assert-LowToken ([Diagnostics.Process]::GetCurrentProcess())
 Set-Location -LiteralPath $work
 $env:TEMP=$work;$env:TMP=$work
 $env:R_HOME=$rHome;$env:R_ARCH='/x64'
 $env:R_PROFILE_USER=Join-Path $work 'absent-profile'
 $env:R_ENVIRON_USER=Join-Path $work 'absent-environ'
 $env:PGSERVICE=$null;$env:PGSERVICEFILE=$null;$env:PGOPTIONS=$null;$env:PGHOSTADDR=$null
 $env:PGSSLMODE='disable';$env:PGCONNECT_TIMEOUT='5'
 $env:PATH="$pgBin;$rBin;$env:SystemRoot\System32;$env:SystemRoot"
 $phase='R_RUNTIME';Mark-Phase $phase
 $rv=Invoke-LimitedNative "$rBin\Rscript.exe" @('--vanilla','-e',"stopifnot(as.character(getRversion())=='4.6.2',as.character(R.version[['svn rev']])=='90784',R.version[['arch']]=='x86_64',R.version[['crt']]=='ucrt');cat('R462_OK')") 20 $phase
 if($rv.out.Trim() -cne 'R462_OK'){throw 'R runtime marker differs'}
 $phase='PG_VERSION';Mark-Phase $phase
 $pg=Invoke-LimitedNative "$pgBin\pg_config.exe" @('--version') 10 $phase
 if($pg.out.Trim() -cne 'PostgreSQL 18.7'){throw 'Wrong unchanged PG version'}
 $phase='INITDB';Mark-Phase $phase
 $env:PGPASSWORD=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
 [IO.File]::WriteAllText($pwFile,$env:PGPASSWORD,[Text.Encoding]::ASCII)
 [void](Invoke-LimitedNative "$pgBin\initdb.exe" @('-D',$data,'-U','plr_review_admin','--auth=scram-sha-256',"--pwfile=$pwFile",'--encoding=UTF8','--no-locale') 65 $phase)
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
 Assert-LowToken $server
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
 $c=@('-X','-h','127.0.0.1','-p',"$port",'-U','plr_review_admin','-d','postgres','-w','-v','ON_ERROR_STOP=1')
 $observed=(Invoke-LimitedNative "$pgBin\psql.exe" ($c+@('-Atc','show data_directory')) 12 $phase).out.Trim()
 $pidLines=[IO.File]::ReadAllLines($pidPath)
 if($pidLines.Count -lt 2 -or [int]$pidLines[0] -ne $server.Id -or
    [IO.Path]::GetFullPath($observed).TrimEnd('\') -ine [IO.Path]::GetFullPath($data).TrimEnd('\') -or
    [IO.Path]::GetFullPath($pidLines[1]).TrimEnd('\') -ine [IO.Path]::GetFullPath($data).TrimEnd('\')){
  throw 'SQL is not attached to the disposable PostgreSQL process'
 }
 Assert-LowToken $server
 $phase='SQL';Mark-Phase $phase
 $r=Invoke-LimitedNative "$pgBin\psql.exe" ($c+@('-qAt','-f',"$base\smoke-stock-pg.sql")) 45 $phase
 $markers=@($r.out -split '\r?\n' | Where-Object { $_ -ceq 'PLR_STOCK_POSTGRES_R_RUNTIME_SMOKE_PASS' })
 if($markers.Count -ne 1){throw 'Expected exactly one PostgreSQL PL/R marker'}
 $stageHash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($r.out))).ToLowerInvariant()
 $sqlPass=$true
} catch {
 $primaryFailed=$true;$primaryPhase=$phase
 # Never expose raw process output or credentials in a public diagnostic.
 $reason=if($_.Exception.Message -match 'deadline'){ 'deadline' } elseif($_.Exception.Message -match 'exit=([0-9]+)'){ 'native_exit_'+$Matches[1] } else { 'phase_check' }
 Write-AtomicJson "$work\primary-failure.json" @{phase=$phase;exception=$_.Exception.GetType().Name;reason=$reason}
} finally {
 $env:PGPASSWORD=$null
 try {
  if(Test-Path -LiteralPath $pwFile){Remove-Item -LiteralPath $pwFile}
  $phase='STOP';Mark-Phase $phase
  if($null -ne $server){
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
if($primaryFailed -or $cleanupFailed -or -not $sqlPass -or -not $stopped){throw "PL/R child failed phase=$primaryPhase cleanupFailed=$cleanupFailed"}
Mark-Phase 'DONE'
Write-AtomicJson "$work\complete.json" ([ordered]@{schema='pgextwin.plr.standard-child/v2';sid='S-1-5-19';postgresSid='S-1-5-19';elevated=$false;postgresElevated=$false;pass=$true;stopped=$true;smokeHash=$stageHash})
