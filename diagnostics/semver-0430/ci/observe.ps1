param([string]$Base)
$ErrorActionPreference='Stop'
$n=[int](Get-Content -Raw "$Base\work\backend.pid").Trim()
$target=(Resolve-Path "$Base\pgsql\lib\semver.dll").Path
$mod=@((Get-Process -Id $n).Modules|Where-Object {$_.ModuleName -ieq 'semver.dll'})
if($mod.Count -ne 1 -or $mod[0].FileName -ine $target){throw 'target module not uniquely loaded'}
@{backendPid=$n;module=$mod[0].FileName;sha256=(Get-FileHash $target).Hash.ToLowerInvariant()}|ConvertTo-Json|Set-Content "$Base\work\module.json"
