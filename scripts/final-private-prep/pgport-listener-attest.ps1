#Requires -Version 7.0
# Same owned listener test as the first PGPORT worker; called as LocalService.
param([Parameter(Mandatory)][int]$OwnedPid,[Parameter(Mandatory)][int]$Port)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$ls=@(Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction Stop)
if($ls.Count -ne 1 -or $ls[0].LocalAddress -cne '127.0.0.1' -or $ls[0].OwningProcess -ne $OwnedPid){throw 'PG_OWNED_LISTENER'}
$instance=Get-Process -Id $OwnedPid -ErrorAction Stop
if($instance.Path -ine (Join-Path $PSScriptRoot 'pgsql\bin\postgres.exe') -or $instance.HasExited){throw 'PG_OWNED_PROCESS'}
[ordered]@{port=$Port;pid=$OwnedPid;address='127.0.0.1';processCreatedUtcTicks=$instance.StartTime.ToUniversalTime().Ticks}|ConvertTo-Json -Compress
