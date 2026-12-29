[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PgRoot,[Parameter(Mandatory=$true)][string]$UpstreamDir,[Parameter(Mandatory=$true)][string]$BuildOutputDir,[Parameter(Mandatory=$true)][int]$PostgreSqlMajor)
if ($PostgreSqlMajor -ne 18) { throw 'Fixed PG18 candidate required' }
if ((& git -C $UpstreamDir rev-parse HEAD).Trim() -cne '094d10827d4626d0139ab296905fdada8ebe5b74' -or $LASTEXITCODE -ne 0) { throw 'Upstream pin mismatch' }
if ((& git -C (Join-Path $UpstreamDir 'deps/v8-cmake') rev-parse HEAD).Trim() -cne '90d6634d820af06f14c642a9ef3a7bfa7ab4667a' -or $LASTEXITCODE -ne 0) { throw 'V8 source pin mismatch' }
$ErrorActionPreference = 'Continue'
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
$envDump = cmd /c "`"$vs\VC\Auxiliary\Build\vcvars64.bat`" >nul 2>&1 && set"
foreach ($line in $envDump) {
  if ($line -match '^([^=]+)=(.*)$') { Set-Item -Path "Env:$($matches[1])" -Value $matches[2] }
}
$pg=$PgRoot
$up=$UpstreamDir
$bld=Join-Path (Split-Path -Parent $UpstreamDir) 'build-v8'
$out=Join-Path $BuildOutputDir 'work'
New-Item -ItemType Directory -Path $out | Out-Null
(Get-Content "$up\plv8_config.h.in" -Raw) -replace '#undef PLV8_VERSION','#define PLV8_VERSION "3.2.5"' |
  Set-Content "$up\plv8_config.h" -Encoding ascii
# C++ compatibility patches to the EDB headers (candidate-local,
# same spirit as upstream's old windows/generic-msvc.h.patch):
# cast Interlocked64 args, and skip PG's struct stat redefinition
# when UCRT already defined it via V8 headers.
$gm = "$pg\include\server\port\atomics\generic-msvc.h"
(Get-Content $gm -Raw) `
  -replace '_InterlockedCompareExchange64\(&ptr->value','_InterlockedCompareExchange64((volatile __int64 *)&ptr->value' `
  -replace '_InterlockedExchange64\(&ptr->value','_InterlockedExchange64((volatile __int64 *)&ptr->value' `
  -replace '_InterlockedExchangeAdd64\(&ptr->value','_InterlockedExchangeAdd64((volatile __int64 *)&ptr->value' |
  Set-Content $gm -Encoding ascii
$wp = "$pg\include\server\port\win32_port.h"
(Get-Content $wp -Raw) `
  -replace '(?m)^struct stat\t+\/\* This should match struct __stat64 \*\/',"#ifndef __cplusplus`nstruct stat`t`t`t`t`t`t`t/* This should match struct __stat64 */" `
  -replace '(?m)^\};\r?\n\r?\nextern int\t_pgfstat64',"};`n#endif`n`nextern int`t_pgfstat64" |
  Set-Content $wp -Encoding ascii
