Set-StrictMode -Version Latest
function ConvertTo-FdwDrivePath([string]$Value) {
  if ($Value -notmatch '^[A-Za-z]:[\\/][^\\/]') { throw 'DENIED: path is not a local drive absolute path' }
  $Parts = $Value.Substring(3) -split '[\\/]'
  foreach ($Part in $Parts) {
    if (!$Part -or $Part -in '.','..' -or $Part.TrimEnd(' ','.') -cne $Part -or
        $Part -match '[:*?<>|"\x00-\x1f]') { throw 'DENIED: noncanonical module path' }
  }
  return ($Value.Replace('/','\')).ToLowerInvariant()
}
function Assert-FdwOwnedSnapshot {
  param([int] $ExpectedId, [UInt64] $ExpectedCreation,
        [string] $ExpectedPath, [string] $ExpectedSha,
        [hashtable] $Observed)
  if ($ExpectedId -le 0 -or $Observed.id -ne $ExpectedId -or
      $ExpectedCreation -eq 0 -or $Observed.creation -ne $ExpectedCreation) {
    throw 'DENIED: child identity mismatch'
  }
  if ($ExpectedSha -notmatch '^[0-9a-fA-F]{64}$' -or @($Observed.modules).Count -ne 1) {
    throw 'DENIED: missing/duplicate module or invalid digest pin'
  }
  $Found = @($Observed.modules)[0]
  if ((ConvertTo-FdwDrivePath $Found.path) -cne (ConvertTo-FdwDrivePath $ExpectedPath)) {
    throw 'DENIED: loaded absolute path mismatch'
  }
  if ($ExpectedSha -ine $Found.sha256) { throw 'DENIED: loaded file SHA mismatch' }
}
function Test-FdwSyntheticIdentity {
  $D = 'a' * 64
  $Path = 'C:\private\pgw_fdw_marker.dll'
  function Check ([hashtable] $Data, [bool] $Wanted) {
    $Passed = $true
    try { Assert-FdwOwnedSnapshot 55 200 $Path $D $Data }
    catch { $Passed = $false }
    if ($Passed -ne $Wanted) { throw 'DENIED: synthetic identity test failed' }
  }
  $Row = @{path=$Path;sha256=$D}
  Check @{id=55;creation=200;modules=@($Row)} $true
  Check @{id=55;creation=200;modules=@(@{path='c:/PRIVATE/pgw_fdw_marker.dll';sha256=$D})} $true
  Check @{id=56;creation=200;modules=@($Row)} $false
  Check @{id=55;creation=201;modules=@($Row)} $false
  Check @{id=55;creation=200;modules=@()} $false
  Check @{id=55;creation=200;modules=@($Row,$Row)} $false
  Check @{id=55;creation=200;modules=@(@{path='C:\other\pgw_fdw_marker.dll';sha256=$D})} $false
  Check @{id=55;creation=200;modules=@(@{path=$Path;sha256=('b'*64)})} $false
  Check @{id=55;creation=200;modules=@(@{path='\\other\public\pgw_fdw_marker.dll';sha256=$D})} $false
  Check @{id=55;creation=200;modules=@(@{path='C:\private\..\private\pgw_fdw_marker.dll';sha256=$D})} $false
  return 'FDW_IDENTITY_SYNTHETIC=10/10'
}
