function Select-FdwOwnedToolchain {
  param([Parameter(Mandatory)][AllowEmptyString()][string]$Json)
  if (!$Json.TrimStart().StartsWith('[')) { throw 'DENIED: msbuild inventory is not a JSON array' }
  $Inventory = ConvertFrom-Json -InputObject $Json -AsHashtable -NoEnumerate -ErrorAction Stop
  if ($Inventory -isnot [Array]) { throw 'DENIED: invalid VS inventory shape' }
  $Choices = @(
    foreach ($Entry in $Inventory) {
      if ($Entry -isnot [System.Collections.IDictionary]) { throw 'DENIED: unexpected VS instance shape' }
      if ($Entry['productId'] -cne 'Microsoft.VisualStudio.Product.Enterprise' -or
          $Entry['isComplete'] -isnot [bool] -or !$Entry['isComplete'] -or
          $Entry['isLaunchable'] -isnot [bool] -or !$Entry['isLaunchable'] -or
          $Entry['isPrerelease'] -isnot [bool] -or $Entry['isPrerelease']) { continue }
      $VersionText = $Entry['installationVersion']
      if ($VersionText -isnot [string] -or $VersionText -cnotmatch '^(17|18)(\.[0-9]{1,6}){3}$') { continue }
      $Version = [version]$VersionText
      if ($Entry['installationPath'] -isnot [string] -or [string]::IsNullOrWhiteSpace($Entry['installationPath'])) {
        throw 'DENIED: incomplete VS install record'
      }
      [pscustomobject]@{ InstallPath=$Entry['installationPath']; Version=$Version }
    }
  )
  if ($Choices.Count -eq 0) { throw 'DENIED: no supported released Enterprise VS17/18 with x64 VC component' }
  $Ordered = @($Choices | Sort-Object -Property Version -Descending)
  if ($Ordered.Count -gt 1 -and $Ordered[0].Version -eq $Ordered[1].Version) {
    throw 'DENIED: ambiguous highest VS installation version'
  }
  [pscustomobject]@{ InstallPath=$Ordered[0].InstallPath; Version=$Ordered[0].Version; EligibleCount=$Ordered.Count }
}
function Test-FdwOwnedToolchainSelection {
  function New-FdwMockVs([string]$Version, [string]$Path, [bool]$Preview=$false, [bool]$Complete=$true, [bool]$Launchable=$true) {
    @{ productId='Microsoft.VisualStudio.Product.Enterprise'; installationVersion=$Version;
       installationPath=$Path; isPrerelease=$Preview; isComplete=$Complete; isLaunchable=$Launchable }
  }
  $S17 = New-FdwMockVs '17.14.37930.15' 'C:\Program Files\Microsoft Visual Studio\2022\Enterprise'
  $S18 = New-FdwMockVs '18.13.12503.80' 'C:\Program Files\Microsoft Visual Studio\18\Enterprise'
  $S18low = New-FdwMockVs '18.9.37111.25' 'C:\Mock\Lower'
  $Cases = @(
    @{ Name='empty'; Values=@(); Want='' },
    @{ Name='vs2022-only'; Values=@($S17); Want='17.14.37930.15' },
    @{ Name='v1-failed-image-vs2026-only'; Values=@($S18); Want='18.13.12503.80' },
    @{ Name='choose-newer-major'; Values=@($S17,$S18); Want='18.13.12503.80' },
    @{ Name='numeric-not-lexicographic-version'; Values=@($S18low,$S18); Want='18.13.12503.80' },
    @{ Name='reject-tied-installations'; Values=@($S18,$S18); Want='' },
    @{ Name='reject-preview'; Values=@((New-FdwMockVs '18.99.0.1' 'C:\Mock\Preview' $true),$S17); Want='17.14.37930.15' },
    @{ Name='reject-incomplete'; Values=@((New-FdwMockVs '18.13.0.1' 'C:\Mock\Incomplete' $false $false)); Want='' },
    @{ Name='reject-unlaunchable'; Values=@((New-FdwMockVs '18.13.0.1' 'C:\Mock\Unavailable' $false $true $false)); Want='' },
    @{ Name='reject-unknown-major'; Values=@((New-FdwMockVs '19.0.0.1' 'C:\Mock\Unsupported')); Want='' },
    @{ Name='reject-empty-path'; Values=@((New-FdwMockVs '18.13.0.1' '')); Want='' },
    @{ Name='reject-object-not-array'; Raw='{"installationPath":"C:\\Mock"}'; Want='' },
    @{ Name='reject-malformed-json'; Raw='['; Want='' },
    @{ Name='reject-boolean-strings'; Values=@(@{ productId='Microsoft.VisualStudio.Product.Enterprise'; installationVersion='18.13.0.1'; installationPath='C:\Mock'; isPrerelease=$false; isComplete='true'; isLaunchable=$true }); Want='' }
  )
  $Passed = 0
  foreach ($Case in $Cases) {
    $Text = if ($Case.ContainsKey('Raw')) { $Case.Raw } else { ConvertTo-Json -Compress -InputObject $Case.Values }
    $Got = ''
    try { $Got = (Select-FdwOwnedToolchain -Json $Text).Version.ToString() } catch { if ($Case.Want) { throw } }
    if ($Got -cne $Case.Want) { throw "DENIED: incorrect toolchain synthetic result: $($Case.Name)" }
    $Passed++
  }
  Write-Output "FDW_TOOLCHAIN_SELECTION_SYNTHETIC=$Passed/$($Cases.Count)"
}