Select-String -Path $gm -Pattern 'Interlocked.*64\(' | Out-Host
Select-String -Path $wp -Pattern '__cplusplus|struct stat' | Out-Host
# VLA in GetJsonbValue is a GNU extension; use heap buffer under MSVC
$pt = "$up\plv8_type.cc"
(Get-Content $pt -Raw) `
  -replace 'char t\[ scalarVal->val\.string\.len \+ 1 \];','char *t = (char *) palloc(scalarVal->val.string.len + 1);' |
  Set-Content $pt -Encoding ascii
Select-String -Path $pt -Pattern 'palloc\(scalarVal' | Out-Host
$incs = @('include/server/port/win32_msvc','include/server/port/win32','include/server','include') |
        ForEach-Object { '/I' + (Join-Path $pg $_) }
$incs += "/I$up"
$incs += "/I$up\deps\v8-cmake\v8\include"
$defs = @('/DWIN32','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS','/DNOMINMAX',
          '/DJSONB_DIRECT_CONVERSION','/DV8_ENABLE_WEBASSEMBLY',
          '/DV8_ADVANCED_BIGINT_ALGORITHMS','/DV8_ENABLE_WASM_SIMD256_REVEC',
          '/DV8_ENABLE_SYSTEM_INSTRUMENTATION','/DX86_WINDOWS','/D_WIN32_WINNT=0x0602',
          '/DV8_HAVE_TARGET_OS','/DV8_TARGET_OS_WIN','/DV8_TARGET_ARCH_X64',
          '/DV8_OS_WIN_X64','/DV8_CONCURRENT_MARKING','/DV8_OS_WIN32')
$srcs = @('plv8.cc','plv8_type.cc','plv8_func.cc','plv8_param.cc','plv8_allocator.cc','plv8_guc.cc')
$objs = @(); $failed = @()
foreach ($s in $srcs) {
  $obj = Join-Path $out ([IO.Path]::GetFileNameWithoutExtension($s) + '.obj')
  $text = & cl.exe /nologo /O2 /MD /EHsc /GR- /std:c++20 /W1 @defs @incs /c "$up\$s" "/Fo$obj" 2>&1 | Out-String
  if ($LASTEXITCODE -ne 0) {
    Write-Host "COMPILE_FAIL $s"; Write-Host $text; $failed += $s
  } else { $objs += $obj; Write-Host "COMPILE_OK $s" }
}
if ($failed.Count -gt 0) { throw "compile failures: $($failed -join ', ')" }
$exports = @('Pg_magic_func','_PG_init')
foreach ($s in $srcs) {
  Select-String -Path "$up\$s" -Pattern 'PG_FUNCTION_INFO_V1\((\w+)\)' -AllMatches |
    ForEach-Object { $_.Matches | ForEach-Object {
      $exports += $_.Groups[1].Value; $exports += ('pg_finfo_' + $_.Groups[1].Value) } }
}
$exports = $exports | Sort-Object -Unique
@('LIBRARY plv8-3.2.5','EXPORTS') + @($exports | ForEach-Object { "  $_" }) |
  Set-Content -LiteralPath "$out\plv8.def" -Encoding ascii
$v8libs = @('v8_base_without_compiler','v8_compiler','v8_snapshot','v8_inspector',
            'v8_libplatform','v8_base_without_compiler','v8_libsampler',
            'v8_torque_generated','v8_libbase') |
          ForEach-Object { "$bld\$_.lib" }
foreach ($l in $v8libs) { if (-not (Test-Path $l)) { throw "missing V8 lib $l" } }
& link.exe /nologo /DLL /MACHINE:X64 "/DEF:$out\plv8.def" "/OUT:$out\plv8-3.2.5.dll" `
  @objs @v8libs "$pg\lib\postgres.lib" ws2_32.lib winmm.lib dbghelp.lib advapi32.lib 2>&1 | Out-Host
if ($LASTEXITCODE -ne 0) { throw "DLL link failed ($LASTEXITCODE)" }
Get-Item "$out\plv8-3.2.5.dll" | Select-Object Name,Length | Format-Table | Out-Host
Write-Host 'DLL_LINK_OK'
$release=Join-Path $BuildOutputDir 'Release'
New-Item -ItemType Directory -Path (Join-Path $release 'lib'),(Join-Path $release 'share/extension') | Out-Null
Copy-Item "$out\plv8-3.2.5.dll" (Join-Path $release 'lib/plv8-3.2.5.dll')
$deps=(& dumpbin.exe /DEPENDENTS "$out\plv8-3.2.5.dll" | Out-String)
if ($LASTEXITCODE -ne 0 -or $deps -match '(?im)^\s*(?:v8[^\r\n]*|icu[^\r\n]*)\.dll\s*$') { throw 'Unexpected dynamic V8/ICU dependency' }
(Get-Content "$up\plv8.control.common" -Raw) -replace '@PLV8_VERSION@','3.2.5' |
  Set-Content "$release\share\extension\plv8.control" -Encoding ascii
# plv8--3.2.5.sql from plv8.sql.common: evaluate its fixed
# preprocessor conditionals for PG18 (VERSION_NUM >= 90100, LANG_plv8)
$lines = Get-Content "$up\plv8.sql.common"
$keep = @(); $skip = $false
foreach ($line in $lines) {
  if ($line -match '^#if PG_VERSION_NUM < 90100') { $skip = $true; continue }
  if ($line -match '^#(if|ifdef|include)') { continue }
  if ($line -match '^#endif') { $skip = $false; continue }
  if (-not $skip) { $keep += $line }
}
($keep -join "`n") -replace '@LANG_NAME@','plv8' -replace '@PLV8_VERSION@','3.2.5' |
  Set-Content "$release\share\extension\plv8--3.2.5.sql" -Encoding ascii
Get-Content "$release\share\extension\plv8--3.2.5.sql" | Out-Host
Write-Host 'INSTALL_FILES_OK'

$ErrorActionPreference='Stop'
Write-Output 'PLV8_CENTRAL_ADAPTER_PASS'
