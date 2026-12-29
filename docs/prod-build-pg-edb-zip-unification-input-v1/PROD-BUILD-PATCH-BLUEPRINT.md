# `pgextwin/build` 正式生産一本化 差分パッチ入力（Blueprint）

- **適用タイミング**: 次バッチ公開完了・オーナー承認後（本ファイルは staging 入力専用であり `pgextwin/build` は無変更）
- **再利用元（重複実装しない）**:
  - `scripts/resolve_postgresql.py`（staging `main` `3fb414f2` — 正式生産では `diff_report` の読み取り専用照合のみ使用）
  - `scripts/check_postgresql_update.py` & `tests/test_check_postgresql_update.py`（staging `#1905` `01332c02` / `#1906` `86cb9eb8` で一本化済み）
  - `tests/test_resolve_postgresql.py`（staging `main` `3fb414f2`）
- **実 SHA-256 値の採取ルール**: 捏造禁止。次バッチ公開後の適用直前に `python3 scripts/resolve_postgresql.py resolve --supported` を実行し、`.sha256` サイドカー検証済みの 64 桁小文字 hex を `metadata/postgresql.json` へ転記する。

## Patch 1: `metadata/postgresql.json` スキーマ追加（PG 15–19）

各メジャー枠（`15`, `16`, `17`, `18`, `19`）へ以下 3 フィールドを追加し、切替確認後に `chocolateyPackage` / `chocolateyVersion` を撤去する（下記 `<...>` は適用直前に `resolve_postgresql.py resolve --supported` で実測取得するプレースホルダ）。

```json
{
  "major": 18,
  "minor": "18.7",
  "eol": "2030-11-14",
  "testPort": 15432,
  "edbZipVersion": "<RESOLVED_EDB_VERSION_E_G_18_7_4>",
  "edbZipUrl": "https://get.enterprisedb.com/postgresql/postgresql-<RESOLVED_EDB_VERSION>-windows-x64-binaries.zip",
  "edbZipSha256": "<MEASURED_64_LOWER_HEX_SHA256_FROM_RESOLVE_POSTGRESQL_PY>"
}
```

## Patch 2: `scripts/resolve-matrix.ps1` 差分案

```powershell
if ($pg.edbZipUrl -notmatch '^https://get\.enterprisedb\.com/postgresql/postgresql-[0-9]+\.[0-9]+-[0-9]+-windows-x64-binaries\.zip$') {
    throw "Invalid edbZipUrl for PG$($pg.major): $($pg.edbZipUrl)"
}
if ($pg.edbZipSha256 -cnotmatch '^[0-9a-f]{64}$') {
    throw "Invalid edbZipSha256 for PG$($pg.major): must be 64 lowercase hex"
}
# Matrix row fields: major, edbZipVersion, edbZipUrl, edbZipSha256, testPort
```

## Patch 3: `scripts/install-postgresql.ps1` 差分案（事前 SHA-256 ピン直取得・フェイルクローズ）

```powershell
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [int]$Major,
    [Parameter(Mandatory = $true)] [string]$EdbZipUrl,
    [Parameter(Mandatory = $true)] [string]$EdbZipSha256,
    [Parameter(Mandatory = $true)] [int]$TestPort
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($EdbZipUrl -notmatch '^https://get\.enterprisedb\.com/postgresql/postgresql-[0-9]+\.[0-9]+-[0-9]+-windows-x64-binaries\.zip$') {
    throw "Rejected non-EDB URL: $EdbZipUrl"
}
if ($EdbZipSha256 -cnotmatch '^[0-9a-f]{64}$') {
    throw "Rejected invalid SHA-256 pin format for PG$Major"
}

$baseTemp = if ($env:RUNNER_TEMP) { $env:RUNNER_TEMP } else { [IO.Path]::GetTempPath() }
$dest = Join-Path $baseTemp ("pg-pinned-$Major-" + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dest -Force | Out-Null
$zipPath = Join-Path $dest "postgresql-$Major.zip"

Invoke-WebRequest -Uri $EdbZipUrl -OutFile $zipPath -UseBasicParsing
$actualSha = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualSha -cne $EdbZipSha256) {
    Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
    throw "SHA-256 mismatch for PG$Major (expected=$EdbZipSha256 actual=$actualSha)"
}
Write-Host "Verified pinned EDB ZIP for PG$Major url=$EdbZipUrl sha256=$actualSha"

$sdkDir = Join-Path $dest 'sdk'
Expand-Archive -LiteralPath $zipPath -DestinationPath $sdkDir -Force
$pgRoot = Join-Path $sdkDir 'pgsql'

foreach ($rel in @('include\server\postgres.h', 'lib\postgres.lib', 'bin\postgres.exe', 'bin\pg_config.exe', 'bin\initdb.exe', 'bin\pg_ctl.exe', 'bin\pg_isready.exe', 'bin\psql.exe', 'share\extension\plpgsql.control')) {
    if (-not (Test-Path -LiteralPath (Join-Path $pgRoot $rel) -PathType Leaf)) {
        throw "Required PostgreSQL component missing: $rel"
    }
}
$pgVer = (& (Join-Path $pgRoot 'bin\postgres.exe') -V).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVer -notmatch ('^postgres \(PostgreSQL\)\s+' + $Major + '(?:\.|\s|$)')) {
    throw "Unexpected postgres.exe -V: $pgVer"
}
$cfgVer = (& (Join-Path $pgRoot 'bin\pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $cfgVer -notmatch ('^PostgreSQL\s+' + $Major + '(?:\.|\s|$)')) {
    throw "Unexpected pg_config.exe --version: $cfgVer"
}

"PGROOT=$pgRoot" >> $env:GITHUB_ENV
"PGPORT=$TestPort" >> $env:GITHUB_ENV
"$pgRoot\bin" >> $env:GITHUB_PATH
```

## Patch 4: `.github/workflows/build-extension.yml` 差分案

```yaml
# 1) plan ジョブ（ビルド開始時・非ブロッキング警告のみ）
      - name: Warn if a newer PostgreSQL minor is available (warn-only)
        shell: bash
        run: python3 scripts/check_postgresql_update.py --metadata metadata/postgresql.json

# 2) Windows ビルドジョブ（install-postgresql.ps1 呼び出し切替; --prior $env:PGROOT は不変維持）
      - name: Prepare PostgreSQL on Windows runner (pre-pinned EDB ZIP)
        shell: pwsh
        run: |
          & ./scripts/install-postgresql.ps1 `
            -Major $m.major `
            -EdbZipUrl $m.edbZipUrl `
            -EdbZipSha256 $m.edbZipSha256 `
            -TestPort $m.testPort
```

## Patch 5: `.github/workflows/validate.yml` 差分案

```yaml
      - name: Run PostgreSQL resolver and CI update warning unit tests
        run: python3 -m unittest discover -s tests -p "test_*postgresql*.py" -v
```
