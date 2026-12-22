param([Parameter(Mandatory)][string]$SourceRoot,[Parameter(Mandatory)][string]$PgRoot,[Parameter(Mandatory)][string]$Scratch,[Parameter(Mandatory)][string]$Jdk,[Parameter(Mandatory)][string]$Cl)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3.0
$PSNativeCommandUseErrorActionPreference=$false
if($env:CL -or $env:_CL_){throw 'Unexpected inherited CL or _CL_ compiler options'}
function Get-PlJavaProbeSha256([Parameter(Mandatory)][string]$LiteralPath){(Microsoft.PowerShell.Utility\Get-FileHash -LiteralPath $LiteralPath -Algorithm SHA256).Hash.ToLowerInvariant()}
function logExcerpt([string]$path){
 $errs=@(Get-Content -LiteralPath $path|Select-String -Pattern '(?i)\b(?:fatal error|error)\s+(?:C|LNK)\d{4}\b')
 $head=@($errs|Select-Object -First 12|ForEach-Object Line);$tail=@($errs|Select-Object -Last 3|ForEach-Object Line)
 foreach($s in $head){Write-Host "FIRST_DIAGNOSTIC $s"};foreach($s in $tail){Write-Host "LAST_DIAGNOSTIC $s"}
 return @($head|ForEach-Object{($_ -replace [regex]::Escape($Scratch),'[SCRATCH]')})
}
function classify([int]$baseline,[int]$corrected,[bool]$modern,[bool]$object,[bool]$trace){
 if($corrected -ne 0 -or !$modern -or !$object -or !$trace){throw 'C11 ABI probe did not pass on the pinned toolchain; no full native build'}
 if($baseline -eq 0){return 'BASELINE_ALSO_COMPILED_CAUSE_UNCONFIRMED'}
 return 'ONLY_C11_COMPILED_THIS_TU'
}
$hdr=Join-Path $PgRoot 'include/server/port/atomics/generic.h'
$db=[IO.File]::ReadAllBytes($hdr)
$ut=[Text.UTF8Encoding]::new($false,$true)
$lf=$ut.GetBytes(($ut.GetString($db)).Replace([char]13+[string][char]10,[string][char]10))
$lfSHA=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($lf)).ToLowerInvariant()
if($lfSHA -cne '36f0c968adfe9fdfdbe9e898e9cd37b29621aa81685a38606824ae750296bf7b'){throw "SDK generic.h differs from pinned REL_19_0: actualBytes=$(Get-PlJavaProbeSha256 -LiteralPath $hdr) normalized=$lfSHA"}
$traceHeaders=@('postgres.h','port/atomics.h','port/atomics/generic-msvc.h','port/atomics/generic.h')
$memberSHA=[ordered]@{};foreach($key in $traceHeaders){$memberSHA[$key]=Get-PlJavaProbeSha256 -LiteralPath (Join-Path (Join-Path $PgRoot 'include/server') $key)}
$incs=@("$Jdk/include","$PgRoot/include","$PgRoot/include/server","$SourceRoot/pljava-so/src/main/include","$SourceRoot/pljava-so/src/main/include/fallback/jdbc","$SourceRoot/pljava/target/javah-include","$Jdk/include/win32","$PgRoot/include/server/port/win32","$SourceRoot/pljava-so/src/main/include/fallback/win32","$PgRoot/include/server/port/win32_msvc")
$dir=Join-Path $Scratch 'c-abi-probes';[void](New-Item -Type Directory -Path $dir)
$res=[ordered]@{headerRawSHA=$memberSHA;genericLfSHA=$lfSHA;clSha=(Get-PlJavaProbeSha256 -LiteralPath $Cl);pairs=[ordered]@{}}
foreach($case in @('pg-only','jni-pg')){
 $src=Join-Path $PSScriptRoot "$case.c";$modes=[ordered]@{}
 foreach($mode in @('default','c11')){
  $log=Join-Path $dir "$case-$mode.log";$obj=Join-Path $dir "$case-$mode.obj"
  $av=@('/nologo','/c','/MD','/showIncludes','/DPLJAVA_SO_VERSION=1.6.10','/DWindows','/DWIN32','/DNDEBUG')+@($incs|ForEach-Object{'/I'+$_})+@("/Fo$obj")
  if($mode -ceq 'c11'){$av+='/std:c11'};$av+=$src
  & $Cl @av *> $log
  $rc=$LASTEXITCODE
  $first=@(logExcerpt $log);$txt=[IO.File]::ReadAllText($log);$std=$txt -match 'PLJAVA_ABI_STDC=C11_OR_LATER'
  $pathText=$txt.Replace('\','/');$seen=@($traceHeaders|Where-Object{$key=$_;$pathText.IndexOf(([IO.Path]::GetFullPath((Join-Path (Join-Path $PgRoot 'include/server') $key))).Replace('\','/'),[StringComparison]::OrdinalIgnoreCase) -ge 0})
  $hasObject=(Test-Path -LiteralPath $obj -PathType Leaf) -and ((Get-Item -LiteralPath $obj).Length -gt 0)
  Write-Host "C_MODE_PROBE case=$case mode=$mode exit=$rc c11=$std headers=$($seen.Count)/4 object=$hasObject"
  $modes[$mode]=[ordered]@{exit=$rc;reportsC11=$std;object=$hasObject;headersSeen=$seen;logSHA=(Get-PlJavaProbeSha256 -LiteralPath $log);firstDiagnostics=$first}
 }
 $b=$modes.default;$c=$modes.c11
 $status=classify $b.exit $c.exit $c.reportsC11 $c.object ($c.headersSeen.Count -eq $traceHeaders.Count)
 $res.pairs[$case]=[ordered]@{status=$status;default=$b;c11=$c}
}
return $res
