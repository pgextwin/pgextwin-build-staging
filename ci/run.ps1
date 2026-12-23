$ErrorActionPreference='Stop'
$repo=(Resolve-Path "$PSScriptRoot\..").Path
$p=Get-Content "$PSScriptRoot\pins.json" -Raw|ConvertFrom-Json
$l=Get-Content "$PSScriptRoot\lane.json" -Raw|ConvertFrom-Json
$s=$p.sdk.([string]$l.major)
$name="pgextwin-semver-$env:GITHUB_RUN_ID";$base="C:\ProgramData\$name";$w="$base\work"
if($env:GITHUB_RUN_ID -notmatch '^[0-9]{6,16}$' -or (Test-Path $base) -or (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)){throw 'scratch not fresh'}
if($env:GITHUB_REF_NAME -cne $l.ref -or $env:SV_EXT -cne $l.scope -or $env:SV_EXPECTED -cne $env:GITHUB_SHA){throw 'identity mismatch'}
$x=$env:SV_PREFLIGHT.Split(':'); $epoch=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
if($x.Count -ne 5 -or $x[0] -cne 'semver-v1' -or $x[1] -cne $l.scope -or $x[2] -cne $env:GITHUB_SHA -or $x[3] -cne $s.sha256 -or $x[4] -notmatch '^\d{10}$' -or $epoch-[long]$x[4] -notin (0..900)){throw 'DENY stale or mismatched preflight receipt'}
function hashcheck($path,$hash,$bytes){
 if(!(Test-Path -LiteralPath $path -PathType Leaf) -or ($null -ne $bytes -and (Get-Item $path).Length -ne $bytes) -or (Get-FileHash $path).Hash -ine $hash){throw "pin mismatch: $([IO.Path]::GetFileName($path))"}
}
$owned=$false;$task=$false
$r=[ordered]@{run=$env:GITHUB_RUN_ID;attempt=1;commit=$env:GITHUB_SHA;ref=$l.ref;pg=$s.release;phase='STAGE';ok=$false;productAcceptance=$false;redistribution=$false}
try{
 New-Item -ItemType Directory -Path $base|Out-Null;$owned=$true
 & icacls.exe $base /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-19:(OI)(CI)RX'|Out-Null;if($LASTEXITCODE){throw 'stage ACL'}
 New-Item -ItemType Directory -Path $w|Out-Null
 & icacls.exe $w /grant:r '*S-1-5-19:(OI)(CI)M'|Out-Null;if($LASTEXITCODE){throw 'work ACL'}
 $up="$base\upstream";Copy-Item "$repo\upstream" $up -Recurse;Copy-Item "$repo\ci" "$base\ci" -Recurse;Copy-Item "$repo\extensions\semver\tests\smoke.sql" "$base\ci\smoke.sql"
 hashcheck "$up\src\semver.c" $p.after $null
 hashcheck "$repo\overlay\semver-0.43.0-msvc.patch" $p.patchSha $null
 hashcheck $p.diff.path $p.diff.sha256 $p.diff.bytes
 $r.phase='SDK'
 & curl.exe --silent --show-error --fail --proto '=https' --tlsv1.2 --max-time 210 --output "$base\sdk.zip" $s.url
 if($LASTEXITCODE){throw 'official temporary GET failed'}
 hashcheck "$base\sdk.zip" $s.sha256 $s.bytes
 [IO.Compression.ZipFile]::ExtractToDirectory("$base\sdk.zip",$base)
 Remove-Item -LiteralPath "$base\sdk.zip" -Force
 hashcheck "$base\pgsql\bin\psql.exe" $s.psql.sha256 $s.psql.bytes; hashcheck (Join-Path $base $s.regress.path) $s.regress.sha256 $s.regress.bytes
 $r.sdkSha256=$s.sha256;$r.regressSha256=$s.regress.sha256;$r.phase='BUILD_MSVC'
 & "$repo\extensions\semver\adapter.ps1" -PgRoot "$base\pgsql" -UpstreamDir $up -BuildOutputDir "$base\build" -PostgreSqlMajor $l.major
 $dll="$base\build\semver.dll";$h=(Get-FileHash $dll).Hash.ToLowerInvariant()
 $b=[IO.File]::ReadAllBytes($dll);$q=[BitConverter]::ToInt32($b,0x3c);if([BitConverter]::ToUInt32($b,$q) -ne 0x4550 -or [BitConverter]::ToUInt16($b,$q+4) -ne 0x8664){throw 'not AMD64'}
 $r.declaredExportsChecked=57;$r.builtDllSha256=$h
 $spec=(Get-Content "$repo\extensions\semver\extension.json" -Raw|ConvertFrom-Json)
 $updates=@(Get-ChildItem "$up\sql\semver--*.sql" -File);if($updates.Count -ne 24 -or @(Compare-Object @($updates.Name) @($spec.packaging.files[3].requiredMatches)).Count){throw 'wrong upgrade SQL files'}
 $share="$base\pgsql\share\extension"
 Copy-Item $dll "$base\pgsql\lib\semver.dll";hashcheck "$base\pgsql\lib\semver.dll" $h $null
 Copy-Item "$up\semver.control" $share;Copy-Item "$base\build\semver--0.43.0.sql" $share;foreach($f in $updates){Copy-Item $f.FullName $share}
 $r.phase='LOCALSERVICE'
 $pw=(Get-Command pwsh.exe -CommandType Application|Select-Object -First 1).Source
 $a=New-ScheduledTaskAction -Execute $pw -Argument "-NoLogo -NoProfile -NonInteractive -File $base\ci\worker.ps1 -Base $base" -WorkingDirectory $w
 $pr=New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\LOCAL SERVICE' -LogonType ServiceAccount -RunLevel Limited
 Register-ScheduledTask -TaskName $name -Action $a -Principal $pr -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 8))|Out-Null;$task=$true
 Start-ScheduledTask -TaskName $name;$sw=[Diagnostics.Stopwatch]::StartNew()
 do{Start-Sleep -Seconds 2;$state=(Get-ScheduledTask -TaskName $name).State;if((Test-Path "$w\worker.json") -and $state -notin 'Queued','Running'){break}}while($sw.Elapsed.TotalSeconds -lt 485)
 if(!(Test-Path "$w\worker.json") -or $state -in 'Queued','Running'){throw 'no completed LocalService receipt'}
 $r.worker=Get-Content "$w\worker.json" -Raw|ConvertFrom-Json
 if(!$r.worker.ok -or !$r.worker.normalShutdown -or $r.worker.module.sha256 -cne $h){throw 'worker did not pass; see receipt'}
 $r.phase='DONE';$r.ok=$true
}catch{$r.error=$_.Exception.Message;Write-Host "Failure at $($r.phase): $($r.error)"}
finally{
 try{
 if($task){if((Get-ScheduledTask -TaskName $name).State -in 'Running','Queued'){Stop-ScheduledTask -TaskName $name};Unregister-ScheduledTask -TaskName $name -Confirm:$false}
 $live=@(Get-CimInstance Win32_Process -Filter "Name='postgres.exe'"|Where-Object {$_.ExecutablePath -ieq "$base\pgsql\bin\postgres.exe"})
 if($owned -and !$live.Count){Remove-Item -LiteralPath $base -Recurse -Force}
 $r.cleaned=(!(Test-Path $base) -and !(Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue))
 }catch{$r.cleaned=$false}
 New-Item -ItemType Directory -Path "$repo\ci-receipt" -Force|Out-Null;$r|ConvertTo-Json -Depth 10|Set-Content "$repo\ci-receipt\readback.json"
}
if(!$r.ok -or !$r.cleaned){exit 1}
