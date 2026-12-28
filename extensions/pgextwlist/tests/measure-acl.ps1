[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PgRoot,[Parameter(Mandatory=$true)][string]$DistDir)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$bindir=Join-Path $PgRoot 'bin'
$pkglibdir=(& (Join-Path $bindir 'pg_config.exe') --pkglibdir).Trim()
$work=Join-Path $env:RUNNER_TEMP 'pgextwlist-acl-measure'
if(Test-Path $work){Remove-Item $work -Recurse -Force}
[void][IO.Directory]::CreateDirectory($work)
$dataDir=Join-Path $work 'data'; $logFile=Join-Path $work 'postgres.log'; $port=55444
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
if($LASTEXITCODE -ne 0){throw 'initdb failed'}
$dll=Join-Path $pkglibdir 'plugins\pgextwlist.dll'
if(-not (Test-Path $dll)){throw "installed dll not found: $dll"}
$conf=Join-Path $dataDir 'postgresql.conf'
# Restrictive ACL: Administrators+SYSTEM full, Users read/execute only, no inheritance
foreach($target in @($dll,$conf)){
  & icacls.exe $target /inheritance:r /grant:r 'BUILTIN\Administrators:(F)' 'NT AUTHORITY\SYSTEM:(F)' 'BUILTIN\Users:(RX)' | Write-Host
  if($LASTEXITCODE -ne 0){throw "icacls set failed: $target"}
}
$report=@()
foreach($target in @($dll,$conf)){
  $acl=Get-Acl -LiteralPath $target
  $report += "target=$target"
  $report += "owner=$($acl.Owner)"
  foreach($ace in $acl.Access){$report += "ace=$($ace.IdentityReference) $($ace.FileSystemRights) $($ace.AccessControlType) inherited=$($ace.IsInherited)"}
  $usersAce=@($acl.Access | Where-Object {$_.IdentityReference -match 'Users'})
  if($usersAce.Count -eq 0){throw "Users ACE missing: $target"}
  foreach($ace in $usersAce){
    if($ace.FileSystemRights -match 'Write|Modify|FullControl'){throw "Users can write: $target $($ace.FileSystemRights)"}
  }
}
$report += 'users_write=false'
$report += 'users_read_execute=true'
# General-user write attempt must be denied
$user='pgextmeasure'
$pw=ConvertTo-SecureString 'Measure!2026xYz' -AsPlainText -Force
if(-not (Get-LocalUser -Name $user -ErrorAction SilentlyContinue)){New-LocalUser -Name $user -Password $pw -AccountNeverExpires | Out-Null}
$cred=New-Object PSCredential("$env:COMPUTERNAME\$user",$pw)
foreach($target in @($dll,$conf)){
  $probe=Join-Path $work 'write-probe.ps1'
  [IO.File]::WriteAllText($probe,"try{[IO.File]::AppendAllText('$target','x');exit 0}catch{exit 3}")
  $p=Start-Process pwsh -ArgumentList '-NoProfile','-File',$probe -Credential $cred -Wait -PassThru -WindowStyle Hidden
  $report += "general_user_write_exit_$([IO.Path]::GetFileName($target))=$($p.ExitCode)"
  if($p.ExitCode -eq 0){throw "general user could write: $target"}
}
$report += 'general_user_write_denied=true'
# PostgreSQL (service account equivalent: current runner) still starts and whitelist works
try{
  & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o "-p $port -c listen_addresses=127.0.0.1 -c session_preload_libraries=pgextwlist -c extwlist.extensions=hstore" -w start
  if($LASTEXITCODE -ne 0){throw 'pg_ctl start failed'}
  $out=@(& (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -At -c "CREATE EXTENSION hstore; SELECT 'whitelist_ok=' || (''::hstore IS NOT NULL);")
  $out | Write-Host
  if(($out -join "`n") -notmatch 'whitelist_ok=true'){throw 'whitelist check failed'}
  $report += 'postgres_start_with_restrictive_acl=true'
  $report += 'whitelist_ok=true'
} finally {
  & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop | Out-Null
}
$text=$report -join "`n"
Write-Host $text
[IO.File]::WriteAllText((Join-Path $DistDir 'acl-measure.txt'),$text+"`n",[Text.UTF8Encoding]::new($false))
