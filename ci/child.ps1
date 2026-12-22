$ErrorActionPreference='Stop';Set-StrictMode -Version 3
$b=$PSScriptRoot;$w=Join-Path $b 'work'; . "$b/bounded.ps1"
[IO.File]::WriteAllText("$w/entered",'1')
try{
 Add-Type -Path "$b/token.cs"
 if(!([PlrLocalServiceToken]::Current().Pass)){throw 'unexpected service token'}
 $env:TEMP=$w;$env:TMP=$w
 $py=[IO.File]::ReadAllText("$b/python.txt").Trim()
 $rv=Invoke-LimitedNative $py @('-I','-B',"$b/replication.py",$b) 504 'REPLICATION' -AllowExit
 if($rv.code -ne 0 -or !(Test-Path "$w/evidence.json")){throw 'replication diagnostic incomplete'}
 $r=Get-Content -Raw -LiteralPath "$w/evidence.json" | ConvertFrom-Json -AsHashtable
 if(!$r.normalStop -or !$r.tokenOK -or !$r.pgTokenOK -or !$r.processExited){throw 'bound service evidence missing'}
 Write-AtomicJson "$w/complete.json" $r
} catch {
 if(!(Test-Path "$w/failure.txt")){[IO.File]::WriteAllText("$w/failure.txt",'phase=LocalService error=child_failed_without_receipt')}
 throw
}

