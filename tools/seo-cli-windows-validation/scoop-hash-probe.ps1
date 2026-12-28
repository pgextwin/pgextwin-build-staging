param(
    [Parameter(Mandatory=$true)][string]$ScoopRoot,
    [Parameter(Mandatory=$true)][string]$ManifestPath
)
$ErrorActionPreference = 'Stop'
# Use the exact Scoop v0.6.0 source loaded by the Python runner. This is
# the official low-level extraction function only, not Invoke-AutoUpdate
# or get_hash_for_app (which can download the target exe on failure).
try {
    . "$ScoopRoot\lib\core.ps1"
    . "$ScoopRoot\lib\autoupdate.ps1"
    . "$ScoopRoot\lib\manifest.ps1"
    . "$ScoopRoot\lib\json.ps1"
    . "$ScoopRoot\lib\download.ps1"

    if (Get-GitHubToken) { throw 'UNEXPECTED_TOKEN' }
    $manifest = parse_json $ManifestPath
    $expectedUrl = 'https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe'
    $expectedSha = 'a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe'
    if ($manifest.version -cne '1.0.0' -or $manifest.bin -cne 'pgextwin.exe' -or
        $manifest.architecture.'64bit'.url -cne $expectedUrl -or
        $manifest.architecture.'64bit'.hash -cne $expectedSha) { throw 'MANIFEST_VALUES' }

    # Same Get-VersionSubstitution/substitute and URL/filename variables as
    # official autoupdate.ps1:get_hash_for_app. Its download-fallback path
    # is deliberately not used; a missing checksum must stop here.
    $substitutions = Get-VersionSubstitution $manifest.version
    $url = substitute $manifest.autoupdate.architecture.'64bit'.url $substitutions
    if ($url -cne $expectedUrl) { throw 'AUTOUPDATE_URL' }
    $originurl = strip_fragment $url
    $basename = [System.Web.HttpUtility]::UrlDecode((url_remote_filename($url)))
    if ($basename -cne 'pgextwin.exe') { throw 'ASSET_NAME' }
    $substitutions.Add('$url', $originurl)
    $substitutions.Add('$baseurl', (strip_filename $originurl).TrimEnd('/'))
    $substitutions.Add('$basename', $basename)
    $substitutions.Add('$urlNoExt', (strip_ext $originurl))
    $substitutions.Add('$basenameNoExt', (strip_ext $basename))
    $hashfileUrl = substitute $manifest.autoupdate.hash.url $substitutions
    if ($hashfileUrl -cne 'https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/SHA256SUMS.txt') {
        throw 'CHECKSUM_URL'
    }
    $actual = find_hash_in_textfile $hashfileUrl $substitutions $manifest.autoupdate.hash.regex
    if ($actual -cne $expectedSha) { throw 'NATIVE_HASH_MISMATCH' }
    Write-Output ('PGEXTWIN_SCOOP_HASH:' + $actual)
    exit 0
} catch {
    # Keep stdout/stderr and the receipt free of raw paths/credentials.
    Write-Output 'PGEXTWIN_SCOOP_HASH_HOLD'
    exit 1
}
