Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if (!$IsWindows -or ![Environment]::Is64BitProcess -or $env:RUNNER_OS -cne 'Windows') {
  throw 'DENIED: this diagnostic requires the standard Windows x64 job'
}
. (Join-Path $PSScriptRoot 'identity.ps1')
Test-FdwSyntheticIdentity
$VsWhere = Join-Path ([Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) 'Microsoft Visual Studio\Installer\vswhere.exe'
$Vs = @(& $VsWhere -latest -products '*' -version '[17.0,18.0)' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath)
if ($LASTEXITCODE -ne 0 -or $Vs.Count -ne 1 -or !(Test-Path -LiteralPath $Vs[0])) {
  throw 'DENIED: not exactly one VS2022 x64 instance'
}
$VsDev = Join-Path $Vs[0] 'Common7\Tools\VsDevCmd.bat'
$VctFile = Join-Path $Vs[0] 'VC\Auxiliary\Build\Microsoft.VCToolsVersion.default.txt'
$Vct = (Get-Content -LiteralPath $VctFile -Raw).Trim()
if ($Vct -notmatch '^14\.[0-9]{2}\.[0-9]+$') { throw 'DENIED: unsupported x64 VCTools selection' }
$Cl = Join-Path $Vs[0] "VC\Tools\MSVC\$Vct\bin\Hostx64\x64\cl.exe"
$CompilerHash = (Get-FileHash -LiteralPath $Cl -Algorithm SHA256).Hash.ToLowerInvariant()
foreach ($N in 'CL','_CL_','LINK','_LINK_') {
  if ([Environment]::GetEnvironmentVariable($N)) { throw "DENIED: unexpected inherited build arg $N" }
}
$TempParent = Get-Item -LiteralPath $env:RUNNER_TEMP -Force
if (!$TempParent.PSIsContainer -or ($TempParent.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
  throw 'DENIED: runner temp must be an ordinary directory'
}
$Work = Join-Path $TempParent.FullName ('fdw-own-module-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $Work | Out-Null
$Dll = Join-Path $Work 'pgw_fdw_marker.dll'
$Exe = Join-Path $Work 'pgw_fdw_owned_host.exe'
$InputDll = Join-Path $PSScriptRoot 'owned.dll.c'
$InputExe = Join-Path $PSScriptRoot 'owned-host.c'
$CmdFile = Join-Path $Work 'build-owned-only.cmd'
$Lines = @(
  '@echo off',
  ('call "{0}" -arch=amd64 -host_arch=amd64 -vcvars_ver={1} >nul' -f $VsDev,$Vct),
  'if errorlevel 1 exit /b 1',
  ('"{0}" /nologo /W4 /WX /utf-8 /MT /LD /Fo"{1}" /Fe"{2}" "{3}"' -f $Cl,(Join-Path $Work 'marker.obj'),$Dll,$InputDll),
  'if errorlevel 1 exit /b 2',
  ('"{0}" /nologo /W4 /WX /utf-8 /MT /Fo"{1}" /Fe"{2}" "{3}"' -f $Cl,(Join-Path $Work 'host.obj'),$Exe,$InputExe),
  'if errorlevel 1 exit /b 3'
)
$Lines | Set-Content -LiteralPath $CmdFile -Encoding ascii
Push-Location $Work
try { & (Join-Path $env:SystemRoot 'System32\cmd.exe') /d /c build-owned-only.cmd
  if ($LASTEXITCODE -ne 0) { throw "DENIED: local MSVC compile failed $LASTEXITCODE" }
} finally { Pop-Location }
foreach ($Image in $Dll,$Exe) {
  $FileBytes = [IO.File]::ReadAllBytes($Image)
  if ($FileBytes.Length -lt 128) { throw 'DENIED: truncated image' }
  $Off = [BitConverter]::ToInt32($FileBytes,0x3c)
  if ($Off -lt 64 -or $Off -gt ($FileBytes.Length-26) -or
      [BitConverter]::ToUInt16($FileBytes,0) -ne 0x5a4d -or
      [BitConverter]::ToUInt32($FileBytes,$Off) -ne 0x00004550 -or
      [BitConverter]::ToUInt16($FileBytes,$Off+4) -ne 0x8664 -or
      [BitConverter]::ToUInt16($FileBytes,$Off+24) -ne 0x20b) { throw 'DENIED: non-AMD64 output image' }
}
$Expected = (Get-FileHash -LiteralPath $Dll -Algorithm SHA256).Hash.ToLowerInvariant()
$ExeHash = (Get-FileHash -LiteralPath $Exe -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Output "OWNED_TEST_IMAGE_PINS exe_sha256=$ExeHash dll_sha256=$Expected"
$Start = [Diagnostics.ProcessStartInfo]::new()
$Start.FileName = $Exe
$Start.ArgumentList.Add($Dll)
$Start.WorkingDirectory = $Work
$Start.UseShellExecute = $false
$Start.RedirectStandardInput = $true
$Start.RedirectStandardOutput = $true
$Start.CreateNoWindow = $true
$Child = [Diagnostics.Process]::Start($Start)
try {
  $Line = $Child.StandardOutput.ReadLineAsync()
  if (!$Line.Wait(8000)) { throw 'DENIED: no native child ready readback' }
  if ($null -eq $Line.Result) { throw 'DENIED: native child returned no ready data' }
  $Ready = [regex]::Match($Line.Result, '^READY\|([0-9]+)\|([0-9]+)\|8664$')
  if (!$Ready.Success) { throw 'DENIED: native child did not load the pinned test image' }
  $ExpectedId = [int]$Ready.Groups[1].Value
  $ExpectedCreate = [UInt64]$Ready.Groups[2].Value
  if ($Child.Id -ne $ExpectedId) { throw 'DENIED: ProcessStartInfo child mismatch' }
  for ($Take=1; $Take -le 2; $Take++) {
    $StageProcess = Get-Process -Id $ExpectedId -ErrorAction Stop
    try {
      $Observed = @{
        id=$StageProcess.Id
        creation=[UInt64]$StageProcess.StartTime.ToUniversalTime().ToFileTimeUtc()
        modules=@($StageProcess.Modules | Where-Object ModuleName -ieq 'pgw_fdw_marker.dll' | ForEach-Object {
          @{path=$_.FileName;sha256=((Get-FileHash -Algorithm SHA256 -LiteralPath $_.FileName).Hash.ToLowerInvariant())}
        })
      }
      Assert-FdwOwnedSnapshot $ExpectedId $ExpectedCreate $Dll $Expected $Observed
      Write-Output "FDW_OWNED_SNAPSHOT_OK take=$Take child=$ExpectedId create=$ExpectedCreate sha256=$Expected absolute_path=$($Observed.modules[0].path)"
    } finally { $StageProcess.Dispose() }
  }
  $Child.StandardInput.WriteLine('Q')
  $Child.StandardInput.Flush()
  $Finish = $Child.StandardOutput.ReadLineAsync()
  if (!$Finish.Wait(8000) -or $Finish.Result -cne 'OWNED_UNLOAD_OK' -or
      !$Child.WaitForExit(8000) -or $Child.ExitCode -ne 0) { throw 'DENIED: child unload/exit not demonstrated' }
  Write-Output "LOCAL_MSVC_VCTOOLS=$Vct compiler_sha256=$CompilerHash"
  Write-Output 'FDW_WIN_OWNED_IMAGE_DIAGNOSTIC_OK snapshots=2 fake_validation_cases=10 windows_product=NOT_RUN postgres=NOT_RUN tls=NOT_RUN vendor_originals=0'
} finally {
  if (!$Child.HasExited) {
    try { $Child.Kill() } catch [InvalidOperationException] {}
    [void]$Child.WaitForExit(3000)
  }
  $Child.Dispose()
}
