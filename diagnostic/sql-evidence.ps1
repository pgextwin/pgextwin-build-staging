# Only positive allowlisted metadata is permitted in public QA logs/artifacts.
$script:KcachePhases=@('ENTRY','INITDB','PG_START','PG_READY','SQL','STOP','DONE')
$script:KcacheCheckpoints=@('IDENTITY','CREATE_PGSS','CREATE_KCACHE','VERSIONS','RESET','CPU_PROBE','METRICS')
$script:KcacheCategories=@('no_error_text','text_redacted','cpu_only_contract','identity_contract','extension_contract','sql_syntax','undefined_function','undefined_column','undefined_relation','extension_unsupported','file_access','load_library','permission_denied','connection_error')
function Get-KcacheFixedText($category){
 if($category -cnotin $script:KcacheCategories){return '[redacted: unknown SQL error]'}
 switch -CaseSensitive($category) {
 'no_error_text' {return '[no SQL error line available]'}
 'text_redacted' {return '[SQL error text withheld; use SQLSTATE and checkpoint]'}
 'cpu_only_contract' {return 'Expected CPU-only behavior was not observed'}
 'identity_contract' {return 'Wrong loopback PostgreSQL or stock preload configuration'}
 'extension_contract' {return 'Original extension/dependency is not loaded'}
 'sql_syntax' {return 'syntax error [details redacted]'}
 'undefined_function' {return 'function [name/signature redacted] does not exist'}
 'undefined_column' {return 'column [identifier redacted] does not exist'}
 'undefined_relation' {return 'relation [identifier redacted] does not exist'}
 'extension_unsupported' {return 'extension [name redacted] is not available'}
 'file_access' {return 'could not access file [path redacted]'}
 'load_library' {return 'could not load library [path/checks redacted]'}
 'permission_denied' {return 'permission denied [details redacted]'}
 'connection_error' {return 'connection failed [endpoint and details redacted]'}
 }
}
function Convert-KcachePsqlEvidence([string]$Out,[string]$Err,[int]$ExitCode,[int]$Major,[ValidateSet('BASELINE','KCACHE')][string]$Scope) {
 if($Major -notin @(15,19)){throw 'Unexpected major for SQL diagnostics'}
 $stdout=@($Out -split '\r?\n')
 $stderr=@($Err -split '\r?\n')
 $checkpoint=$null;$line=$null;$state=$null;$category='no_error_text';$metric=$null
 $progress=@($stdout | Where-Object {$_ -cmatch '^KCACHE_SQL_STAGE (IDENTITY|CREATE_PGSS|CREATE_KCACHE|VERSIONS|RESET|CPU_PROBE|METRICS)$'})
 $st=@(if($Scope -ceq 'BASELINE'){'BASELINE_SQL'}else{$progress | Foreach-Object {$_.Substring(17)}})
 if($st.Count -gt 0){$checkpoint=$st[-1]}
 foreach($m in $stderr){
  if($m -cmatch '^(?:psql:[^\r\n]{0,512}?:([1-9][0-9]{0,3}):\s+)?(?:ERROR|FATAL|PANIC):\s+(?:([A-Z0-9]{5}):\s+)?([^\r\n]{1,1024})$'){
   if($Matches[1]){$line=[int]$Matches[1]}
   if($Matches[2]){$state=$Matches[2]}
   $msg=$Matches[3];$category='text_redacted'
   switch -CaseSensitive -Regex($msg){
    '^Expected CPU-only behavior was not observed: \(([0-9]{1,8}),([tf]?),([tf]?),([tf]?)\)$' {
     $category='cpu_only_contract';$metric=[ordered]@{rows=[int]$Matches[1];cpuPositive=$Matches[2];cpuNonnegative=$Matches[3];ioNull=$Matches[4]};break
    }
    '^Wrong loopback PostgreSQL or stock preload configuration$' {$category='identity_contract';break}
    '^Original extension/dependency is not loaded$' {$category='extension_contract';break}
    '^syntax error at or near ' {$category='sql_syntax';break}
    '^function .{1,360} does not exist$' {$category='undefined_function';break}
    '^column .{1,360} does not exist$' {$category='undefined_column';break}
    '^relation .{1,360} does not exist$' {$category='undefined_relation';break}
    '^extension .{1,360} is not available$' {$category='extension_unsupported';break}
    '^could not access file ' {$category='file_access';break}
    '^could not load library ' {$category='load_library';break}
    '^permission denied' {$category='permission_denied';break}
   }
   if($state -ceq '42601' -and $category -ceq 'text_redacted'){$category='sql_syntax'}
   break
  }
  if($m -cmatch '^psql: error: connection (?:to server|failed)'){$category='connection_error';break}
 }
 $exactMarker="PGEXTWIN_KCACHE_NATIVE_CPU_ONLY_PASS cpu_positive=true io_not_measured=true pg=$Major"
 $markers=@(if($Scope -ceq 'BASELINE'){$stdout | Where-Object {$_ -ceq 'KCACHE_BASELINE_SQL_PASS'}}else{$stderr | Where-Object {$_ -cmatch ([regex]::Escape($exactMarker)+'\s*$')}})
 $pass=$ExitCode -eq 0 -and $markers.Count -eq 1 -and $category -ceq 'no_error_text'
 $reason=if($pass){'passed'}elseif($ExitCode -ne 0){'psql_nonzero'}else{'success_marker_missing_or_duplicate'}
 return [ordered]@{eligible=$pass;reason=$reason;nativeExit=$ExitCode;checkpoint=$checkpoint;line=$line;sqlstate=$state;category=$category;message=(Get-KcacheFixedText $category);metric=$metric}
}
function Read-KcacheBoundedJson([string]$p){
 if(-not (Test-Path -LiteralPath $p -PathType Leaf)){return $null}
 $f=Get-Item -LiteralPath $p
 if($f.Length -gt 4096 -or ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)){return $null}
 try { return (Get-Content -LiteralPath $p -Raw | ConvertFrom-Json -AsHashtable -Depth 8) }
 catch {return $null}
}
function Get-KcacheField($v,[string]$k){ if($v -is [System.Collections.IDictionary] -and $v.Contains($k)){ $v[$k] } }
function Get-KcacheEnum($v,[string[]]$allow,$fallback=$null){if($v -is [string] -and $v -cin $allow){$v}else{$fallback}}
function Get-KcacheInt($v,[long]$lo,[long]$hi) {
 if(($v -is [int] -or $v -is [long] -or $v -is [uint32] -or $v -is [uint64]) -and $v -ge $lo -and $v -le $hi){[long]$v}
}
function Get-KcacheBool($v){if($v -is [bool]){$v}}
function Select-KcachePublicScope($sql,$err,$stop,[ValidateSet('BASELINE','KCACHE')][string]$Scope,[string]$Phase,$TaskCode,$TaskState) {
 $failPhase=Get-KcacheEnum (Get-KcacheField $err 'phase') $script:KcachePhases
 $knownErrors=@('RuntimeException','MethodInvocationException','ItemNotFoundException','IOException','UnauthorizedAccessException','InvalidOperationException','Win32Exception','ArgumentException','PSInvalidOperationException')
 $reason=Get-KcacheEnum (Get-KcacheField $err 'reason') @('phase_check','native_deadline','native_output_limit','native_transport','sql_nonzero','sql_marker','sql_other')
 $sqlstate=Get-KcacheField $sql 'sqlstate'
 if($sqlstate -isnot [string] -or $sqlstate -cnotmatch '^[A-Z0-9]{5}$'){$sqlstate=$null}
 $category=Get-KcacheEnum (Get-KcacheField $sql 'category') $script:KcacheCategories 'no_error_text'
 $metric=Get-KcacheField $sql 'metric'
 $safeMetric=$null
 if($category -ceq 'cpu_only_contract' -and $null -ne $metric){
  $safeMetric=[ordered]@{rows=(Get-KcacheInt (Get-KcacheField $metric 'rows') 0 99999999);cpuPositive=(Get-KcacheEnum (Get-KcacheField $metric 'cpuPositive') @('t','f',''));cpuNonnegative=(Get-KcacheEnum (Get-KcacheField $metric 'cpuNonnegative') @('t','f',''));ioNull=(Get-KcacheEnum (Get-KcacheField $metric 'ioNull') @('t','f',''))}
 }
 $public=[ordered]@{
   scope=$Scope;phase=(Get-KcacheEnum $Phase $script:KcachePhases 'ENTRY');taskCode=(Get-KcacheInt $TaskCode 0 4294967295);taskState=(Get-KcacheEnum $TaskState @('Ready','Running','Queued','Disabled','Unknown') 'Unknown')
   failure=$(if($null -ne $err){[ordered]@{phase=$failPhase;exception=(Get-KcacheEnum (Get-KcacheField $err 'exception') $knownErrors 'OtherException');reason=$reason}}else{$null})
   sql=$(if($null -ne $sql){[ordered]@{
      eligible=(Get-KcacheBool (Get-KcacheField $sql 'eligible'));reason=(Get-KcacheEnum (Get-KcacheField $sql 'reason') @('passed','psql_nonzero','success_marker_missing_or_duplicate','native_failure'))
      nativeExit=(Get-KcacheInt (Get-KcacheField $sql 'nativeExit') 0 65535);checkpoint=(Get-KcacheEnum (Get-KcacheField $sql 'checkpoint') (@('BASELINE_SQL')+$script:KcacheCheckpoints))
      line=(Get-KcacheInt (Get-KcacheField $sql 'line') 1 9999);sqlstate=$sqlstate;category=$category;message=(Get-KcacheFixedText $category);metric=$safeMetric
   }}else{$null})
   stop=$(if($null -ne $stop){[ordered]@{
      attempted=(Get-KcacheBool (Get-KcacheField $stop 'attempted'));identityMatched=(Get-KcacheBool (Get-KcacheField $stop 'identityMatched'));pgCtlExit=(Get-KcacheInt (Get-KcacheField $stop 'pgCtlExit') 0 65535)
      postgresExited=(Get-KcacheBool (Get-KcacheField $stop 'postgresExited'));postgresExit=(Get-KcacheInt (Get-KcacheField $stop 'postgresExit') 0 65535)
      pidFileRemains=(Get-KcacheBool (Get-KcacheField $stop 'pidFileRemains'));verified=(Get-KcacheBool (Get-KcacheField $stop 'verified'))
   }}else{$null})
 }
 return $public
}
function Make-KcachePublicScope([string]$Work,[ValidateSet('BASELINE','KCACHE')][string]$Scope,[string]$Phase,$TaskCode,$TaskState) {
 $sql=Read-KcacheBoundedJson "$Work\sql-result.json"
 $err=Read-KcacheBoundedJson "$Work\failure.json"
 $stop=Read-KcacheBoundedJson "$Work\stop-result.json"
 return (Select-KcachePublicScope $sql $err $stop $Scope $Phase $TaskCode $TaskState)
}
