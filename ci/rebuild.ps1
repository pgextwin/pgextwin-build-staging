$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
if ($env:GITHUB_RUN_ID -cnotmatch '^[1-9][0-9]{6,15}$') { throw 'DENIED run id' }
$root=[IO.Path]::GetFullPath($env:GITHUB_WORKSPACE)
$base=Join-Path ([IO.Path]::GetFullPath($env:RUNNER_TEMP)) "rum-pg19-final-ten-build-$env:GITHUB_RUN_ID"
$out=Join-Path $root 'ci-receipt'
if ((Test-Path -LiteralPath $base) -or (Test-Path -LiteralPath $out)){throw 'DENIED nonfresh owned paths'}
$owned=$false;$stage='INIT';$ok=$false;$receipt=$null
$r=[ordered]@{scope='verify-rum-pg19-0-final-ten-rebuild-v2';status='HOLD_NOT_RUN';actualRuntimeRan=$false;actualSuiteRan=$false;patchedCanaryRan=$false;sourceProposalCompiled=$false;newBuildClosure='HOLD_NOT_RUN';formalBindingCount=0;productAcceptance=$false;cleanupSafe=$false}
function Save {$r | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $receipt -Encoding utf8}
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
    $f=[IO.FileInfo]::new([IO.Path]::GetFullPath($Path))
    $f.Refresh()
    if(!$f.Exists -or ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'not an ordinary file'}
    [ordered]@{name=$f.Name;bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
}
function Clear-InputTokens {
    foreach($n in @('GH_TOKEN','GH_ENTERPRISE_TOKEN','GITHUB_TOKEN')){
        [Environment]::SetEnvironmentVariable($n,$null,[System.EnvironmentVariableTarget]::Process)
    }
}
function CanonicalDirectory {
    param([string]$Path)
    if([string]::IsNullOrWhiteSpace($Path) -or ![IO.Path]::IsPathFullyQualified($Path)){throw 'nonabsolute directory'}
    return ([IO.Path]::GetFullPath($Path) -replace '[\\/]+$','')
}
function Find-RunnerMsvc {
    # Installed Visual Studio only, no PATH-selected cl/link/dumpbin, no new
    # tool download. The pinned existing helper supplies only root names.
    $rows=[System.Collections.Generic.List[object]]::new()
    $sources=[System.Collections.Generic.List[object]]::new()
    $discovery=[ordered]@{rows=$rows;vswhereStatus='NOT_TRIED';selected=$null}
    $r.toolchainDiscovery=$discovery
    $seen=[System.Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach($rootPath in (Get-MsvcFixedInstallRoots)){
        $path=CanonicalDirectory $rootPath
        if($seen.Add($path)){[void]$sources.Add(@{root=$path;source='FIXED_ROOT'})}
    }
    # Optional registered installations under the standard Visual Studio
    # Program Files parent only; never trust arbitrary PATH or other roots.
    $vs=Get-VswhereExecutablePath
    $trustedParents=@()
    foreach($name in @('ProgramFiles','ProgramFiles(x86)')){
        $p=[Environment]::GetEnvironmentVariable($name)
        if(![string]::IsNullOrWhiteSpace($p)){
            $trustedParents+=((CanonicalDirectory (Join-Path $p 'Microsoft Visual Studio'))+[IO.Path]::DirectorySeparatorChar)
        }
    }
    if(![string]::IsNullOrWhiteSpace($vs) -and [IO.File]::Exists($vs)){
        try {
            $discovery.vswhereFact=Fact $vs
            $prev=$ErrorActionPreference
            try {
                $ErrorActionPreference='Continue'
                $registered=@(& $vs -all -prerelease -products '*' -requires 'Microsoft.VisualStudio.Component.VC.Tools.x86.x64' -property installationPath 2>$null)
                $ve=$LASTEXITCODE
            } finally {$ErrorActionPreference=$prev}
            $discovery.vswhereExit=$ve
            $discovery.vswhereStatus=if($ve -eq 0){'QUERY_OK'}else{'QUERY_NONZERO'}
            if($ve -eq 0){foreach($line in $registered){
                try{$path=CanonicalDirectory ("$line".Trim())}catch{continue}
                $trusted=@($trustedParents | Where-Object {$path.StartsWith($_,[StringComparison]::OrdinalIgnoreCase)})
                if($trusted.Count -gt 0 -and $seen.Add($path)){[void]$sources.Add(@{root=$path;source='REGISTERED_ROOT'})}
            }}
        }catch{$discovery.vswhereStatus='QUERY_EXCEPTION';$discovery.vswhereFailureType=$_.Exception.GetType().Name}
    }else{$discovery.vswhereStatus='INSTALLER_NOT_PRESENT'}
    $discovery.rootCount=$sources.Count
    $cmd=Join-Path $env:SystemRoot 'System32\cmd.exe'
    $discovery.cmdFact=Fact $cmd
    $keys=@('Path','INCLUDE','LIB','LIBPATH','VCToolsInstallDir','VCToolsVersion',
        'WindowsSdkDir','WindowsSDKVersion','WindowsSdkBinPath','WindowsSDKLibVersion',
        'UniversalCRTSdkDir','UCRTVersion','VCINSTALLDIR','VSINSTALLDIR',
        'VSCMD_ARG_TGT_ARCH','VSCMD_ARG_HOST_ARCH','VCToolsRedistDir',
        'FrameworkDir','FrameworkVersion','FrameworkDIR64','FrameworkVersion64')
    $ordinal=0
    foreach($candidate in $sources){
        $ordinal++
        $ci=$candidate.root
        if(![IO.Directory]::Exists($ci)){
            [void]$rows.Add(@{rootOrdinal=$ordinal;source=$candidate.source;result='ROOT_NOT_PRESENT'})
            continue
        }
        foreach($choice in @(
            @{file='VC\Auxiliary\Build\vcvars64.bat';kind='VCVARS64';args=''},
            @{file='Common7\Tools\VsDevCmd.bat';kind='VSDEVCMD';args=' -arch=amd64 -host_arch=amd64'}
        )){
            $rec=[ordered]@{rootOrdinal=$ordinal;source=$candidate.source;scriptKind=$choice.kind;stage='SCRIPT_FILE';result='NOT_RUN'}
            [void]$rows.Add($rec)
            $batch=Join-Path $ci $choice.file
            if(![IO.File]::Exists($batch)){$rec.result='SCRIPT_NOT_PRESENT';continue}
            try {
                $rec.scriptFact=Fact $batch
                $rec.stage='IMPORT_CHILD_ENV'
                [Environment]::SetEnvironmentVariable('PGEXTWIN_RUM_VC_SETUP',$batch,[System.EnvironmentVariableTarget]::Process)
                $prev=$ErrorActionPreference
                try {
                    $ErrorActionPreference='Continue'
                    $command='call "%PGEXTWIN_RUM_VC_SETUP%"'+$choice.args+' >nul && set'
                    $lines=@(& $cmd /d /s /c $command 2>$null)
                    $ec=$LASTEXITCODE
                } finally {
                    $ErrorActionPreference=$prev
                    [Environment]::SetEnvironmentVariable('PGEXTWIN_RUM_VC_SETUP',$null,[System.EnvironmentVariableTarget]::Process)
                }
                $rec.importExit=$ec
                if($ec -ne 0){$rec.result='BATCH_NONZERO';continue}
                $rec.stage='VALIDATE_CHILD_ENV'
                $child=@{}
                foreach($line in $lines){
                    $s="$line";$ix=$s.IndexOf('=')
                    if($ix -le 0){continue}
                    $n=$s.Substring(0,$ix)
                    if($keys -contains $n){$child[$n]=$s.Substring($ix+1)}
                }
                $missing=@(@('Path','INCLUDE','LIB','VCToolsInstallDir','VCToolsVersion') | Where-Object {!$child.ContainsKey($_) -or [string]::IsNullOrWhiteSpace($child[$_])})
                if($missing.Count -ne 0){$rec.result='REQUIRED_ENV_MISSING';$rec.missingVariables=$missing;continue}
                $vc=CanonicalDirectory $child['VCToolsInstallDir']
                $prefix=(CanonicalDirectory (Join-Path $ci 'VC\Tools\MSVC'))+[IO.Path]::DirectorySeparatorChar
                if(!$vc.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase) -or
                    $vc.Substring($prefix.Length) -cnotmatch '^[0-9]+(\.[0-9]+){1,3}$' -or
                    $vc.Substring($prefix.Length) -cne ($child['VCToolsVersion'] -replace '[\\/]+$','')){
                    $rec.result='TOOLSET_ROOT_OR_VERSION_MISMATCH';continue
                }
                $badArch=$false
                foreach($n in @('VSCMD_ARG_TGT_ARCH','VSCMD_ARG_HOST_ARCH')){
                    if($child.ContainsKey($n) -and ![string]::IsNullOrWhiteSpace($child[$n]) -and $child[$n] -notin @('x64','amd64')){$badArch=$true}
                }
                if($badArch){$rec.result='CONTRADICTORY_ARCH';continue}
                $rec.stage='ABSOLUTE_TOOL_FILES'
                $bin=Join-Path $vc 'bin\Hostx64\x64'
                $resolved=[ordered]@{}
                $facts=[ordered]@{}
                foreach($tool in @('cl.exe','link.exe','dumpbin.exe')){
                    $rec.toolRole=$tool
                    $path=[IO.Path]::GetFullPath((Join-Path $bin $tool))
                    if(![IO.File]::Exists($path)){break}
                    $facts[$tool]=Fact $path
                    $facts[$tool].fileVersion=[Diagnostics.FileVersionInfo]::GetVersionInfo($path).FileVersion
                    $resolved[$tool]=$path
                }
                if($resolved.Count -ne 3){$rec.result='ABSOLUTE_TOOL_MISSING';continue}
                $rec.stage='IMPORT_VALIDATED_ENV'
                foreach($n in @('CL','_CL_','LINK','_LINK_')){
                    if(![string]::IsNullOrWhiteSpace([Environment]::GetEnvironmentVariable($n))){throw 'unexpected implicit tool options'}
                }
                # No global env import during candidate collection. Install
                # only the used SDK/toolchain variables after exact trio proof.
                foreach($n in $keys){if($child.ContainsKey($n)){
                    [Environment]::SetEnvironmentVariable($n,$child[$n],[System.EnvironmentVariableTarget]::Process)
                }}
                $rec.stage='COMPLETE'
                $rec.result='SELECTED'
                $discovery.selected=[ordered]@{rootOrdinal=$ordinal;source=$candidate.source;scriptKind=$choice.kind;toolsetVersion=$child['VCToolsVersion'];toolRoleCount=3;hostTarget='Hostx64/x64';sameToolset=$true;absoluteFileFacts=$facts}
                return [ordered]@{cl=$resolved['cl.exe'];link=$resolved['link.exe'];dump=$resolved['dumpbin.exe'];facts=$facts;
                    vcToolsVersion=$child['VCToolsVersion'];windowsSdkVersion=$(if($child.ContainsKey('WindowsSDKVersion')){$child['WindowsSDKVersion']}else{$null});
                    targetArch=$(if($child.ContainsKey('VSCMD_ARG_TGT_ARCH')){$child['VSCMD_ARG_TGT_ARCH']}else{$null});
                    hostArch=$(if($child.ContainsKey('VSCMD_ARG_HOST_ARCH')){$child['VSCMD_ARG_HOST_ARCH']}else{$null})}
            } catch {
                $rec.result='CANDIDATE_EXCEPTION'
                $rec.failureType=$_.Exception.GetType().Name
                if($rec.stage -ceq 'IMPORT_VALIDATED_ENV'){throw}
            }
        }
    }
    throw 'installed AMD64 toolchain not established'
}
function CompilerDiagnosticFacts {
    param([string]$Log,[string]$Probe,[string]$Sdk,[System.Collections.IDictionary]$RequiredMembers,[string[]]$KnownSymbols)
    # Never return compiler text, command arguments, arbitrary absolute
    # paths, source contents, environment or raw log. A bounded code/known
    # location/known identifier roster suffices to route the next repair.
    $rows=[System.Collections.Generic.List[object]]::new()
    $counts=[ordered]@{}
    $result=[ordered]@{format='MSVC_BOUNDED_DIAGNOSTIC_METADATA_V1';rawTextIncluded=$false;rows=$rows;codeCounts=$counts;
       codedLineCount=0;nonemptyLineCount=0;truncatedRows=0;uniqueCodeOverflow=0;parseStatus='NOT_STARTED'}
    $fact=Fact $Log
    if($fact.bytes -gt (2*1024*1024)){
        $result.parseStatus='LOG_EXCEEDS_METADATA_PARSE_BOUND'
        return $result
    }
    try {
        $probeFull=[IO.Path]::GetFullPath($Probe)
        $sdkPrefix=(CanonicalDirectory $Sdk)+[IO.Path]::DirectorySeparatorChar
        $known=@($KnownSymbols) + @('IndexScanDesc','IndexScanDescData','Relation','ScanKey','TupleDesc','HeapTuple',
            'TypeRelationId','PROCOID','Anum_pg_proc_prosrc','Form_pg_proc','GETSTRUCT','TupleDescAttr','ReleaseTupleDesc',
            'DatumGetTSQuery','DatumGetHeapTupleHeader','HeapTupleHeaderGetDatumLength','heap_getattr','Float4GetDatum',
            'Float8GetDatum','get_float4_infinity','get_float8_infinity','F_GIN_CMP_TSLEXEME','TextDatumGetCString',
            'PG_VERSION_NUM','SK_ORDER_BY','orderByData','indexRelation','rd_opfamily','rd_opcintype','sk_subtype',
            'sk_strategy','sk_func','fn_oid','rd_index','indnkeyatts','natts','attisdropped','proisstrict',
            'xs_recheck','xs_recheckorderby','xs_orderbyvals','xs_orderbynulls','pgextwin_rum_abi_link_only',
            'TupleTableSlot','IndexFetchTableData','ItemPointerData','table_slot_create','table_index_fetch_begin',
            'table_index_fetch_tuple','table_index_fetch_end','IsMVCCSnapshot','slot_getattr','ExecDropSingleTupleTableSlot',
            'xs_snapshot','xs_heaptid','heapRelation')
        # Also recognize only existing fixed SDK include names and canonical
        # standard header basenames. Never transmit an unknown token.
        $knownHeaders=@('stddef.h','stdio.h','stdlib.h','stdint.h','string.h','windows.h','winsock2.h','math.h')
        foreach($member in $RequiredMembers.Keys){
            if($member -cmatch '^include/server/[A-Za-z0-9_./-]+\.h$'){
                $knownHeaders+=($member.Substring('include/server/'.Length))
            }
        }
        foreach($line in [IO.File]::ReadAllLines($Log)){
            if([string]::IsNullOrWhiteSpace($line)){continue}
            $result.nonemptyLineCount++
            $codes=[regex]::Matches($line,'(?<![A-Za-z0-9_])(?:C|D|LNK)[0-9]{4}(?![A-Za-z0-9_])')
            if($codes.Count -eq 0){continue}
            $result.codedLineCount++
            $location='UNCLASSIFIED_OR_DRIVER'
            $memberPath=$null;$lineNumber=$null;$columnNumber=$null
            $loc=[regex]::Match($line,'^\s*(?<where>.{1,1024}?)\((?<ln>[1-9][0-9]{0,6})(?:,(?<col>[1-9][0-9]{0,6}))?\)\s*:')
            if($loc.Success){
                $where=$loc.Groups['where'].Value.Trim().Trim([char]34)
                $candidatePath=$null
                try {if([IO.Path]::IsPathFullyQualified($where)){$candidatePath=[IO.Path]::GetFullPath($where)}}catch{}
                if($null -ne $candidatePath -and $candidatePath.Equals($probeFull,[StringComparison]::OrdinalIgnoreCase)){
                    $location='EXACT_BUILD_INPUT_C'
                }elseif($where -in @('abi-probe.c','ci/abi-probe.c','ci\abi-probe.c')){
                    $location='BUILD_INPUT_C_REPORTED_RELATIVE'
                }elseif($null -ne $candidatePath -and $candidatePath.StartsWith($sdkPrefix,[StringComparison]::OrdinalIgnoreCase)){
                    $rel=$candidatePath.Substring($sdkPrefix.Length).Replace([char]92,[char]47)
                    if($RequiredMembers.Contains($rel) -and $rel -cmatch '^include/[A-Za-z0-9_./-]+\.h$'){
                        $location='EXACT_SDK_REQUIRED_HEADER';$memberPath=$rel
                    }elseif($rel -cmatch '^include/[A-Za-z0-9_./-]+\.h$' -and [IO.File]::Exists($candidatePath)){
                        $location='EXACT_SDK_EXTRACTED_HEADER';$memberPath=$rel
                    }
                }
                if($location -cne 'UNCLASSIFIED_OR_DRIVER'){
                    $lineNumber=[int]$loc.Groups['ln'].Value
                    if($loc.Groups['col'].Success){$columnNumber=[int]$loc.Groups['col'].Value}
                }
            }
            $severity=if($line -match '(?i)\bfatal error\b'){'FATAL_ERROR'}elseif($line -match '(?i)\berror\b'){'ERROR'}elseif($line -match '(?i)\bwarning\b'){'WARNING'}else{'UNCLASSIFIED'}
            foreach($match in $codes){
                $code=$match.Value
                if($counts.Contains($code)){$counts[$code]++}elseif($counts.Count -lt 128){$counts[$code]=1}else{$result.uniqueCodeOverflow++}
                if($rows.Count -ge 64){$result.truncatedRows++;continue}
                $names=@($known | Sort-Object -Unique | Where-Object {
                    [regex]::IsMatch($line,('(?<![A-Za-z0-9_])'+[regex]::Escape($_)+'(?![A-Za-z0-9_])'))
                } | Select-Object -First 12)
                $headers=@($knownHeaders | Sort-Object -Unique | Where-Object {
                    [regex]::IsMatch($line,('(?<![A-Za-z0-9_./\\-])'+[regex]::Escape($_)+'(?![A-Za-z0-9_./\\-])'))
                } | Select-Object -First 12)
                [void]$rows.Add([ordered]@{code=$code;severity=$severity;location=$location;member=$memberPath;
                    line=$lineNumber;column=$columnNumber;knownIdentifiers=$names;knownIncludeNames=$headers})
            }
        }
        $result.parseStatus=if($result.codedLineCount -eq 0){'NO_RECOGNIZED_CODE'}else{'CODE_METADATA_COMPLETE'}
    }catch{
        $result.parseStatus='METADATA_PARSE_EXCEPTION'
        $result.failureType=$_.Exception.GetType().Name
    }
    return $result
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
    [void](New-Item -ItemType Directory -Path $base);$owned=$true
    [void](New-Item -ItemType Directory -Path $out);$receipt=Join-Path $out 'readback.json';Save
    $stage='TARGET_INPUTS'
    $intake=Invoke-Logged 'python.exe' @((Join-Path $root 'ci/rebuild.py'),'intake',$base,$receipt) (Join-Path $base 'intake.log')
    $r=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json -AsHashtable
    if($intake -ne 0 -or $r.intakeStatus -cne 'PASS_TARGET_SOURCE_EXACT_PG19_SDK_INTAKE'){throw 'exact input HOLD'}
    Clear-InputTokens
    $pin=Get-Content -LiteralPath (Join-Path $root 'ci/pin.json') -Raw | ConvertFrom-Json -AsHashtable
    $sdk=Join-Path $base 'pgsql';$src=Join-Path $base 'source';$build=Join-Path $base 'build'
    [void](New-Item -ItemType Directory -Path $build)
    $stage='ACTUAL_TOOLCHAIN'
    $helper=Join-Path $root 'scripts/msvc-direct-build.ps1'
    $blob=(& git -C $root hash-object --path=scripts/msvc-direct-build.ps1 $helper).Trim()
    if($LASTEXITCODE -ne 0 -or $blob -cne $pin.oldRecipe.toolchainHelperBlob){throw 'helper identity HOLD'}
    . $helper
    $ready=Find-RunnerMsvc
    $cl=$ready.cl;$link=$ready.link;$dump=$ready.dump
    $r.toolchain=[ordered]@{cl=$ready.facts['cl.exe'];link=$ready.facts['link.exe'];dumpbin=$ready.facts['dumpbin.exe'];vcToolsVersion=$ready.vcToolsVersion;windowsSdkVersion=$ready.windowsSdkVersion;hostTargetPath='Hostx64/x64';sameToolset=$true}
    foreach($k in @('cl','link','dumpbin')){
        $actual=$r.toolchain[$k];$prior=$pin.abiFacts.toolchain[$k]
        if($actual.sha256 -cne $prior.sha256 -or $actual.bytes -ne $prior.bytes -or $actual.fileVersion -cne $prior.fileVersion){throw 'known x64 compiler anchor drift HOLD'}
    }
    if($r.toolchain.vcToolsVersion -cne $pin.abiFacts.toolchain.vcToolsVersion -or $r.toolchain.windowsSdkVersion -cne $pin.abiFacts.toolchain.windowsSdkVersion){throw 'known x64 toolset/Windows SDK drift HOLD'}
    $r.toolchainMatchesKnownX64Anchor=$true
    # Exactly the source-derived 306-name DEF and 15-TU PG19 recipe from
    # #531. New final-ten source patch only; NEVER invoke the old adapter.
    $defs=Join-Path $build 'pgextwin-exports.def'
    [IO.File]::WriteAllLines($defs,[string[]](@('LIBRARY rum','EXPORTS')+@($pin.source.exports | ForEach-Object {"    $_"})),[Text.Encoding]::ASCII)
    $r.exportDefinition=Fact $defs
    $includeRoots=@('include\server\port\win32_msvc','include\server\port\win32','include\server','include') | ForEach-Object {Join-Path $sdk $_}
    $includes=@((@($includeRoots)+@($src,(Join-Path $src 'src'))) | ForEach-Object {'/I'+$_})
    $flags=@('/nologo','/O2','/MD','/TC','/std:c17','/W3','/we4013','/we4024','/we4047','/we4133','/DWIN32','/DWIN32_NO_STATUS','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS','/D_CRT_NONSTDC_NO_WARNINGS')
    $stage='SOURCE_COMPILE'
    $rows=[System.Collections.Generic.List[object]]::new();$objects=[System.Collections.Generic.List[string]]::new()
    $r.compile=[ordered]@{declared=15;passed=0;flags=$flags;includeOrder=@('include/server/port/win32_msvc','include/server/port/win32','include/server','include','source','source/src');rows=$rows}
    foreach($n in $pin.source.tus){
        $file=Join-Path $src ($n -replace '/','\')
        $obj=Join-Path $build (($n -replace '[/\\]','_') -replace '\.c$','.obj')
        $log=Join-Path $base (($n -replace '[/\\]','_')+'.log')
        $rec=[ordered]@{source=$n;sourceFact=(Fact $file)}
        [void]$rows.Add($rec)
        $spec=if($pin.pg19Compat.stackPostimages.Contains($n)){@{bytes=$pin.pg19Compat.stackPostimages[$n].newBytes;sha256=$pin.pg19Compat.stackPostimages[$n].newSha256}}else{$pin.source.files[$n]}
        if($rec.sourceFact.bytes -ne $spec.bytes -or $rec.sourceFact.sha256 -cne $spec.sha256){throw 'TU input drift'}
        $ec=Invoke-Logged $cl ($flags+@($includes)+@('/c',$file,"/Fo$obj")) $log
        $rec.exit=$ec;$rec.logFact=Fact $log
        $rec.diagnostics=CompilerDiagnosticFacts $log $file $sdk $r.sdk.requiredMembers $pin.abi.fixedImportFunctions
        if($ec -ne 0 -or ![IO.File]::Exists($obj)){throw 'actual RUM TU compile HOLD'}
        $rec.object=Fact $obj;[void]$objects.Add($obj);$r.compile.passed++
    }
    if($r.compile.passed -ne 15 -or $objects.Count -ne 15){throw 'TU count HOLD'}
    $stage='SOURCE_LINK'
    $dll=Join-Path $build 'rum.dll';$imp=Join-Path $sdk 'lib\postgres.lib';$log=Join-Path $base 'link.log'
    $linkArgs=@('/nologo','/DLL','/MACHINE:X64',"/OUT:$dll","/DEF:$defs","/IMPLIB:$(Join-Path $build 'rum.lib')")+@($objects.ToArray())+@($imp)
    $ec=Invoke-Logged $link $linkArgs $log
    $r.link=[ordered]@{exit=$ec;logFact=(Fact $log);importLib=(Fact $imp);diagnostics=(CompilerDiagnosticFacts $log (Join-Path $src 'src\rumget.c') $sdk $r.sdk.requiredMembers $pin.abi.fixedImportFunctions)}
    if($ec -ne 0 -or ![IO.File]::Exists($dll)){throw 'actual RUM DLL link HOLD'}
    $r.link.dll=Fact $dll;$r.sourceProposalCompiled=$true
    $stage='STATIC_EXPORT_IMPORT'
    $pg=Join-Path $sdk 'bin\postgres.exe';$r.dumpbin=[ordered]@{}
    $queries=[ordered]@{rumExports=@('/exports',$dll);rumImports=@('/imports',$dll);rumHeaders=@('/headers',$dll);postgresExports=@('/exports',$pg)}
    $texts=@{}
    foreach($k in $queries.Keys){
        $log=Join-Path $base "$k.log";$ec=Invoke-Logged $dump (@('/nologo')+@($queries[$k])) $log
        $r.dumpbin[$k]=[ordered]@{exit=$ec;logFact=(Fact $log)}
        if($ec -ne 0){throw 'dumpbin HOLD'}
        $texts[$k]=Get-Content -LiteralPath $log -Raw
    }
    $actual=ExportNames $texts.rumExports;$pgExports=ExportNames $texts.postgresExports;$impNames=ImportNames $texts.rumImports
    if($actual.Count -ne 306 -or $impNames.Count -eq 0 -or $texts.rumHeaders -notmatch '(?im)^\s+8664\s+machine\s+\(x64\)' -or
       @($pin.source.exports | Where-Object {!$actual.Contains($_)}).Count -ne 0 -or @($impNames | Where-Object {!$pgExports.Contains($_)}).Count -ne 0){throw 'actual PE gate HOLD'}
    $r.staticPe=[ordered]@{machine='AMD64';exportCount=$actual.Count;postgresImportCount=$impNames.Count;postgresExportCount=$pgExports.Count;missingPostgresSymbols=0}
    $stage='TOOLCHAIN_REHASH'
    $r.toolchainRehashCount=0
    foreach($item in @(@{path=$cl;fact=$r.toolchain.cl},@{path=$link;fact=$r.toolchain.link},@{path=$dump;fact=$r.toolchain.dumpbin})){
        $f=Fact $item.path;if($f.bytes -ne $item.fact.bytes -or $f.sha256 -cne $item.fact.sha256){throw 'toolchain drift'}
        $r.toolchainRehashCount++
    }
    # Only the unsigned diagnostic package is prepared for the subsequent
    # isolated canary. No SQL, DB or extension DLL load in this job.
    $stage='DIAGNOSTIC_PACKAGE'
    Save
    $ec=Invoke-Logged 'python.exe' @((Join-Path $root 'ci/rebuild.py'),'package',$base,$receipt) (Join-Path $base 'package.log')
    $r=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json -AsHashtable
    if($ec -ne 0 -or $r.packageStatus -cne 'PASS_DIAGNOSTIC_PACKAGE_STATIC'){throw 'package HOLD'}
    foreach($n in $pin.canonicalOutput){
        $p=Join-Path (Join-Path $base 'package') $n;$target=Join-Path $out $n
        $f=Fact $p;$expected=$r.package.files[$n]
        if($f.bytes -ne $expected.bytes -or $f.sha256 -cne $expected.sha256){throw 'package output drift'}
        [IO.File]::Copy($p,$target,$false)
        $f=Fact $target;if($f.bytes -ne $expected.bytes -or $f.sha256 -cne $expected.sha256){throw 'package handoff drift'}
    }
    $r.status='PASS_TARGET_REBUILD_STATIC_ONLY';$r.phase='COMPLETE_STATIC_ONLY';$r.newBuildClosure='BUILT_STATIC_ONLY_RUNTIME_HOLD';$ok=$true
}catch{
    if($stage -cne 'TARGET_INPUTS' -and $stage -cne 'DIAGNOSTIC_PACKAGE'){$r.phase=$stage}
    $r.status='HOLD_NOT_RUN';$r.failureType=$_.Exception.GetType().Name
}finally{
    Clear-InputTokens
    if($owned){
        try{Remove-Item -LiteralPath $base -Recurse -Force -ErrorAction Stop}catch{$ok=$false;$r.phase='CLEANUP';$r.status='HOLD_NOT_RUN'}
        $r.cleanupSafe=!(Test-Path -LiteralPath $base)
        if(!$r.cleanupSafe){$ok=$false;$r.phase='CLEANUP';$r.status='HOLD_NOT_RUN'}
    }
    if(!$ok -and $receipt -and (Test-Path -LiteralPath $out)){
        # No partial native package is exposed after failure.
        foreach($f in @(Get-ChildItem -LiteralPath $out -File | Where-Object {$_.Name -cne 'readback.json'})){
            try{Remove-Item -LiteralPath $f.FullName -Force -ErrorAction Stop}catch{$r.cleanupSafe=$false}
        }
        if(@(Get-ChildItem -LiteralPath $out -File | Where-Object {$_.Name -cne 'readback.json'}).Count -ne 0){$r.cleanupSafe=$false}
        $r.newBuildClosure='HOLD_NOT_RUN'
    }
    if($receipt -and (Test-Path -LiteralPath $out)){Save}
}
if(!$ok){throw 'RUM diagnostic build HOLD; inspect bounded receipt only'}
