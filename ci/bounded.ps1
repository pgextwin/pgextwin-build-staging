# The only child processes controlled are those directly created below.
function Invoke-LimitedNative {
 param([string]$Exe,[string[]]$Argv,[int]$Limit,[string]$Phase,[switch]$AllowExit)
 $i=[Diagnostics.ProcessStartInfo]::new()
 $i.FileName=$Exe; $i.UseShellExecute=$false; $i.CreateNoWindow=$true
 $i.RedirectStandardOutput=$true; $i.RedirectStandardError=$true
 foreach($a in $Argv){[void]$i.ArgumentList.Add($a)}
 $p=[Diagnostics.Process]::new();$p.StartInfo=$i
 try {
  if(-not $p.Start()){throw "$Phase could not start"}
  $o=$p.StandardOutput.ReadToEndAsync();$e=$p.StandardError.ReadToEndAsync()
  if(-not $p.WaitForExit($Limit*1000)){
   $p.Kill(); [void]$p.WaitForExit(2000); throw "$Phase deadline ($Limit s)"
  }
  if(-not [Threading.Tasks.Task]::WaitAll([Threading.Tasks.Task[]]@($o,$e),2000)){throw "$Phase output drain deadline"}
  if($o.Result.Length+$e.Result.Length -gt 262144){throw "$Phase output limit"}
  $r=[pscustomobject]@{code=$p.ExitCode;out=$o.Result;err=$e.Result}
  if($r.code -ne 0 -and -not $AllowExit){throw "$Phase exit=$($r.code)"}
  return $r
 } finally {$p.Dispose()}
}
function Write-AtomicJson([string]$Target,[object]$Value){
 $t="$Target.tmp"
 [IO.File]::WriteAllText($t,($Value|ConvertTo-Json -Depth 8 -Compress),[Text.UTF8Encoding]::new($false))
 [IO.File]::Move($t,$Target)
}
