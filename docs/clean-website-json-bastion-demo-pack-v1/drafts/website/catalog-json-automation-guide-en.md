# Catalog JSON Output Automation & Parsing Guide (PowerShell & jq)

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Every core `pgextwin` command (`pgextwin list`, `pgextwin download`, and `pgextwin verify`) supports a `--json` flag so operators and automation scripts can consume structured output instead of scraping human-readable terminal tables. This guide outlines practical patterns for capturing, inspecting, and archiving `--json` output with PowerShell and `jq`.

## 2. Capturing Raw JSON Before Parsing

Always capture the raw JSON response to a file before transforming it in downstream scripts, and pair it with the CLI exit code and `pgextwin --version` output for audit traceability:

```powershell
$version = pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json | Set-Content -Encoding utf8 .\list_pg17_x64.json
if ($LASTEXITCODE -ne 0) { throw "pgextwin list failed with exit code $LASTEXITCODE" }
```

Because `pgextwin` reads no external configuration files and no custom `PGEXTWIN_*` environment variables, every flag that shapes the JSON result (`--query`, `--origin`, `--pg`, `--arch`, `--category`) is explicit in the command line itself.

## 3. Inspecting Structure in PowerShell

Before hard-coding property names in an internal script, inspect the live JSON structure returned by your installed CLI version using `ConvertFrom-Json`:

```powershell
$payload = Get-Content -Raw -Encoding utf8 .\list_pg17_x64.json | ConvertFrom-Json
$payload | Get-Member -MemberType NoteProperty
```

Use the same inspection pattern after a staging download and offline verification:

```powershell
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\stage\pg17_x64_run01 --json | Set-Content -Encoding utf8 .\download_run01.json
pgextwin verify C:\stage\pg17_x64_run01 --json | Set-Content -Encoding utf8 .\verify_run01.json
```

Remember that `--output DIR` must be a brand-new folder name (ASCII letters, digits, `-`, `_`; no Windows reserved device names such as `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) inside an existing parent directory, and `pgextwin` writes the completion receipt and signed `pgextwin.catalog.feed/v1` proof into `DIR` only when the entire selection succeeds.

## 4. Filtering and Diffing with jq

When running on cross-platform CI runners or Windows environments with `jq` installed, inspect top-level keys first and compare catalog snapshots cleanly:

```bash
jq 'keys' list_pg17_x64.json
jq -S '.' list_pg17_x64.json > list_pg17_x64.normalized.json
```

Normalizing key order with `jq -S` makes it straightforward to run `diff` between weekly `pgextwin list --json` snapshots to spot catalog additions or updates before scheduling a staging window.

## 5. Automation Guardrails

1. **Check exit codes first**: Treat a non-zero exit code as a hard failure even if partial text was emitted to stderr.
2. **Use explicit bulk filters**: When automating `pgextwin download --all --json`, always pass explicit `--origin` (`central`, `external`, `standalone`, or `all`) and `--arch` (`x64`, `x86`, or `all`) flags; note that `standalone` tools are included only when no numeric `--pg MAJOR` (`15`–`19`) is selected.
3. **Verify the full directory**: Always gate downstream steps on `pgextwin verify DIR --json`, which validates the entire directory without an architecture filter.

## 6. Archiving Structured Evidence

Store the three raw JSON files (`list`, `download`, and `verify`) together with the recorded `pgextwin --version` string in your internal artifact log (`{{AUTOMATION_LOG_STORE}}`). Use `pgextwin COMMAND --help` whenever you upgrade the CLI to check for newly documented options before updating parser scripts.
