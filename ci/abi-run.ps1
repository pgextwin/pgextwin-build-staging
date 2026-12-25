$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
if ($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{6,15}$') { throw 'DENIED run id' }
$root = [IO.Path]::GetFullPath($env:GITHUB_WORKSPACE)
$base = Join-Path ([IO.Path]::GetFullPath($env:RUNNER_TEMP)) "rum-pg16-abi-$env:GITHUB_RUN_ID"
$out = Join-Path $root 'ci-receipt'
if ((Test-Path -LiteralPath $base) -or (Test-Path -LiteralPath $out)) {throw 'DENIED nonfresh owned paths'}
$owned=$false
$stage='PRIVATE_INPUT_INIT'
$ok=$false
$receipt=$null
$r=[ordered]@{scope='verify-rum-pg16-16-abi-preflight-v1';status='HOLD_NOT_RUN';
    actualSuiteRan=$false;actualRuntimeRan=$false;patchedCanaryRan=$false;sourceProposalCompiled=$false;newBuildClosure='HOLD_NOT_RUN';
    productAcceptance=$false;upstreamApproved=$false;cleanupSafe=$false;abiProbeCompiled=$false;abiProbeLinked=$false}
function Save {
    $r | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $receipt -Encoding utf8
}
function Invoke-Logged {
    param([string]$Executable,[string[]]$Arguments,[string]$Log)
    $prev=$ErrorActionPreference
    try {
        $ErrorActionPreference='Continue'
        $lines=@(& $Executable @Arguments 2>&1)
        $code=$LASTEXITCODE
    } finally {$ErrorActionPreference=$prev}
    [IO.File]::WriteAllLines($Log,[string[]]@($lines | ForEach-Object {"$_"}),[Text.Encoding]::UTF8)
    return $code
}
function Fact {
    param([string]$Path)
    $f=Get-Item -LiteralPath $Path
    if ($f.PSIsContainer -or ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'not an ordinary file' }
    [ordered]@{name=$f.Name;bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()}
}
function ExportNames {
    param([string]$Text)
    $o=[System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach($m in [regex]::Matches($Text,'(?m)^\s+\d+\s+[0-9A-Fa-f]+\s+[0-9A-Fa-f]{4,16}\s+([_A-Za-z][_A-Za-z0-9]*)\s*(?:=.+)?$')){
        [void]$o.Add($m.Groups[1].Value)
    }
    return ,$o
}
function ImportNames {
    param([string]$Text)
    $o=[System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $inside=$false
    foreach($line in ($Text -split '\r?\n')){
        $m=[regex]::Match($line,'^\s+([^\s]+\.(?:dll|exe))\s*$',[Text.RegularExpressions.RegexOptions]::IgnoreCase)
        if($m.Success){$inside=($m.Groups[1].Value -ieq 'postgres.exe');continue}
        if($line -match '^\s*Summary\s*$'){$inside=$false}
        if($inside){
            $x=[regex]::Match($line,'^\s+[0-9A-Fa-f]+\s+([_A-Za-z][_A-Za-z0-9]*)\s*$')
            if($x.Success){[void]$o.Add($x.Groups[1].Value)}
        }
    }
    return ,$o
}
try {
    [void](New-Item -ItemType Directory -Path $base)
    $owned=$true
    [void](New-Item -ItemType Directory -Path $out)
    $receipt=Join-Path $out 'readback.json'
    Save
    $stage='INTAKE'
    if ((Invoke-Logged 'python.exe' @((Join-Path $root 'ci/abi-intake.py'),$base,$receipt) (Join-Path $base 'intake.log')) -ne 0){
        if(Test-Path -LiteralPath $receipt){$r=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json -AsHashtable}
        throw 'intake HOLD'
    }
    $r=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json -AsHashtable
    if ($r.intakeStatus -cne 'PASS_STATIC_OLD_PACKAGE_AND_SDK_INTAKE') {throw 'intake receipt missing'}
    Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
    Remove-Item Env:GH_ENTERPRISE_TOKEN -ErrorAction SilentlyContinue
    Remove-Item Env:GITHUB_TOKEN -ErrorAction SilentlyContinue
    $pin = Get-Content -LiteralPath (Join-Path $root 'ci/pin.json') -Raw | ConvertFrom-Json -AsHashtable
    $sdk = Join-Path $base 'pgsql'
    $stage='ACTUAL_TOOLCHAIN'
    $helper=Join-Path $root 'scripts/msvc-direct-build.ps1'
    $blob=(& git -C $root hash-object --path=scripts/msvc-direct-build.ps1 $helper).Trim()
    if ($LASTEXITCODE -ne 0 -or $blob -cne '9d0c988fb02dad69677c15eceed93708423b1816'){throw 'helper identity'}
    . $helper
    $ready=Initialize-MsvcEnvironment -RequiredTools @('cl.exe','link.exe','dumpbin.exe') 6>$null
    $cl=(Get-Command cl.exe -CommandType Application).Source
    $link=(Get-Command link.exe -CommandType Application).Source
    $dump=(Get-Command dumpbin.exe -CommandType Application).Source
    $r.toolchain=[ordered]@{cl=(Fact $cl);link=(Fact $link);dumpbin=(Fact $dump);
        clVersion=(Get-Item -LiteralPath $cl).VersionInfo.FileVersion;
        linkVersion=(Get-Item -LiteralPath $link).VersionInfo.FileVersion;
        dumpbinVersion=(Get-Item -LiteralPath $dump).VersionInfo.FileVersion;
        vcToolsVersion=$env:VCToolsVersion;windowsSdkVersion=$env:WindowsSDKVersion;targetArch=$env:VSCMD_ARG_TGT_ARCH}
    # The explicit PG16 compile-only probe is never loaded or invoked.
    $stage='ABI_COMPILE_ONLY'
    $probe=Join-Path $root 'ci/abi-probe.c'
    $obj=Join-Path $base 'abi-probe.obj'
    $dll=Join-Path $base 'abi-probe.dll'
    $includes=@('include\server\port\win32_msvc','include\server\port\win32','include\server','include') |
       ForEach-Object { '/I' + (Join-Path $sdk $_) }
    $flags=@('/nologo','/O2','/MD','/TC','/W3','/we4013','/we4024','/we4047','/we4133',
       '/DWIN32','/DWIN32_NO_STATUS','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS','/D_CRT_NONSTDC_NO_WARNINGS')
    $compileLog=Join-Path $base 'compile.log'
    $ce=Invoke-Logged $cl ($flags + @($includes) + @('/c',$probe,"/Fo$obj")) $compileLog
    $r.compile=[ordered]@{exit=$ce;logFact=(Fact $compileLog);flags=$flags;includeOrder=@('include/server/port/win32_msvc','include/server/port/win32','include/server','include')}
    if($ce -ne 0 -or !(Test-Path -LiteralPath $obj)){throw 'actual header compile HOLD'}
    $r.abiProbeCompiled=$true
    $r.compile.object=(Fact $obj)
    $stage='ABI_LINK_ONLY'
    $imp=Join-Path $sdk 'lib\postgres.lib'
    $linkLog=Join-Path $base 'link.log'
    $le=Invoke-Logged $link @('/nologo','/DLL','/MACHINE:X64',"/OUT:$dll","/IMPLIB:$(Join-Path $base 'abi-probe.lib')",$obj,$imp) $linkLog
    $r.link=[ordered]@{exit=$le;logFact=(Fact $linkLog);importLib=(Fact $imp)}
    if($le -ne 0 -or !(Test-Path -LiteralPath $dll)){throw 'actual import link HOLD'}
    $r.abiProbeLinked=$true
    $r.link.probeDll=(Fact $dll)
    $stage='STATIC_PE_EXPORT_IMPORT'
    $pg=Join-Path $sdk 'bin\postgres.exe'
    $old=Join-Path $base 'old\rum.dll'
    $logs=[ordered]@{postgresExports=@('/exports',$pg);postgresLibMembers=@('/linkermember:1',$imp);
       probeExports=@('/exports',$dll);probeImports=@('/imports',$dll);probeHeaders=@('/headers',$dll);
       oldExports=@('/exports',$old);oldImports=@('/imports',$old)}
    $r.dumpbin=[ordered]@{}
    $dtext=@{}
    foreach($k in $logs.Keys){
        $l=Join-Path $base "$k.log"
        $e=Invoke-Logged $dump (@('/nologo')+@($logs[$k])) $l
        $r.dumpbin[$k]=[ordered]@{exit=$e;logFact=(Fact $l)}
        if($e -ne 0){throw 'dumpbin HOLD'}
        $dtext[$k]=Get-Content -LiteralPath $l -Raw
    }
    $pgExports=ExportNames $dtext.postgresExports
    $probeExports=ExportNames $dtext.probeExports
    $oldExports=ExportNames $dtext.oldExports
    $probeImports=ImportNames $dtext.probeImports
    $oldImports=ImportNames $dtext.oldImports
    if ($pgExports.Count -eq 0 -or $probeImports.Count -eq 0 -or $oldImports.Count -eq 0 -or
        $dtext.probeHeaders -notmatch '(?im)^\s+8664\s+machine\s+\(x64\)' -or
        !$probeExports.Contains('pgextwin_rum_abi_link_only') -or
        !$oldExports.Contains('Pg_magic_func') -or !$oldExports.Contains('_PG_init')){throw 'PE parse or machine HOLD'}
    $symbols=[ordered]@{}
    foreach($n in $pin.abi.fixedImportFunctions){
        $libMember=[regex]::IsMatch($dtext.postgresLibMembers,('(?m)(?<![A-Za-z0-9_])(?:__imp_)?'+[regex]::Escape($n)+'(?![A-Za-z0-9_])'))
        $symbols[$n]=[ordered]@{exeExport=$pgExports.Contains($n);importLibMember=$libMember;probeImport=$probeImports.Contains($n)}
    }
    $unresolved=@($probeImports | Where-Object { !$pgExports.Contains($_) } | Sort-Object)
    $missing=@($symbols.Keys | Where-Object { !$symbols[$_].exeExport -or !$symbols[$_].importLibMember -or !$symbols[$_].probeImport })
    # Old DLL comparison describes baseline only; it is never executed.
    $oldUnresolved=@($oldImports | Where-Object { !$pgExports.Contains($_) } | Sort-Object)
    $r.symbols=[ordered]@{actualPostgresExportCount=$pgExports.Count;probePostgresImports=@($probeImports | Sort-Object);
        oldPostgresImportCount=$oldImports.Count;oldExportCount=$oldExports.Count;oldPostgresMissingSymbols=$oldUnresolved;
        fixedSymbolRows=$symbols;probeUnresolved=$unresolved;fixedUnverified=$missing;probeMachine='AMD64'}
    if($missing.Count -ne 0 -or $unresolved.Count -ne 0){throw 'unverified or absent interface HOLD'}
    # Rehash only actual binaries/input members that the probe consumed.
    if ((Fact $pg).sha256 -cne $r.sdk.requiredMembers['bin/postgres.exe'].sha256 -or
        (Fact $imp).sha256 -cne $r.sdk.requiredMembers['lib/postgres.lib'].sha256 -or
        (Fact $old).sha256 -cne $r.historicalPackage.nativeDll.sha256) {throw 'input drift'}
    foreach($n in $r.sdk.requiredMembers.Keys) {
        $p=Join-Path $sdk ($n -replace '/','\')
        $f=Fact $p
        if($f.bytes -ne $r.sdk.requiredMembers[$n].bytes -or $f.sha256 -cne $r.sdk.requiredMembers[$n].sha256){throw 'required member drift'}
    }
    $r.requiredMemberReadbackCount=$r.sdk.requiredMembers.Count
    $r.status='PASS_ABI_PREFLIGHT_ONLY'
    $r.phase='COMPLETE_STATIC_ONLY'
    $ok=$true
} catch {
    # No exception message, command output, tool arguments, raw log, or credential.
    if(!$r.Contains('phase')){$r.phase=$stage}
    if($stage -cne 'INTAKE'){$r.phase=$stage}
    $r.status='HOLD_NOT_RUN'
    $r.failureType=$_.Exception.GetType().Name
} finally {
    Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
    Remove-Item Env:GH_ENTERPRISE_TOKEN -ErrorAction SilentlyContinue
    Remove-Item Env:GITHUB_TOKEN -ErrorAction SilentlyContinue
    if($owned){
       try {Remove-Item -LiteralPath $base -Recurse -Force -ErrorAction Stop}catch{$ok=$false;$r.status='HOLD_NOT_RUN';$r.phase='CLEANUP'}
       $r.cleanupSafe=!(Test-Path -LiteralPath $base)
       if(!$r.cleanupSafe){$r.status='HOLD_NOT_RUN';$r.phase='CLEANUP';$ok=$false}
    }
    if($receipt -and (Test-Path -LiteralPath $out)){Save}
}
if(!$ok){throw 'ABI preflight HOLD; inspect metadata-only receipt'}
