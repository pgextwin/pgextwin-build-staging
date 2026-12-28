[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PgRoot,[Parameter(Mandatory=$true)][string]$DistDir)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$bindir=Join-Path $PgRoot 'bin'
$work=Join-Path $env:RUNNER_TEMP 'pgauditlogtofile-lock-measure'
if(Test-Path $work){Remove-Item $work -Recurse -Force}
[void][IO.Directory]::CreateDirectory($work)
$dataDir=Join-Path $work 'data'; $logFile=Join-Path $work 'postgres.log'; $port=55445
& (Join-Path $bindir 'initdb.exe') -D $dataDir -U postgres --auth=trust -E UTF8 --no-instructions
if($LASTEXITCODE -ne 0){throw 'initdb failed'}
$report=@()
$opts="-p $port -c listen_addresses=127.0.0.1 -c shared_preload_libraries=pgauditlogtofile -c pgaudit.log_directory=auditlog -c pgaudit.log_filename=audit-measure.log -c pgaudit.log_compression=off"
try{
  & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -l $logFile -o $opts -w start
  if($LASTEXITCODE -ne 0){throw 'pg_ctl start failed'}
  $raise="DO `$`$ BEGIN RAISE LOG 'AUDIT: SESSION,1,1,READ,SELECT,,,SELECT 1,<not logged>'; END `$`$;"
  & (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -At -c $raise | Write-Host
  if($LASTEXITCODE -ne 0){throw 'raise audit failed'}
  Start-Sleep -Seconds 3
  $auditFile=Join-Path $dataDir 'auditlog\audit-measure.log'
  if(-not (Test-Path $auditFile)){throw "audit file not created: $auditFile"}
  $acl=Get-Acl -LiteralPath $auditFile
  $report += "audit_file=$auditFile"
  $report += "owner=$($acl.Owner)"
  $report += "current_user=$env:USERNAME"
  foreach($ace in $acl.Access){$report += "ace=$($ace.IdentityReference) $($ace.FileSystemRights) $($ace.AccessControlType) inherited=$($ace.IsInherited)"}
  # External open for read (shared) while server holds the file
  try{$fs=[IO.File]::Open($auditFile,'Open','Read','ReadWrite'); $buf=New-Object byte[] 64; $n=$fs.Read($buf,0,64); $fs.Close(); $report += "external_read_shared=true bytes_read=$n"}catch{$report += "external_read_shared=false error=$($_.Exception.Message)"}
  # External open for write / rename / delete attempts (record behaviour, do not require success)
  try{$fs=[IO.File]::Open($auditFile,'Open','Write','None'); $fs.Close(); $report += 'external_write_exclusive=true'}catch{$report += "external_write_exclusive=false error=$($_.Exception.Message)"}
  try{Rename-Item -LiteralPath $auditFile -NewName 'audit-measure-renamed.log' -ErrorAction Stop; $report += 'external_rename=true'; Rename-Item -LiteralPath (Join-Path $dataDir 'auditlog\audit-measure-renamed.log') -NewName 'audit-measure.log'}catch{$report += "external_rename=false error=$($_.Exception.Message)"}
  try{Remove-Item -LiteralPath $auditFile -Force -ErrorAction Stop; $report += 'external_delete=true'}catch{$report += "external_delete=false error=$($_.Exception.Message)"}
  # Server still writes after lock probes
  & (Join-Path $bindir 'psql.exe') -h 127.0.0.1 -p $port -U postgres -d postgres -v ON_ERROR_STOP=1 -At -c $raise | Write-Host
  if($LASTEXITCODE -ne 0){throw 'second raise audit failed'}
  Start-Sleep -Seconds 3
  $report += 'server_write_after_probes=true'
} finally {
  & (Join-Path $bindir 'pg_ctl.exe') -D $dataDir -m fast -w stop | Out-Null
  if(Test-Path $logFile){Get-Content $logFile -Tail 20 | Write-Host}
}
# After stop: rotation/close behaviour - file readable and complete
$auditFile=Join-Path $dataDir 'auditlog\audit-measure.log'
if(Test-Path $auditFile){
  $content=Get-Content -LiteralPath $auditFile -Raw
  $report += "after_stop_readable=true"
  $report += "after_stop_has_audit=$($content -match 'AUDIT')"
  $report += "after_stop_bytes=$((Get-Item $auditFile).Length)"
} else { $report += 'after_stop_readable=false' }
$report += 'pgaudit_real_combination=not_run_pgaudit_not_bundled'
$text=$report -join "`n"
Write-Host $text
[IO.File]::WriteAllText((Join-Path $DistDir 'lock-measure.txt'),$text+"`n",[Text.UTF8Encoding]::new($false))
