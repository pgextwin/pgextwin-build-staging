# Helpers are separable for the Linux-side receipt/parser tests. No cluster is started by dot-sourcing.
function Start-OwnedCaptured([string]$Exe,[string[]]$Argv,[string]$App,[switch]$InputPipe) {
 $s=[Diagnostics.ProcessStartInfo]::new()
 $s.FileName=$Exe;$s.WorkingDirectory=$w;$s.UseShellExecute=$false;$s.CreateNoWindow=$true
 $s.RedirectStandardOutput=$true;$s.RedirectStandardError=$true;$s.RedirectStandardInput=[bool]$InputPipe
 $s.Environment['PGAPPNAME']=$App
 foreach($str in $Argv){[void]$s.ArgumentList.Add($str)}
 $p=[Diagnostics.Process]::new();$p.StartInfo=$s
 if(!$p.Start()){throw 'owned process did not start'}
 return @{p=$p;o=$p.StandardOutput.ReadToEndAsync();e=$p.StandardError.ReadToEndAsync()}
}
function Finish-OwnedCaptured($C,[int]$Ms,[string]$Label) {
 # Do not kill a DIRECT loader, backend or postmaster on a timeout.
 if(!$C.p.WaitForExit($Ms)){throw "$Label deadline"}
 if(![Threading.Tasks.Task]::WaitAll([Threading.Tasks.Task[]]@($C.o,$C.e),2500)){throw "$Label drain deadline"}
 if($C.o.Result.Length+$C.e.Result.Length -gt 75000){throw "$Label output limit"}
 return @{code=$C.p.ExitCode;text=$C.o.Result+"`n"+$C.e.Result}
}
function Read-DirectSummary([string]$Text,[int]$Exit) {
 if($Exit -ne 0){throw "DIRECT returned nonzero exit $Exit"}
 $labels=@('Rows skipped','Rows successfully loaded','Rows not loaded due to parse errors','Rows not loaded due to duplicate errors','Rows replaced with new rows')
 $wanted=@(0,3,0,0,0);$seen=@()
 foreach($label in $labels){
  $rx='(?m)^\s*(\d+) '+[regex]::Escape($label)+'\.\s*$'
  $hit=[regex]::Matches($Text,$rx)
  if($hit.Count -ne 1){throw 'DIRECT result counter absent or duplicated'}
  $seen+=[int]$hit[0].Groups[1].Value
 }
 if(($seen -join ',') -cne ($wanted -join ',')){throw 'DIRECT result counters mismatch'}
 return @{skipped=$seen[0];loaded=$seen[1];parseErrors=$seen[2];duplicateErrors=$seen[3];replaced=$seen[4]}
}
function Check-LoadStatus([string]$DataDir) {
 $path=Join-Path $DataDir 'pg_bulkload'
 if(Test-Path -LiteralPath $path){
  if(@(Get-ChildItem -LiteralPath $path -Recurse -Force -File -Filter '*.loadstatus').Count){throw 'retained DIRECT load status; no restart or recovery'}
 }
}
function Check-BadFile([string]$BadFile) {
 if((Test-Path -LiteralPath $BadFile) -and (Get-Item -LiteralPath $BadFile).Length -ne 0){throw 'DIRECT badfile nonempty'}
}
function Get-Witness($Process,[string]$Path,[string]$ExpectedSHA,$ModulePath=$null) {
 $Process.Refresh()
 if($Process.HasExited -or [IO.Path]::GetFullPath($Process.Path) -ine [IO.Path]::GetFullPath($Path)){throw 'unexpected live image'}
 if($ModulePath){
  $mods=@($Process.Modules|Where-Object {$_.ModuleName -ieq 'pg_bulkload.dll'})
  if($mods.Count -ne 1 -or [IO.Path]::GetFullPath($mods[0].FileName) -ine [IO.Path]::GetFullPath($ModulePath) -or (Hash-P $mods[0].FileName) -cne $ExpectedSHA){throw 'actual DIRECT backend did not load exact pinned DLL'}
 }elseif((Hash-P $Process.Path) -cne $ExpectedSHA){throw 'actual CLI image digest'}
 $ins=[PlrLocalServiceToken]::OwnedPid($Process.Id)
 if(!$ins.Pass -or $Process.HasExited){throw 'owned native image token'}
 return $Process.StartTime.ToUniversalTime().ToFileTimeUtc().ToString()
}
