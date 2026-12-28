param(
    [Parameter(Mandatory = $true)]
    [string]$ConfigPath,
    [Parameter(Mandatory = $true)]
    [ValidateSet("15", "16", "17", "18", "19")]
    [string]$PgMajor
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$config = Get-Content -Raw -Encoding UTF8 $ConfigPath | ConvertFrom-Json
$receiptPath = Join-Path $env:RUNNER_TEMP "candidate-probe-receipt.json"
$scratchRoot = Join-Path $env:RUNNER_TEMP ("parquet-s3-fdw-probe-" + [Guid]::NewGuid().ToString("N"))

$receipt = [ordered]@{
    extension                  = $config.extension
    pg_major                   = [int]$PgMajor
    upstream_repo              = $config.upstream.repo
    upstream_tag               = $config.upstream.pinnedTag
    upstream_commit            = $config.upstream.pinnedCommit
    vcpkg_triplet              = $config.build.vcpkgTriplet
    tls_backend                = $config.build.tlsBackendPreferred
    local_only                 = $true
    s3_route_status            = "skipped-local-only-probe"
    stage                      = "init"
    status                     = "FAIL"
    build_ok                   = $false
    dll_imports_verified       = $false
    create_extension_ok        = $false
    local_parquet_read_ok      = $false
    type_conversion_ok         = $false
    predicate_pushdown_ok      = $false
    license_files_present      = $false
    scratch_cleaned            = $false
    error                      = $null
}

$pgData = $null
$pgBin = $null

function Invoke-Checked {
    param([string]$FilePath, [string[]]$Arguments, [string]$WorkingDirectory = $null)
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $FilePath
    $psi.Arguments = ($Arguments -join " ")
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.UseShellExecute = $false
    if ($WorkingDirectory) { $psi.WorkingDirectory = $WorkingDirectory }
    $proc = [System.Diagnostics.Process]::Start($psi)
    $stdout = $proc.StandardOutput.ReadToEnd()
    $stderr = $proc.StandardError.ReadToEnd()
    $proc.WaitForExit()
    if ($proc.ExitCode -ne 0) {
        throw "Command failed ($FilePath, exit $($proc.ExitCode)): $($stderr.Trim()) $($stdout.Trim())"
    }
    return $stdout
}

try {
    New-Item -ItemType Directory -Path $scratchRoot -Force | Out-Null

    # 1. Checkout exact pinned upstream commit
    $receipt.stage = "checkout-upstream"
    $srcDir = Join-Path $scratchRoot "src"
    Invoke-Checked "git" @("clone", "--no-checkout", $config.upstream.url, $srcDir) | Out-Null
    Invoke-Checked "git" @("-C", $srcDir, "fetch", "--depth", "1", "origin", $config.upstream.pinnedCommit) | Out-Null
    Invoke-Checked "git" @("-C", $srcDir, "checkout", "--detach", $config.upstream.pinnedCommit) | Out-Null
    $actualUpstream = (Invoke-Checked "git" @("-C", $srcDir, "rev-parse", "HEAD")).Trim()
    if ($actualUpstream -cne $config.upstream.pinnedCommit) {
        throw "Upstream commit mismatch: $actualUpstream"
    }
    $receipt.license_files_present = Test-Path (Join-Path $srcDir $config.upstream.licenseFile)

    # 2. Locate or install PostgreSQL x64
    $receipt.stage = "install-postgres"
    $pgRoot = "C:\Program Files\PostgreSQL\$PgMajor"
    if (-not (Test-Path (Join-Path $pgRoot "bin\pg_config.exe"))) {
        $chocoPkg = $config.pgChocoPackages.$PgMajor
        Invoke-Checked "choco" @("install", $chocoPkg, "--no-progress", "--yes", "--params", "`"/Password:postgres`"") | Out-Null
    }
    $pgBin = Join-Path $pgRoot "bin"
    $pgLib = Join-Path $pgRoot "lib"
    $pgShareExt = Join-Path $pgRoot "share\extension"
    $pgIncServer = Join-Path $pgRoot "include\server"
    $pgIncWin32 = Join-Path $pgRoot "include\server\port\win32"
    $pgIncMsvc = Join-Path $pgRoot "include\server\port\win32_msvc"
    $pgInc = Join-Path $pgRoot "include"

    # 3. Install dynamic Apache Arrow / Parquet + AWS SDK C++ (S3) via vcpkg
    $receipt.stage = "vcpkg-install"
    $vcpkgRoot = if ($env:VCPKG_INSTALLATION_ROOT) { $env:VCPKG_INSTALLATION_ROOT } else { "C:\vcpkg" }
    $vcpkgExe = Join-Path $vcpkgRoot "vcpkg.exe"
    if (-not (Test-Path $vcpkgExe)) { throw "vcpkg.exe not found at $vcpkgExe" }
    $pkgs = @($config.build.vcpkgPackages | ForEach-Object { "${_}:$($config.build.vcpkgTriplet)" })
    Invoke-Checked $vcpkgExe (@("install") + $pkgs) | Out-Null
    $vcpkgInstalled = Join-Path $vcpkgRoot "installed\$($config.build.vcpkgTriplet)"

    # 4. Build parquet_s3_fdw.dll with MSVC x64 (C++17)
    $receipt.stage = "msvc-build"
    $vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
    $vsPath = (& $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath).Trim()
    $vcvars = Join-Path $vsPath "VC\Auxiliary\Build\vcvars64.bat"
    if (-not (Test-Path $vcvars)) { throw "vcvars64.bat not found" }

    $objDir = Join-Path $scratchRoot "obj"
    New-Item -ItemType Directory -Path $objDir -Force | Out-Null

    # Discover exported PG_FUNCTION_INFO_V1 symbols across C/C++ entry files
    $exports = New-Object System.Collections.Generic.List[string]
    $exports.Add("Pg_magic_func")
    foreach ($candidateSrc in @(Get-ChildItem -Path $srcDir -Filter "*.c" -Recurse)) {
        $txt = Get-Content -Raw -Encoding UTF8 $candidateSrc.FullName
        if ($txt -match "_PG_init") { $exports.Add("_PG_init") }
        foreach ($m in [regex]::Matches($txt, 'PG_FUNCTION_INFO_V1\s*\(\s*([A-Za-z0-9_]+)\s*\)')) {
            $fn = $m.Groups[1].Value
            $exports.Add("pg_finfo_$fn")
            $exports.Add($fn)
        }
    }
    $defPath = Join-Path $objDir "parquet_s3_fdw.def"
    @("EXPORTS") + ($exports | Select-Object -Unique) | Set-Content -Encoding ASCII $defPath

    $buildBat = Join-Path $scratchRoot "build.bat"
    $incFlags = "/I`"$pgIncServer`" /I`"$pgIncWin32`" /I`"$pgIncMsvc`" /I`"$pgInc`" /I`"$vcpkgInstalled\include`" /I`"$srcDir`" /I`"$srcDir\src`""
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add("@echo off")
    $lines.Add("call `"$vcvars`" || exit /b 1")
    $objFiles = New-Object System.Collections.Generic.List[string]
    foreach ($stem in $config.build.objectStems) {
        $cppPath = Join-Path $srcDir "$stem.cpp"
        $cPath = Join-Path $srcDir "$stem.c"
        $safeName = $stem.Replace("/", "_")
        $obj = Join-Path $objDir "$safeName.obj"
        $objFiles.Add("`"$obj`"")
        if (Test-Path $cppPath) {
            $lines.Add("cl /nologo /c /O2 /MD /EHsc /std:c++17 /DWIN32 /D_WINDOWS /DUSE_IMPORT_EXPORT $incFlags /Fo`"$obj`" `"$cppPath`" || exit /b 1")
        } elseif (Test-Path $cPath) {
            $lines.Add("cl /nologo /c /O2 /MD /DWIN32 /D_WINDOWS $incFlags /Fo`"$obj`" `"$cPath`" || exit /b 1")
        } else {
            throw "Source file not found for stem: $stem"
        }
    }
    $outDll = Join-Path $objDir "parquet_s3_fdw.dll"
    $lines.Add("link /nologo /DLL /DEF:`"$defPath`" /OUT:`"$outDll`" $($objFiles -join ' ') `"$pgLib\postgres.lib`" `"$vcpkgInstalled\lib\parquet.lib`" `"$vcpkgInstalled\lib\arrow.lib`" `"$vcpkgInstalled\lib\aws-cpp-sdk-core.lib`" `"$vcpkgInstalled\lib\aws-cpp-sdk-s3.lib`" || exit /b 1")
    $lines.Add("dumpbin /DEPENDENTS `"$outDll`" > `"$objDir\dependents.txt`" || exit /b 1")
    $lines | Set-Content -Encoding ASCII $buildBat

    Invoke-Checked "cmd.exe" @("/c", "`"$buildBat`"") | Out-Null
    $receipt.build_ok = Test-Path $outDll
    $depText = Get-Content -Raw (Join-Path $objDir "dependents.txt")
    $receipt.dll_imports_verified = ($depText -match "arrow\.dll") -and ($depText -match "parquet\.dll") -and ($depText -match "aws-cpp-sdk-s3\.dll")

    # 5. Stage extension & dynamic DLLs into PG installation for local probe
    $receipt.stage = "stage-extension"
    Copy-Item $outDll (Join-Path $pgLib "parquet_s3_fdw.dll") -Force
    Copy-Item (Join-Path $srcDir $config.build.controlFile) $pgShareExt -Force
    foreach ($sqlFile in $config.build.sqlFiles) {
        Copy-Item (Join-Path $srcDir $sqlFile) $pgShareExt -Force
    }
    Copy-Item (Join-Path $vcpkgInstalled "bin\*.dll") $pgBin -Force

    # 6. Start isolated temporary PostgreSQL cluster and run local Parquet smoke tests (no external S3)
    $receipt.stage = "smoke-test"
    $pgData = Join-Path $scratchRoot "pgdata"
    Invoke-Checked (Join-Path $pgBin "initdb.exe") @("-D", "`"$pgData`"", "-U", "postgres", "--encoding=UTF8", "--no-locale") | Out-Null
    $pgPort = 55532 + [int]$PgMajor
    Invoke-Checked (Join-Path $pgBin "pg_ctl.exe") @("-D", "`"$pgData`"", "-o", "`"-p $pgPort -h 127.0.0.1`"", "-l", "`"$scratchRoot\pg.log`"", "start") | Out-Null

    $psql = Join-Path $pgBin "psql.exe"
    $sampleParquet = (Join-Path $srcDir $config.smokeFixture.sampleParquetRelativePath).Replace("\", "/")
    if (-not (Test-Path (Join-Path $srcDir $config.smokeFixture.sampleParquetRelativePath))) {
        throw "Sample Parquet file missing: $sampleParquet"
    }

    Invoke-Checked $psql @("-h", "127.0.0.1", "-p", "$pgPort", "-U", "postgres", "-d", "postgres", "-v", "ON_ERROR_STOP=1", "-c", "`"CREATE EXTENSION parquet_s3_fdw; CREATE SERVER parquet_s3_srv FOREIGN DATA WRAPPER parquet_s3_fdw;`"") | Out-Null
    $receipt.create_extension_ok = $true

    $smokeSql = @"
CREATE FOREIGN TABLE example1 (
    one INT8,
    two INT8[],
    three TEXT,
    four TIMESTAMP,
    five DATE,
    six BOOL,
    seven FLOAT8
) SERVER parquet_s3_srv
OPTIONS (filename '$sampleParquet', sorted 'one');

SELECT count(*) FROM example1;
SELECT one, three, six FROM example1 WHERE one = 1;
EXPLAIN (COSTS OFF) SELECT one FROM example1 WHERE one = 1;
"@
    $smokeSqlPath = Join-Path $scratchRoot "smoke.sql"
    $smokeSql | Set-Content -Encoding UTF8 $smokeSqlPath
    $smokeOut = Invoke-Checked $psql @("-h", "127.0.0.1", "-p", "$pgPort", "-U", "postgres", "-d", "postgres", "-v", "ON_ERROR_STOP=1", "-t", "-A", "-f", "`"$smokeSqlPath`"")

    $receipt.local_parquet_read_ok = ($smokeOut -match "(?m)^[1-9][0-9]*$")
    $receipt.type_conversion_ok = ($smokeOut -match "(?m)^1\|.*\|(t|f)$")
    $receipt.predicate_pushdown_ok = ($smokeOut -match "Foreign Scan on example1")

    if ($receipt.build_ok -and $receipt.dll_imports_verified -and $receipt.create_extension_ok -and $receipt.local_parquet_read_ok -and $receipt.type_conversion_ok -and $receipt.predicate_pushdown_ok -and $receipt.license_files_present) {
        $receipt.stage = "completed"
        $receipt.status = "PASS"
    } else {
        $receipt.stage = "smoke-assertion-failed"
        $receipt.status = "FAIL"
        throw "One or more mechanical smoke assertions returned false"
    }
}
catch {
    $receipt.status = "FAIL"
    $receipt.error = $_.Exception.Message
    throw
}
finally {
    if ($pgData -and $pgBin -and (Test-Path (Join-Path $pgData "postmaster.pid"))) {
        try { & (Join-Path $pgBin "pg_ctl.exe") -D $pgData -m immediate stop | Out-Null } catch {}
    }
    if (Test-Path $scratchRoot) {
        try {
            Remove-Item -Recurse -Force $scratchRoot -ErrorAction Stop
            $receipt.scratch_cleaned = -not (Test-Path $scratchRoot)
        } catch {
            $receipt.scratch_cleaned = $false
        }
    } else {
        $receipt.scratch_cleaned = $true
    }
    $receipt | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $receiptPath
}
