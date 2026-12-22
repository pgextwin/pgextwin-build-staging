$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$work=Join-Path $PSScriptRoot 'work'
function Write-KcacheIoWorkerMark([string]$mark){
    if($mark -cnotmatch '^(ENTER|WRONG_SID|CWD_DENIED|PROBE_MISSING|PROBE_LAUNCH_ERROR|PROBE_STARTED|PROBE_TIMEOUT|PROBE_EXIT_[-]?[0-9]+|PROBE_DONE)$'){throw 'WORKER_MARK_DENIED'}
    $p=Join-Path $work 'worker-stage.txt'
    [IO.File]::AppendAllText($p,($mark+"`n"),[Text.Encoding]::ASCII)
}
# Action entry is separately evidenced; no environment or account strings in the file.
Write-KcacheIoWorkerMark 'ENTER'
$id=[Security.Principal.WindowsIdentity]::GetCurrent()
try{if($id.User.Value -cne 'S-1-5-19'){Write-KcacheIoWorkerMark 'WRONG_SID';exit 23}}
finally{$id.Dispose()}
try{
    Set-Location -LiteralPath $work
    if(([IO.Path]::GetFullPath((Get-Location).Path)) -ine ([IO.Path]::GetFullPath($work))){throw 'cwd'}
}catch{Write-KcacheIoWorkerMark 'CWD_DENIED';exit 24}
$probe=Join-Path $PSScriptRoot 'kcache-winio-self.exe'
if(!(Test-Path -LiteralPath $probe -PathType Leaf)){Write-KcacheIoWorkerMark 'PROBE_MISSING';exit 25}
$si=[Diagnostics.ProcessStartInfo]::new()
$si.FileName=$probe;$si.WorkingDirectory=$work
$si.UseShellExecute=$false
$si.CreateNoWindow=$true
[void]$si.ArgumentList.Add('--self-fixtures')
$p=$null
try{
    $p=[Diagnostics.Process]::Start($si)
    if(!$p){throw 'start returned null'}
}catch{Write-KcacheIoWorkerMark 'PROBE_LAUNCH_ERROR';exit 26}
try{
    Write-KcacheIoWorkerMark 'PROBE_STARTED'
    if(!$p.WaitForExit(30000)){
        # Only the child created just above; no process-name-based termination.
        if(!$p.HasExited){$p.Kill()}
        [void]$p.WaitForExit(3500)
        Write-KcacheIoWorkerMark 'PROBE_TIMEOUT';exit 27
    }
    $code=$p.ExitCode
    if($code -ne 0){Write-KcacheIoWorkerMark "PROBE_EXIT_$code";exit 28}
    Write-KcacheIoWorkerMark 'PROBE_DONE'
}finally{$p.Dispose()}
