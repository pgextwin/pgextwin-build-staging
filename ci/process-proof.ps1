param([Parameter(Mandatory)][int]$OwnPid,[Parameter(Mandatory)][ValidateSet('provider','subscriber','sender')][string]$Role)
$ErrorActionPreference='Stop';Set-StrictMode -Version 3
Add-Type -Path "$PSScriptRoot/token.cs"
if(!([PlrLocalServiceToken]::Current().Pass) -or !([PlrLocalServiceToken]::OwnedPid($OwnPid).Pass)){throw 'expected limited LocalService'}
$p=Get-Process -Id $OwnPid -ErrorAction Stop;$exe=(Join-Path $PSScriptRoot 'pgsql/bin/postgres.exe')
if([IO.Path]::GetFullPath($p.Path) -ine [IO.Path]::GetFullPath($exe)){throw 'unbound owned postgres image'}
$stage=Get-Content -Raw -LiteralPath "$PSScriptRoot/staged.json"|ConvertFrom-Json -AsHashtable
$member=if($Role -ceq 'sender'){'lib/pglogical_output.dll'}else{'lib/pglogical.dll'}
$full=[IO.Path]::GetFullPath((Join-Path "$PSScriptRoot/pgsql" $member))
$mods=@($p.Modules|Where-Object {[IO.Path]::GetFullPath($_.FileName) -ieq $full})
if($mods.Count -ne 1){throw 'live module not found or ambiguous'}
$hash=(Get-FileHash -LiteralPath $mods[0].FileName -Algorithm SHA256).Hash.ToLowerInvariant()
if($hash -cne $stage.installed[$member] -or $p.HasExited){throw 'loaded module changed'}
@{pid=$OwnPid;role=$Role;module=$member;moduleSHA=$hash;sid='S-1-5-19';limited=$true;processStartUtc=$p.StartTime.ToUniversalTime().ToString('o')}|ConvertTo-Json -Compress

