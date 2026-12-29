# Run on a disposable tree after applying candidate.patch. Does not install or execute packages.
param([Parameter(Mandatory=$true)][string]$BuildRoot)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
. (Join-Path $BuildRoot 'scripts/windows-package.ps1')
$root=[IO.Directory]::CreateTempSubdirectory('statsinfo-map-tests-').FullName
$checks=0
function Write-Pe([string]$Path,[UInt16]$Machine,[bool]$Dll) {
    $bytes=[byte[]]::new(256)
    [BitConverter]::GetBytes([UInt16]0x5a4d).CopyTo($bytes,0)
    [BitConverter]::GetBytes([UInt32]64).CopyTo($bytes,0x3c)
    [BitConverter]::GetBytes([UInt32]0x4550).CopyTo($bytes,64)
    [BitConverter]::GetBytes($Machine).CopyTo($bytes,68)
    [BitConverter]::GetBytes([UInt16]112).CopyTo($bytes,84)
    $flags=if ($Dll) {[UInt16]0x2002} else {[UInt16]2}
    [BitConverter]::GetBytes($flags).CopyTo($bytes,86)
    [BitConverter]::GetBytes([UInt16]0x20b).CopyTo($bytes,88)
    [IO.File]::WriteAllBytes($Path,$bytes)
}
try {
    $build=Join-Path $root 'build'; $up=Join-Path $root 'up'; $lic=Join-Path $root 'lic'
    foreach($d in @($build,$up,$lic)){[void][IO.Directory]::CreateDirectory($d)}
    $mapPath=Join-Path $root 'map.json'
    $commit='add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7'
    $tokens=@{extensionName='pg_statsinfo';architecture='Windows x64';pgMajor=18;version='18.0';upstreamCommit=$commit}
    Write-Pe (Join-Path $build 'pg_statsinfo.dll') 0x8664 $true
    foreach($exe in @('pg_statsinfo.exe','pg_statsinfod.exe')){Write-Pe (Join-Path $build $exe) 0x8664 $false}
    foreach($sql in @('pg_statsinfo.sql','pg_statsrepo.sql','pg_statsrepo_alert.sql','pg_statsinfo--18.0.sql')){[IO.File]::WriteAllText((Join-Path $build $sql),'SELECT 1;')}
    [IO.File]::WriteAllText((Join-Path $lic 'LICENSE'),'synthetic test license')
    $f=Get-Item -LiteralPath (Join-Path $lic 'LICENSE')
    $verified=[pscustomobject]@{schemaVersion=1;upstreamCommit=$commit;licenses=@([pscustomobject]@{repositoryPath='LICENSE';upstreamPath='LICENSE';size=$f.Length;sha256=(Get-FileHash -LiteralPath $f.FullName).Hash.ToLowerInvariant()})}
    [IO.File]::WriteAllText((Join-Path $build 'pg_statsinfo.control'),"default_version = '18.0'")
    $paths=@('lib/pg_statsinfo.dll','bin/pg_statsinfod.exe','bin/pg_statsinfo.exe',
        'share/contrib/pg_statsinfo.sql','share/contrib/pg_statsrepo.sql','share/contrib/pg_statsrepo_alert.sql','share/extension/pg_statsinfo.control','share/extension/pg_statsinfo--18.0.sql')
    $rows=@(foreach($p in $paths){@{source='buildOutput';path=($p.Split('/')[-1]);destination=$p;targets=@('install','zip')}})
    $rows+=@{source='license';path='LICENSE';destination='LICENSE';targets=@('zip')}
    function Resolve-Case($rows,$name='pg_statsinfo',$distribution='dll-sql'){
        $map=@{schemaVersion=1;distribution=$distribution;files=@($rows);packageInfo=@('fixture')}
        $map | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $mapPath -Encoding utf8NoBOM
        $scope=$tokens.Clone();$scope.extensionName=$name
        Resolve-WindowsPackage -MapPath $mapPath -PackagingDir $root -UpstreamDir $up -BuildOutputDir $build -LicenseStage $lic -VerifiedLicenses $verified -Tokens $scope
    }
    function Reject([string]$label,[scriptblock]$block,[string]$message){
        try { $null=& $block } catch { if ($_.Exception.Message -notlike "*$message*"){throw "Unexpected rejection for $label : $($_.Exception.Message)"}; $script:checks++; return }
        throw "Unexpected success: $label"
    }
    $plan=Resolve-Case $rows
    if (@($plan.files | Where-Object {'install' -cin $_.targets}).Count -ne 8 -or @($plan.files | Where-Object {'zip' -cin $_.targets}).Count -ne 9){throw 'Synthetic exact-eight map did not resolve'}
    $script:checks++
    for($i=0;$i -lt 8;$i++){
        $iLocal=$i
        $omit=@(for($j=0;$j -lt $rows.Count;$j++){if($j -ne $iLocal){$rows[$j]}})
        Reject "missing-$i" {Resolve-Case $omit} 'eight exact install/ZIP paths'
    }
    for($i=3;$i -lt 6;$i++){
        $changed=@($rows[$i],$rows[8])
        Reject "foreign-$i" {Resolve-Case $changed 'unrelated' 'dll-only'} 'SQL/control destination must be under'
    }
    $extra=@{source='buildOutput';path='pg_statsinfo.sql';destination='share/contrib/extra.sql';targets=@('install','zip')}
    Reject 'extra' {Resolve-Case ($rows+@($extra))} 'Unexpected pg_statsinfo install path'
    $extra.targets=@('zip')
    Reject 'zip-only-extra' {Resolve-Case ($rows+@($extra))} 'Unexpected pg_statsinfo install path'
    Write-Pe (Join-Path $build 'pg_statsinfo.exe') 0x014c $false
    Reject 'architecture' {Resolve-Case $rows} 'x64 architecture mismatch'
    Write-Pe (Join-Path $build 'pg_statsinfo.exe') 0x8664 $true
    Reject 'dll-as-exe' {Resolve-Case $rows} 'executable kind'
    Write-Pe (Join-Path $build 'pg_statsinfo.exe') 0x8664 $false
    $case=@($rows | ForEach-Object {$_.Clone()});$case[2].destination='bin/PG_STATSINFO.EXE'
    Reject 'case' {Resolve-Case $case} 'Unexpected pg_statsinfo install path'
    Write-Output "STATSINFO_PACKAGE_PLACEMENT_CHECKS $checks/17"
    if ($checks -ne 17){throw 'Fixture count mismatch'}
} finally {
    # Only the fresh directory created above, with synthetic files.
    Remove-Item -LiteralPath $root -Recurse -Force
}
